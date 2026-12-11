// Petunia's Peculiarium: notice board helper (Cloudflare Worker + D1).
// Needs one D1 binding named DB, pointing at the database "peculiarium-board".
// GET  /notes  -> the newest live notes
// POST /notes  -> pin a note: {name, message, link, colour, website}
//                or a sticker: {kind: "sticker", sticker, x, y, website}
// POST /tidy   -> curator only, {key, action, ...}:
//                 hide / move (stickers), held (list held notes and stickers), approve / bin (held items),
//                 kv_get {prefix} / kv_set {k, v} (backstage checklists and draft-line verdicts; table curator_kv)
//                 ledger (visitor log summary + letters), letter_mark {id, status} (read / binned / new)
// POST /visit  -> the house's visitor log: one anonymous summary per visit (sent as text by sendBeacon).
//                 No IP address, no name: a random visitor id made on the visitor's own phone.
// POST /letter -> a note through the letter slot in the study door: {vid, name, message, trail, website}
// /society/* -> the Lantern & Lancet Society: GET parcels, GET shelf; POST open {id, word}, restore {card},
//                me / save {token, ...}, sigil {token | key}. Curator /tidy: parcels, members, parcel_make,
//                parcel_cancel, member_set. A member Marie lets backstage may use the look-only /tidy jobs.
// Notes that look like spam or abuse are stored as "held" and never shown.

const ALLOWED = [
  "https://petuniaspeculiarium.com",
  "https://www.petuniaspeculiarium.com",
  "https://faemayhem.github.io",
  "http://petuniaspeculiarium.com",
  "http://www.petuniaspeculiarium.com",
  "http://localhost:8765",
];
// SHA-256 of the curator key. The key itself lives only on Marie's devices; this hash is safe to publish.
const CURATOR_HASH = "9091ee56b50749382c2ea81fb6f1ee1e7b40e7a3d086dfcc45f0588d2876b826";
const COLOURS = ["bone", "sage", "rose", "ochre", "lilac", "blue"];
const STICKERS = /^[a-z0-9-]{1,30}$/;   // sticker names match image files on the site
const HOLD_WORDS = [
  "fuck", "shit", "cunt", "bitch", "whore", "slut", "nigg", "fag", "retard", "rape",
  "kill yourself", "kys", "porn", "xxx", "onlyfans", "casino", "crypto", "bitcoin",
  "forex", "viagra", "cialis", "loan", "seo service", "backlink", "telegram", "whatsapp",
];

function cors(origin) {
  const ok = ALLOWED.includes(origin) ? origin : "*";
  return {
    "Access-Control-Allow-Origin": ok,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  };
}

function json(body, status, origin) {
  return new Response(JSON.stringify(body), {
    status: status || 200,
    headers: { "Content-Type": "application/json; charset=utf-8", ...cors(origin) },
  });
}

async function sha(text) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 32);
}

function clean(s, max) {
  return String(s || "").replace(/[\u0000-\u001f\u007f]/g, " ").replace(/\s+/g, " ").trim().slice(0, max);
}

function shouldHold(name, message, link) {
  const all = (name + " " + message + " " + link).toLowerCase();
  if (HOLD_WORDS.some((w) => all.includes(w))) return true;
  if ((message.match(/https?:\/\//g) || []).length > 0) return true;     // links go in the link box only
  if (/\b[\w.+-]+@[\w-]+\.[\w.]+\b/.test(message)) return true;            // email addresses
  if (/(\+?\d[\s().-]?){9,}/.test(message)) return true;                  // phone numbers
  if (/(.)\1{9,}/.test(message)) return true;                             // aaaaaaaaaa
  return false;
}


// ---------- the house's visitor log and letter slot (tables: visits, letters) ----------
const VID = /^[a-z0-9]{8,24}$/;
const TAPNAME = /^[a-z0-9 .,'’:!?()-]{1,48}$/i;
function counts(o, maxKeys) {
  const out = {};
  if (!o || typeof o !== "object") return out;
  for (const k of Object.keys(o).slice(0, maxKeys)) {
    const n = Math.max(0, Math.min(999, Math.floor(Number(o[k]) || 0)));
    if (n && TAPNAME.test(k)) out[k.toLowerCase()] = n;
  }
  return out;
}
async function logVisit(request, env, origin) {
  let b;
  try { b = JSON.parse(await request.text()); } catch (e) { return json({ error: "Smudged." }, 400, origin); }
  const vid = String(b.vid || "");
  if (!VID.test(vid)) return json({ error: "Who goes there?" }, 400, origin);
  const recent = await env.DB.prepare("SELECT COUNT(*) AS n FROM visits WHERE vid = ? AND created_at > datetime('now', '-1 hour')").bind(vid).first();
  if (recent && recent.n >= 40) return json({ ok: true }, 200, origin);       // quietly ignore floods
  const page = clean(b.page, 60) || "/";
  const seconds = Math.max(0, Math.min(7200, Math.floor(Number(b.seconds) || 0)));
  const entered = b.entered ? 1 : 0;
  const walls = JSON.stringify(counts(b.walls, 8));
  const taps = JSON.stringify(counts(b.taps, 60));
  const finds = JSON.stringify(counts(b.finds, 20));
  const last = clean(b.last, 60);
  const device = b.device === "phone" ? "phone" : "desktop";
  // a Society member's visits are tagged with the name on their cup (Marie's testers); everyone else stays anonymous
  let who = "";
  if (b.m) { const mm = await memberBy(env, b.m); if (mm && mm.tester) who = clean(mm.name, 40); }
  await env.DB.prepare("INSERT INTO visits (vid, page, seconds, entered, walls, taps, finds, last, device, who) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
    .bind(vid, page, seconds, entered, walls, taps, finds, last, device, who).run();
  return json({ ok: true }, 200, origin);
}
async function takeLetter(request, env, origin) {
  let b;
  try { b = await request.json(); } catch (e) { return json({ error: "That letter was smudged. Try again?" }, 400, origin); }
  if (b.website) return json({ ok: true }, 200, origin);                        // honeypot
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  const ipHash = await sha(ip + "|peculiarium");
  const recent = await env.DB.prepare("SELECT COUNT(*) AS n FROM letters WHERE ip_hash = ? AND created_at > datetime('now', '-10 minutes')").bind(ipHash).first();
  if (recent && recent.n >= 3) return json({ error: "Three letters in ten minutes. Let the ink dry, dear." }, 429, origin);
  const vid = VID.test(String(b.vid || "")) ? String(b.vid) : "";
  const name = clean(b.name, 40);
  const message = clean(b.message, 1000);
  if (message.length < 2) return json({ error: "The letter is blank. Write something first." }, 400, origin);
  const trail = JSON.stringify(counts(b.trail, 40));
  const status = shouldHold(name, message, "") ? "held" : "new";
  await env.DB.prepare("INSERT INTO letters (vid, name, message, trail, status, ip_hash) VALUES (?, ?, ?, ?, ?, ?)")
    .bind(vid, name, message, trail, status, ipHash).run();
  return json({ ok: true }, 200, origin);
}
async function ledger(env) {
  const days = await env.DB.prepare(
    "SELECT date(created_at, '-5 hours') AS day, COUNT(*) AS visits, COUNT(DISTINCT vid) AS people, SUM(entered) AS entered, CAST(AVG(seconds) AS INTEGER) AS avg_seconds " +
    "FROM visits WHERE created_at > datetime('now', '-30 days') GROUP BY day ORDER BY day DESC").all();
  const rows = await env.DB.prepare("SELECT vid, who, page, seconds, entered, walls, taps, finds, last, device, created_at FROM visits ORDER BY id DESC LIMIT 600").all();
  const tapTotals = {}, wallTotals = {}, lastTotals = {};
  for (const r of rows.results) {
    for (const [k, n] of Object.entries(JSON.parse(r.taps || "{}"))) tapTotals[k] = (tapTotals[k] || 0) + n;
    for (const k of Object.keys(JSON.parse(r.walls || "{}"))) wallTotals[k] = (wallTotals[k] || 0) + 1;
    if (r.last) lastTotals[r.last] = (lastTotals[r.last] || 0) + 1;
  }
  const letters = await env.DB.prepare("SELECT id, vid, name, message, trail, status, created_at FROM letters WHERE status != 'binned' ORDER BY id DESC LIMIT 200").all();
  return { days: days.results, recent: rows.results.slice(0, 60), taps: tapTotals, walls: wallTotals, lastTaps: lastTotals, sample: rows.results.length, letters: letters.results };
}

// ---------- the Lantern & Lancet Society: parcels, members (cup + guest room), calling cards, the sigil ----------
// Tables: members, member_keys, parcels, knocks (see worker/society.sql). Nothing secret is stored in the clear:
// parcel words, calling cards and device keys are kept only as SHA-256 hashes.
async function hex64(text) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((x) => x.toString(16).padStart(2, "0")).join("");
}
function randomHex(n) { const a = new Uint8Array(n); crypto.getRandomValues(a); return [...a].map((x) => x.toString(16).padStart(2, "0")).join(""); }
const CARD_WORDS = ("amber anchor attic ballast bellows bonnet brass bramble candle cellar chalk chapel cinder clover cobweb " +
  "copper crow dahlia drawer ember fennel ferry fiddle flint gable garnet gaslight glove harbor hatpin hearth heron " +
  "inkwell ivory jasper kettle lantern larkspur latch ledger linen locket mantel marble meadow mitten moth nutmeg " +
  "oaken orchard oyster parlor pewter pigeon pillar plum quill raven ribbon rook rowan saffron satchel scarab " +
  "shutter silver sparrow spindle spool steeple stile taper thimble thistle tinder trellis tulip velvet violet " +
  "walnut wick willow wren yarrow").split(" ");
const PATTERNS = ["willow", "roses", "moths", "skull"];
const ROOM = { wall: ["damask", "stripe", "moth", "ivy", "dragon", "lace"], quilt: ["crazy", "star", "velvet", "ivy", "scales", "roses"], lamp: ["oil", "candle", "dragonfly"],
  rug: ["none", "rag", "persian", "moth", "ivy", "bear"],
  vine: ["none", "window"], plant: ["none", "ivy"],
  trunk: ["none", "yes"], chair: ["none", "yes"], readlamp: ["none", "yes"], shelves: ["none", "yes"], stand: ["none", "yes"] };
// a room Marie gets ready for someone she invites (11 Dec): chosen on their envelope backstage, set up when they open it.
// Gifts and the pillow note are only ever set from an envelope; a lodger's own saves keep them.
const PRESETS = { max: { wall: "dragon", quilt: "scales", lamp: "candle", vine: "none", plant: "none", gifts: ["bedshelf", "dragons", "egg", "records", "map", "desk", "tunnel", "note"] },
  cassidy: { wall: "lace", quilt: "roses", lamp: "candle", rug: "moth", vine: "none", plant: "none", gifts: ["tv", "studio", "candelabra", "roses", "raven", "cameo", "note"] } };
function initialsOf(name) {
  const parts = String(name || "").trim().split(/\s+/).filter(Boolean).slice(0, 3);
  return parts.length ? parts.map((p) => p[0].toUpperCase() + ".").join(" ") : "?";
}
async function knocked(env, ip, what, max, minutes) {
  const ipHash = await sha(ip + "|peculiarium");
  const r = await env.DB.prepare("SELECT COUNT(*) AS n FROM knocks WHERE ip_hash = ? AND what = ? AND created_at > datetime('now', ?)")
    .bind(ipHash, what, "-" + minutes + " minutes").first();
  if (r && r.n >= max) return true;
  await env.DB.prepare("INSERT INTO knocks (ip_hash, what) VALUES (?, ?)").bind(ipHash, what).run();
  return false;
}
async function memberBy(env, token) {
  const t = String(token || "");
  if (!/^[a-f0-9]{48}$/.test(t)) return null;
  return env.DB.prepare("SELECT m.* FROM member_keys k JOIN members m ON m.id = k.member_id WHERE k.key_hash = ? AND m.status != 'gone'")
    .bind(await hex64(t + "|member")).first();
}
async function newKey(env, memberId) {
  const token = randomHex(24);
  await env.DB.prepare("INSERT INTO member_keys (key_hash, member_id) VALUES (?, ?)").bind(await hex64(token + "|member"), memberId).run();
  return token;
}
// Marie's own cup is the curator (10 Dec): a device holding her member pass sends it as "member:<token>" in the
// old curator-key slot, so every curator tool works without a separate key to remember.
async function curatorMember(env, key) {
  const k = String(key || "");
  if (!k.startsWith("member:")) return null;
  const m = await memberBy(env, k.slice(7));
  return m && m.curator ? m : null;
}
function publicMember(m) {
  let room = {}, jars = {};
  try { room = JSON.parse(m.room || "{}"); } catch (e) {}
  try { jars = JSON.parse(m.jars || "{}"); } catch (e) {}
  return { id: m.id, name: m.name, shown: m.shown, public_name: m.public_name, pattern: m.pattern, room, jars, rank: m.rank,
    tester: !!m.tester, backstage: !!m.backstage || !!m.curator, curator: !!m.curator, painted: !!m.painted, since: m.created_at };
}
function cardOf() {
  const pick = () => CARD_WORDS[crypto.getRandomValues(new Uint32Array(1))[0] % CARD_WORDS.length];
  return pick() + "-" + pick() + "-" + pick();
}
function normCard(s) { return String(s || "").toLowerCase().replace(/[^a-z]+/g, " ").trim().split(" ").filter(Boolean).slice(0, 3).join("-"); }

async function society(request, env, origin, path) {
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  // the envelopes in the desk drawer: everyone can see who each is for, and whether it has been collected
  if (path === "/society/parcels" && request.method === "GET") {
    const { results } = await env.DB.prepare("SELECT id, addressee, label, status FROM parcels WHERE status IN ('waiting', 'collected') ORDER BY id").all();
    return json({ ok: true, parcels: results.map((p) => ({ id: p.id, addressee: p.addressee, label: p.label, collected: p.status === "collected" })) }, 200, origin);
  }
  // the Society shelf: public cups only (a name only if the member chose it; otherwise initials)
  if (path === "/society/shelf" && request.method === "GET") {
    const { results } = await env.DB.prepare("SELECT id, name, shown, public_name, pattern, rank FROM members WHERE status = 'live' AND painted = 1 AND shown != 'private' ORDER BY id LIMIT 60").all();
    return json({ ok: true, cups: results.map((m) => ({ id: m.id, label: m.shown === "name" && m.public_name ? m.public_name : initialsOf(m.name), pattern: m.pattern, rank: m.rank })) }, 200, origin);
  }
  if (request.method !== "POST") return json({ error: "Nothing in this drawer." }, 404, origin);
  let b;
  try { b = await request.json(); } catch (e) { return json({ error: "Smudged." }, 400, origin); }

  if (path === "/society/open") {
    if (await knocked(env, ip, "parcel", 6, 10)) return json({ error: "Too many guesses. The seal needs a rest. Try again in a little while." }, 429, origin);
    const id = Math.floor(Number(b.id) || 0);
    const p = await env.DB.prepare("SELECT * FROM parcels WHERE id = ?").bind(id).first();
    if (!p || p.status === "cancelled") return json({ error: "There's no such envelope." }, 404, origin);
    if (p.status === "collected") return json({ error: "Already collected.", collected: true }, 409, origin);
    const word = String(b.word || "").toLowerCase().replace(/\s+/g, " ").trim();
    if ((await hex64(word + "|parcel")) !== p.word_hash) return json({ error: "That isn't the word. The seal stays shut." }, 403, origin);
    let gives = {};
    try { gives = JSON.parse(p.gives || "{}"); } catch (e) {}
    const card = cardOf();
    const ins = await env.DB.prepare("INSERT INTO members (name, tester, backstage, card_hash) VALUES (?, ?, ?, ?)")
      .bind(clean(p.addressee, 40), gives.tester ? 1 : 0, gives.backstage ? 1 : 0, await hex64(card + "|card")).run();
    const memberId = ins.meta.last_row_id;
    if (gives.preset && PRESETS[gives.preset]) {
      const ready = Object.assign({}, PRESETS[gives.preset]); if (gives.note) ready.note = gives.note;
      await env.DB.prepare("UPDATE members SET room = ? WHERE id = ?").bind(JSON.stringify(ready), memberId).run();
    }
    // claim it only if nobody else got there in the same moment
    const upd = await env.DB.prepare("UPDATE parcels SET status = 'collected', claimed_by = ?, claimed_at = datetime('now') WHERE id = ? AND status = 'waiting'").bind(memberId, id).run();
    if (!upd.meta.changes) { await env.DB.prepare("DELETE FROM members WHERE id = ?").bind(memberId).run(); return json({ error: "Already collected.", collected: true }, 409, origin); }
    const token = await newKey(env, memberId);
    const m = await env.DB.prepare("SELECT * FROM members WHERE id = ?").bind(memberId).first();
    return json({ ok: true, token, card, member: publicMember(m), gives }, 200, origin);
  }
  if (path === "/society/restore") {
    if (await knocked(env, ip, "card", 6, 10)) return json({ error: "Too many tries. Wait a little and try again." }, 429, origin);
    const card = normCard(b.card);
    if (card.split("-").length !== 3) return json({ error: "A calling card has three words." }, 400, origin);
    const m = await env.DB.prepare("SELECT * FROM members WHERE card_hash = ? AND status != 'gone'").bind(await hex64(card + "|card")).first();
    if (!m) return json({ error: "No cup in this house answers to that card." }, 403, origin);
    const token = await newKey(env, m.id);
    return json({ ok: true, token, member: publicMember(m) }, 200, origin);
  }
  const m = await memberBy(env, b.token);
  if (path === "/society/sigil") {
    // the sigil token in the desk drawer opens a way to backstage for Marie (curator key) and members she has let in
    if (b.key && (await hex64(String(b.key))) === CURATOR_HASH) return json({ ok: true, who: "curator" }, 200, origin);
    if (await curatorMember(env, b.key)) return json({ ok: true, who: "curator" }, 200, origin);
    if (m && m.curator) return json({ ok: true, who: "curator" }, 200, origin);
    if (m && m.backstage) return json({ ok: true, who: "member", name: m.name }, 200, origin);
    return json({ ok: false, error: "It won't come out of the drawer for you." }, 403, origin);
  }
  if (!m) return json({ error: "The house doesn't know that cup." }, 403, origin);
  if (path === "/society/me") return json({ ok: true, member: publicMember(m) }, 200, origin);
  if (path === "/society/save") {
    const name = clean(b.name, 40) || m.name;
    const shown = ["name", "initials", "private"].includes(b.shown) ? b.shown : m.shown;
    let publicName = clean(b.public_name, 30);
    let status = m.status === "held" ? "live" : m.status;
    if (shown === "name") { if (!publicName) publicName = name; if (shouldHold(publicName, "", "")) status = "held"; }   // Marie sees held names on backstage
    const pattern = PATTERNS.includes(b.pattern) ? b.pattern : m.pattern;
    let room = {}; try { room = JSON.parse(m.room || "{}"); } catch (e) {}
    if (b.room && typeof b.room === "object") for (const k of Object.keys(ROOM)) if (ROOM[k].includes(b.room[k])) room[k] = b.room[k];
    // a lodger's own Spotify playlist for the gramophone in their room (11 Dec): only an open.spotify.com playlist/album link is kept
    if (b.room && typeof b.room === "object" && typeof b.room.spotify === "string") {
      const sm = /^https:\/\/open\.spotify\.com\/(?:intl-[a-z]{2}\/)?(playlist|album)\/([A-Za-z0-9]{10,40})/.exec(b.room.spotify.trim());
      if (sm) room.spotify = sm[1] + ":" + sm[2]; else if (!b.room.spotify.trim()) delete room.spotify;
    }
    const jars = {};
    if (b.jars && typeof b.jars === "object") for (const k of Object.keys(b.jars).slice(0, 40)) if (/^[a-z0-9-]{1,30}$/.test(k) && b.jars[k]) jars[k] = 1;
    const rank = Math.max(0, Math.min(3, Math.floor(Number(b.rank) || 0)));
    await env.DB.prepare("UPDATE members SET name = ?, shown = ?, public_name = ?, pattern = ?, room = ?, jars = ?, rank = MAX(rank, ?), painted = 1, status = ?, updated_at = datetime('now') WHERE id = ?")
      .bind(name, shown, publicName, pattern, JSON.stringify(room), JSON.stringify(jars), rank, status, m.id).run();
    const fresh = await env.DB.prepare("SELECT * FROM members WHERE id = ?").bind(m.id).first();
    return json({ ok: true, member: publicMember(fresh), held: status === "held" }, 200, origin);
  }
  return json({ error: "Nothing in this drawer." }, 404, origin);
}

// /tidy jobs a backstage member (Marie's tester) may also do: looking, not changing
const LOOK_ONLY = ["check", "ledger", "held", "kv_get", "parcels", "members"];

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return new Response(null, { headers: cors(origin) });
    if (url.pathname.startsWith("/society/")) return society(request, env, origin, url.pathname);
    if (url.pathname === "/tidy" && request.method === "POST") {
      let b;
      try { b = await request.json(); } catch (e) { return json({ error: "Smudged." }, 400, origin); }
      const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(String(b.key || "")));
      const h = [...new Uint8Array(buf)].map((x) => x.toString(16).padStart(2, "0")).join("");
      let role = h === CURATOR_HASH ? "curator" : "";
      if (!role && (await curatorMember(env, b.key))) role = "curator";
      if (!role && b.member) { const mm = await memberBy(env, b.member); if (mm && mm.curator) role = "curator"; else if (mm && mm.backstage) role = "tester"; }
      if (!role) return json({ error: "That key doesn't fit." }, 403, origin);
      if (role === "tester" && !LOOK_ONLY.includes(b.action)) return json({ error: "Only Marie can change that." }, 403, origin);
      const id = Math.floor(Number(b.id) || 0);
      if (b.action === "check") return json({ ok: true, role }, 200, origin);
      if (b.action === "ledger") return json({ ok: true, ...(await ledger(env)) }, 200, origin);
      // personal parcels (envelopes in the desk drawer) and Society members
      if (b.action === "parcels") {
        const { results } = await env.DB.prepare("SELECT p.id, p.addressee, p.label, p.gives, p.status, p.claimed_at, p.created_at, m.name AS claimed_name FROM parcels p LEFT JOIN members m ON m.id = p.claimed_by ORDER BY p.id DESC LIMIT 100").all();
        return json({ ok: true, parcels: results }, 200, origin);
      }
      if (b.action === "members") {
        const { results } = await env.DB.prepare("SELECT id, name, shown, public_name, pattern, rank, tester, backstage, painted, status, created_at, updated_at FROM members ORDER BY id DESC LIMIT 200").all();
        return json({ ok: true, members: results }, 200, origin);
      }
      if (b.action === "parcel_make") {
        const addressee = clean(b.addressee, 40), word = String(b.word || "").toLowerCase().replace(/\s+/g, " ").trim();
        if (!addressee || word.length < 3) return json({ error: "An envelope needs a name on the front and a word of at least three letters." }, 400, origin);
        const gives = { cup: true, room: true, tester: !!b.tester, backstage: !!b.backstage };
        if (PRESETS[b.preset]) gives.preset = b.preset;
        const pillow = String(b.note || "").replace(/[\u0000-\u0009\u000b-\u001f]/g, "").trim().slice(0, 400);
        if (pillow) gives.note = pillow;
        const res = await env.DB.prepare("INSERT INTO parcels (addressee, label, word_hash, gives) VALUES (?, ?, ?, ?)")
          .bind(addressee, clean(b.label, 80), await hex64(word + "|parcel"), JSON.stringify(gives)).run();
        return json({ ok: true, id: res.meta.last_row_id }, 200, origin);
      }
      if (b.action === "parcel_cancel") {
        await env.DB.prepare("UPDATE parcels SET status = 'cancelled' WHERE id = ? AND status = 'waiting'").bind(id).run();
        return json({ ok: true }, 200, origin);
      }
      if (b.action === "member_set") {
        const st = ["live", "held", "gone"].includes(b.status) ? b.status : null;
        if (st) await env.DB.prepare("UPDATE members SET status = ? WHERE id = ?").bind(st, id).run();
        if (b.backstage !== undefined) await env.DB.prepare("UPDATE members SET backstage = ? WHERE id = ?").bind(b.backstage ? 1 : 0, id).run();
        if (b.shown === "initials") await env.DB.prepare("UPDATE members SET shown = 'initials' WHERE id = ?").bind(id).run();
        return json({ ok: true }, 200, origin);
      }
      if (b.action === "letter_mark") {
        const st = ["read", "binned", "new"].includes(b.status) ? b.status : "read";
        await env.DB.prepare("UPDATE letters SET status = ? WHERE id = ?").bind(st, id).run();
        return json({ ok: true }, 200, origin);
      }
      if (b.action === "held") {
        const { results } = await env.DB.prepare(
          "SELECT id, kind, name, message, link, sticker, created_at FROM notes WHERE status = 'held' ORDER BY id DESC LIMIT 100"
        ).all();
        return json({ ok: true, held: results }, 200, origin);
      }
      if (b.action === "kv_get") {
        const prefix = String(b.prefix || "").slice(0, 60);
        const { results } = await env.DB.prepare("SELECT k, v, updated_at FROM curator_kv WHERE k LIKE ? ORDER BY k LIMIT 500")
          .bind(prefix + "%").all();
        return json({ ok: true, items: results }, 200, origin);
      }
      if (b.action === "kv_set") {
        const k = String(b.k || "").slice(0, 120), v = String(b.v == null ? "" : b.v).slice(0, 4000);
        if (!k) return json({ error: "No label." }, 400, origin);
        await env.DB.prepare("INSERT INTO curator_kv (k, v, updated_at) VALUES (?, ?, datetime('now')) ON CONFLICT(k) DO UPDATE SET v = excluded.v, updated_at = excluded.updated_at")
          .bind(k, v).run();
        return json({ ok: true }, 200, origin);
      }
      if (!id) return json({ error: "Which sticker?" }, 400, origin);
      if (b.action === "hide") {
        await env.DB.prepare("UPDATE notes SET status = 'removed' WHERE id = ? AND kind = 'sticker'").bind(id).run();
        return json({ ok: true }, 200, origin);
      }
      if (b.action === "move") {
        const x = Math.max(0, Math.min(100, Number(b.x) || 50));
        const y = Math.max(0, Math.min(100, Number(b.y) || 50));
        await env.DB.prepare("UPDATE notes SET x = ?, y = ? WHERE id = ? AND kind = 'sticker'").bind(x, y, id).run();
        return json({ ok: true, x, y }, 200, origin);
      }
      if (b.action === "approve" || b.action === "bin") {
        await env.DB.prepare("UPDATE notes SET status = ? WHERE id = ? AND status = 'held'")
          .bind(b.action === "approve" ? "live" : "binned", id).run();
        return json({ ok: true }, 200, origin);
      }
      return json({ error: "Unknown tidy job." }, 400, origin);
    }
    if (url.pathname === "/visit" && request.method === "POST") return logVisit(request, env, origin);
    if (url.pathname === "/letter" && request.method === "POST") return takeLetter(request, env, origin);
    if (url.pathname !== "/notes") return json({ error: "Nothing in this drawer." }, 404, origin);

    if (request.method === "GET") {
      const { results } = await env.DB.prepare(
        "SELECT id, kind, name, message, link, colour, sticker, x, y, created_at FROM notes WHERE status = 'live' ORDER BY id DESC LIMIT 120"
      ).all();
      return json({ notes: results }, 200, origin);
    }

    if (request.method === "POST") {
      let body;
      try { body = await request.json(); } catch (e) { return json({ error: "That note was smudged. Try again?" }, 400, origin); }
      if (body.website) return json({ ok: true, held: true }, 200, origin);   // honeypot: bots fill this in

      const ip = request.headers.get("CF-Connecting-IP") || "unknown";
      const ipHash = await sha(ip + "|peculiarium");
      const recent = await env.DB.prepare(
        "SELECT COUNT(*) AS n FROM notes WHERE ip_hash = ? AND created_at > datetime('now', '-10 minutes')"
      ).bind(ipHash).first();

      if (body.kind === "sticker") {
        if (recent && recent.n >= 8) {
          return json({ error: "Plenty of stickers for now. Let the glue set." }, 429, origin);
        }
        const sticker = String(body.sticker || "");
        if (!STICKERS.test(sticker)) return json({ error: "I don't know that sticker." }, 400, origin);
        const x = Math.max(0, Math.min(100, Number(body.x) || 50));
        const y = Math.max(0, Math.min(100, Number(body.y) || 50));
        const res = await env.DB.prepare(
          "INSERT INTO notes (kind, name, message, sticker, x, y, status, ip_hash) VALUES ('sticker', '', '', ?, ?, ?, 'live', ?)"
        ).bind(sticker, x, y, ipHash).run();
        return json({ ok: true, held: false, note: { id: res.meta.last_row_id, kind: "sticker", sticker, x, y } }, 200, origin);
      }

      const name = clean(body.name, 40) || "A visitor";
      const message = clean(body.message, 400);
      let link = clean(body.link, 300);
      const colour = COLOURS.includes(body.colour) ? body.colour : COLOURS[Math.floor(Math.random() * COLOURS.length)];
      if (message.length < 2) return json({ error: "The note is blank, dear. Write something first." }, 400, origin);
      if (link && !/^https?:\/\/[^\s]+\.[^\s]+/i.test(link)) link = "";

      const notesRecent = await env.DB.prepare(
        "SELECT COUNT(*) AS n FROM notes WHERE ip_hash = ? AND kind = 'note' AND created_at > datetime('now', '-10 minutes')"
      ).bind(ipHash).first();
      if (notesRecent && notesRecent.n >= 3) {
        return json({ error: "That's three notes in ten minutes. Let the ink dry and come back shortly." }, 429, origin);
      }

      const status = shouldHold(name, message, link) ? "held" : "live";
      const res = await env.DB.prepare(
        "INSERT INTO notes (kind, name, message, link, colour, status, ip_hash) VALUES ('note', ?, ?, ?, ?, ?, ?)"
      ).bind(name, message, link || null, colour, status, ipHash).run();

      return json({
        ok: true,
        held: status === "held",
        note: { id: res.meta.last_row_id, name, message, link, colour },
      }, 200, origin);
    }

    return json({ error: "Only looking and pinning here." }, 405, origin);
  },
};

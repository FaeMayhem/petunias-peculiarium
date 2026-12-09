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
  await env.DB.prepare("INSERT INTO visits (vid, page, seconds, entered, walls, taps, finds, last, device) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)")
    .bind(vid, page, seconds, entered, walls, taps, finds, last, device).run();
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
  const rows = await env.DB.prepare("SELECT vid, page, seconds, entered, walls, taps, finds, last, device, created_at FROM visits ORDER BY id DESC LIMIT 600").all();
  const tapTotals = {}, wallTotals = {}, lastTotals = {};
  for (const r of rows.results) {
    for (const [k, n] of Object.entries(JSON.parse(r.taps || "{}"))) tapTotals[k] = (tapTotals[k] || 0) + n;
    for (const k of Object.keys(JSON.parse(r.walls || "{}"))) wallTotals[k] = (wallTotals[k] || 0) + 1;
    if (r.last) lastTotals[r.last] = (lastTotals[r.last] || 0) + 1;
  }
  const letters = await env.DB.prepare("SELECT id, vid, name, message, trail, status, created_at FROM letters WHERE status != 'binned' ORDER BY id DESC LIMIT 200").all();
  return { days: days.results, recent: rows.results.slice(0, 60), taps: tapTotals, walls: wallTotals, lastTaps: lastTotals, sample: rows.results.length, letters: letters.results };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return new Response(null, { headers: cors(origin) });
    if (url.pathname === "/tidy" && request.method === "POST") {
      let b;
      try { b = await request.json(); } catch (e) { return json({ error: "Smudged." }, 400, origin); }
      const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(String(b.key || "")));
      const h = [...new Uint8Array(buf)].map((x) => x.toString(16).padStart(2, "0")).join("");
      if (h !== CURATOR_HASH) return json({ error: "That key doesn't fit." }, 403, origin);
      const id = Math.floor(Number(b.id) || 0);
      if (b.action === "check") return json({ ok: true }, 200, origin);
      if (b.action === "ledger") return json({ ok: true, ...(await ledger(env)) }, 200, origin);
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

// Petunia's Peculiarium: notice board helper (Cloudflare Worker + D1).
// Needs one D1 binding named DB, pointing at the database "peculiarium-board".
// GET  /notes  -> the newest live notes
// POST /notes  -> pin a note: {name, message, link, colour, website}
//                or a sticker: {kind: "sticker", sticker, x, y, website}
// Notes that look like spam or abuse are stored as "held" and never shown.

const ALLOWED = [
  "https://petuniaspeculiarium.com",
  "https://www.petuniaspeculiarium.com",
  "https://faemayhem.github.io",
  "http://petuniaspeculiarium.com",
  "http://www.petuniaspeculiarium.com",
  "http://localhost:8765",
];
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

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return new Response(null, { headers: cors(origin) });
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

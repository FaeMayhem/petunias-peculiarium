/* Leavings (28 Dec 2026): what a ghost leaves on the floor after it has drifted through.
   Petunia, a nip-sized potion bottle; Atticus, a scrap of a letter; Celandine, a pressed celandine flower;
   the ghost cat, a run of paw prints with the mouse's tiny prints just ahead of them.
   A leaving stays about six hours (Marie: "at least the afternoon"), fading over its last hour,
   and survives page loads so it is still there when someone comes back.
   One per room (Marie, 28 Dec): each leaving belongs to the page it was dropped on, and a new one there
   replaces the old, so with several ghosts about the leavings are spread through the house. */
(function () {
  var KEY = "pec-leavings", HOURS = 6, FADE_H = 1, MAX = 12;
  var ROOM = location.pathname.replace(/\/index\.html$/, "/");
  var root = (window.PeculiariumCurios && window.PeculiariumCurios.root) || "";
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; } }
  function save(list) { try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {} }

  var ART = {
    // Petunia: a little stoppered bottle on its side, a drop spilt from the neck
    potion: '<svg viewBox="0 0 48 30" width="48" height="30"><g transform="rotate(-12 24 15)">' +
      '<path d="M14 9h14l6 4v6l-6 4H14a4 4 0 0 1-4-4v-6a4 4 0 0 1 4-4z" fill="#8fb8a6" opacity=".9" stroke="#2a211b" stroke-width="1.4"/>' +
      '<rect x="4" y="11" width="8" height="10" rx="2" fill="#6b4a2a" stroke="#2a211b" stroke-width="1.2"/>' +
      '<path d="M16 12v8h10l4-3v-2l-4-3z" fill="#7d1b26" opacity=".85"/>' +
      '<rect x="18" y="13" width="7" height="5" fill="#ecdcb4" stroke="#2a211b" stroke-width=".6"/>' +
      '<path d="M18 11c1-2 4-2 5 0" fill="none" stroke="#fff" stroke-width="1" opacity=".7"/></g>' +
      '<ellipse cx="7" cy="25" rx="4" ry="1.6" fill="#7d1b26" opacity=".7"/></svg>',
    // Atticus: a torn corner of a letter, two lines of ink and a bit of sealing wax
    scrap: '<svg viewBox="0 0 44 34" width="44" height="34"><g transform="rotate(8 22 17)">' +
      '<path d="M4 4h30l4 6-2 8 3 6-5 6H6l-3-7 3-6-3-7z" fill="#efe4c6" stroke="#5a4a32" stroke-width="1.2" stroke-linejoin="round"/>' +
      '<path d="M9 12c6-1 12 1 18-1M9 18c5 1 9-1 15 0M9 24c4-1 7 1 10 0" fill="none" stroke="#2c2440" stroke-width="1.3" stroke-linecap="round"/>' +
      '<circle cx="31" cy="24" r="3.2" fill="#8c1c28"/></g></svg>',
    // Celandine: a pressed flower, flat and faded, with one leaf
    flower: '<svg viewBox="0 0 40 40" width="40" height="40"><g transform="translate(20 18)">' +
      '<path d="M0 6c-8 4-14 8-16 14 7-2 13-7 16-14z" fill="#7d9a52" stroke="#3b5226" stroke-width="1"/>' +
      '<g fill="#e3c24a" stroke="#9a7a14" stroke-width=".9">' +
      '<ellipse rx="4.2" ry="8"/><ellipse rx="4.2" ry="8" transform="rotate(90)"/>' +
      '<ellipse rx="4.2" ry="8" transform="rotate(45)"/><ellipse rx="4.2" ry="8" transform="rotate(135)"/></g>' +
      '<circle r="2.6" fill="#f6e49a" stroke="#9a7a14" stroke-width=".8"/></g></svg>',
    // the cat: four prints going one way, the mouse's tiny ones scurrying just ahead
    paws: '<svg viewBox="0 0 160 40" width="160" height="40" fill="#3a2e28" opacity=".8">' +
      [0, 1, 2, 3].map(function (i) {
        var x = 10 + i * 34, y = i % 2 ? 10 : 22;
        return '<g transform="translate(' + x + ' ' + y + ')"><ellipse rx="4.5" ry="3.6"/>' +
          '<circle cx="-4.5" cy="-4.5" r="1.7"/><circle cx="-1.5" cy="-6.2" r="1.7"/><circle cx="1.5" cy="-6.2" r="1.7"/><circle cx="4.5" cy="-4.5" r="1.7"/></g>';
      }).join("") +
      [0, 1, 2, 3, 4].map(function (i) {
        var x = 134 + i * 5.5, y = 16 + (i % 2 ? 4 : 0);
        return '<g transform="translate(' + x + ' ' + y + ')"><circle r="1.1"/><circle cx="-1.3" cy="-1.5" r=".5"/><circle cx="1.3" cy="-1.5" r=".5"/></g>';
      }).join("") + '</svg>'
  };
  var FOR = { petunia: "potion", atticus: "scrap", celandine: "flower", "ghost-cat": "paws" };

  function draw(item) {
    if (!ART[item.a]) return;
    var el = document.createElement("span");
    el.className = "leaving leaving-" + item.a;
    el.setAttribute("aria-hidden", "true");
    el.innerHTML = ART[item.a];
    el.style.left = item.x + "%"; el.style.top = item.y + "%";
    if (item.r) el.style.transform = "rotate(" + item.r + "deg)" + (item.flip ? " scaleX(-1)" : "");
    var age = (Date.now() - item.t) / 36e5, left = HOURS - age;
    el.style.opacity = left < FADE_H ? Math.max(0, left / FADE_H) : 1;
    el.dataset.t = item.t;
    document.body.appendChild(el);
  }
  function sweep() {
    var now = Date.now(), keep = load().filter(function (it) { return now - it.t < HOURS * 36e5; });
    save(keep);
    document.querySelectorAll(".leaving").forEach(function (e) { e.remove(); });
    keep.filter(function (it) { return it.p === ROOM; }).forEach(draw);
  }
  // kind: a ghost kind or parade id; x, y in pixels where it was when it left
  function leave(kind, x, y, dir) {
    var a = FOR[kind]; if (!a) return;
    var W = window.innerWidth, H = window.innerHeight;
    var item = { a: a, x: Math.max(2, Math.min(92, x / W * 100)), y: Math.max(8, Math.min(90, y / H * 100)),
                 r: Math.round((Math.random() - 0.5) * 30), flip: dir < 0, t: Date.now(), p: ROOM };
    // one per room: the new leaving takes the place of whatever was on this page's floor
    var list = load().filter(function (it) { return it.p !== ROOM; }).concat([item]).slice(-MAX);
    save(list);
    document.querySelectorAll(".leaving").forEach(function (e) { e.remove(); });
    draw(item);
    var el = document.querySelector(".leaving:last-of-type"); if (el) el.classList.add("fresh");
  }
  window.PeculiariumLeavings = { leave: leave, sweep: sweep, art: ART };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", sweep); else sweep();
  setInterval(sweep, 5 * 60 * 1000);
})();

/* Backstage: "Personal parcels". Make a sealed envelope for someone (it appears in the walk-in study's desk drawer),
   see who has collected theirs, and look after Society members (hide a cup from the shelf, let someone backstage or not).
   Needs the curator key on this device; a backstage member (Marie's tester) can see the lists but not change them.
   Worker: POST {api_url}/tidy actions parcels, members, parcel_make, parcel_cancel, member_set. */
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var key = "", mem = "", api = "";
  try { key = localStorage.getItem("pec-curator-key") || ""; mem = localStorage.getItem("pec-member") || ""; } catch (e) {}
  function post(body) {
    body.key = key; body.member = mem;
    return fetch(api + "/tidy", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then(function (r) { return r.json(); });
  }
  var box = $("parcel-list"), form = $("parcel-form"), say = $("parcel-say");
  if (!box) return;
  if (!key && form) form.hidden = true;                          // a tester sees the lists only
  function draw() {
    if (!key && !mem) return;
    box.innerHTML = '<p class="small">Opening the drawer...</p>';
    Promise.all([post({ action: "parcels" }), post({ action: "members" })]).then(function (r) {
      var p = r[0], m = r[1];
      if (!p.ok) { box.innerHTML = '<p class="small">' + esc(p.error || "No answer.") + '</p>'; return; }
      var gv = function (g) { try { g = JSON.parse(g || "{}"); } catch (e) { g = {}; } return [g.tester ? "tester" : "", g.backstage ? "backstage" : ""].filter(Boolean).join(", ") || "cup and room"; };
      box.innerHTML = '<h3>Envelopes</h3>' + ((p.parcels || []).length ? '<ul class="bs-list">' + p.parcels.map(function (x) {
        return '<li data-id="' + x.id + '"><b>' + esc(x.addressee) + '</b> ' + (x.label ? '(' + esc(x.label) + ') ' : '') + '· ' + gv(x.gives) + ' · ' +
          (x.status === "collected" ? 'collected ' + esc(x.claimed_at || "") + (x.claimed_name ? ' by the cup now named ' + esc(x.claimed_name) : '') : x.status === "cancelled" ? "taken back" : 'waiting in the drawer' + (key ? ' <button type="button" data-link>Copy invitation link</button> <button type="button" data-cancel>Take it back</button>' : '')) + '</li>';
      }).join("") + '</ul>' : '<p class="small">None yet.</p>') +
      '<h3>Members</h3>' + ((m.members || []).length ? '<ul class="bs-list">' + m.members.map(function (x) {
        var shown = x.shown === "name" ? 'name on the shelf: ' + esc(x.public_name) : x.shown === "private" ? "private" : "initials on the shelf";
        return '<li data-id="' + x.id + '"><b>' + esc(x.name) + '</b> · ' + esc(x.pattern) + ' · ' + shown + (x.status === "held" ? ' · <b>name waiting for you</b>' : x.status === "gone" ? ' · removed' : '') +
          (x.tester ? ' · tester' : '') + (x.backstage ? ' · backstage' : '') +
          (key ? ' <button type="button" data-set="' + (x.backstage ? "nobs" : "bs") + '">' + (x.backstage ? "No backstage" : "Let backstage") + '</button>' +
            (x.status === "held" ? ' <button type="button" data-set="live">Name is fine</button> <button type="button" data-set="initials">Initials only</button>' : '') +
            (x.status !== "gone" ? ' <button type="button" data-set="gone">Remove</button>' : ' <button type="button" data-set="live">Restore</button>') : '') + '</li>';
      }).join("") + '</ul>' : '<p class="small">Nobody has painted a cup yet.</p>');
      box.querySelectorAll("[data-link]").forEach(function (b) {
        b.addEventListener("click", function () {
          var url = "https://petuniaspeculiarium.com/?invite=" + b.closest("li").dataset.id;
          var done = function () { b.textContent = "Copied: " + url; };
          if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { prompt("Copy this link:", url); }); else prompt("Copy this link:", url);
        });
      });
      box.querySelectorAll("[data-cancel]").forEach(function (b) { b.addEventListener("click", function () { post({ action: "parcel_cancel", id: +b.closest("li").dataset.id }).then(draw); }); });
      box.querySelectorAll("[data-set]").forEach(function (b) {
        b.addEventListener("click", function () {
          var id = +b.closest("li").dataset.id, s = b.dataset.set, body = { action: "member_set", id: id };
          if (s === "bs") body.backstage = true; else if (s === "nobs") body.backstage = false; else if (s === "initials") { body.shown = "initials"; body.status = "live"; } else body.status = s;
          post(body).then(draw);
        });
      });
    }).catch(function () { box.innerHTML = '<p class="small">The worker couldn’t be reached.</p>'; });
  }
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    var to = $("parcel-to").value.trim(), word = $("parcel-word").value.trim();
    if (!to || word.length < 3) { say.textContent = "It needs a name on the front and a word of three letters or more."; return; }
    say.textContent = "Sealing...";
    post({ action: "parcel_make", addressee: to, word: word, label: $("parcel-label").value.trim(), tester: $("parcel-tester").checked, backstage: $("parcel-backstage").checked, preset: $("parcel-preset") ? $("parcel-preset").value : "", note: $("parcel-note") ? $("parcel-note").value.trim() : "" }).then(function (j) {
      if (!j.ok) { say.textContent = j.error || "It wouldn't seal."; return; }
      say.textContent = "Sealed and in the drawer. Give " + to + " the word yourself; it isn't stored anywhere you can read it again.";
      $("parcel-word").value = ""; if ($("parcel-note")) $("parcel-note").value = ""; draw();
    }).catch(function () { say.textContent = "The worker couldn't be reached."; });
  });
  fetch("data/notes.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (c) { api = String(c.api_url || "").replace(/\/$/, ""); draw(); }).catch(function () {});
})();

/* Notice board: pins approved notes from data/notes.json onto the cork. */
(function () {
  var board = document.getElementById("cork");
  var mini = document.getElementById("cork-mini");
  if (!board && !mini) return;
  if (mini) { board = mini; }
  var LIMIT = mini ? 3 : 1e9;
  var COLOURS = ["bone", "sage", "rose", "ochre", "lilac", "blue"];
  var esc = function (s) {
    return String(s || "").replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
  var safeLink = function (u) { return /^https?:\/\//i.test(u || "") ? u : ""; };
  fetch((mini ? "" : "") + "data/notes.json", { cache: "no-store" })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      var form = document.getElementById("pin-a-note");
      if (form) {
        if (data.form_url) { form.href = data.form_url; form.removeAttribute("aria-disabled"); }
        else {
          form.href = "mailto:petunia@petuniaspeculiarium.com?subject=A%20note%20for%20the%20board";
        }
      }
      var notes = (data.notes || []).slice();
      if (mini) notes = notes.slice(-LIMIT).reverse();
      notes.forEach(function (n, i) {
        var el = document.createElement("article");
        var colour = COLOURS.indexOf(n.colour) >= 0 ? n.colour : COLOURS[i % COLOURS.length];
        var tilt = ((i * 37) % 9) - 4;
        el.className = "note " + colour;
        el.style.setProperty("--tilt", tilt + "deg");
        el.style.setProperty("--delay", (i * 0.12) + "s");
        var link = safeLink(n.link);
        el.innerHTML = '<p class="msg">' + esc(n.message) + "</p>" +
          (link ? '<p class="att"><a href="' + esc(link) + '" rel="nofollow noopener" target="_blank">&#128206; See what they pinned</a></p>' : "") +
          '<p class="sig">' + esc(n.name || "Anonymous") + "</p>";
        board.appendChild(el);
      });
      if (mini) {
        var invite = document.createElement("article");
        invite.className = "note invite";
        invite.style.setProperty("--tilt", "3deg");
        invite.style.setProperty("--delay", (notes.length * 0.12) + "s");
        invite.innerHTML = '<p class="msg">Leave your greeting here!</p><p class="sig">you?</p>';
        board.appendChild(invite);
      }
    })
    .catch(function () {
      board.innerHTML = '<p class="empty">The board is being re-pinned. Do come back.</p>';
    });
})();

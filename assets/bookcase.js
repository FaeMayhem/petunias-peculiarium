/* Backstage (Marie, 11 Dec): the curator's desk links become books on Petunia's bookcase. Each heading is a shelf; each link is
   a book, stacked on its side the way she stacks them rather than shelved. Locked links keep their lock and their "stay out". */
(function () {
  "use strict";
  var desk = document.querySelector(".backstage .desk"); if (!desk) return;
  var COLS = ["#6b1f24", "#2a3d5c", "#2f4a32", "#5a3a1a", "#4a2440", "#1f1f24", "#7a5a24", "#3b2a20", "#5c2a1c", "#284a4a"];
  var case_ = document.createElement("div"); case_.className = "bookcase";
  var n = 0;
  desk.querySelectorAll("h3").forEach(function (h) {
    var ul = h.nextElementSibling; if (!ul || ul.tagName !== "UL") return;
    var shelf = document.createElement("div"); shelf.className = "shelf";
    var label = document.createElement("p"); label.className = "shelf-label"; label.textContent = h.textContent; shelf.appendChild(label);
    var row = document.createElement("div"); row.className = "shelf-row"; shelf.appendChild(row);
    var books = [];
    ul.querySelectorAll("a, span.bs-shut").forEach(function (b) { books.push(b); });
    // piles of up to three books, the widest at the bottom
    for (var i = 0; i < books.length; i += 3) {
      var pile = document.createElement("div"); pile.className = "pile";
      books.slice(i, i + 3).sort(function (a, b) { return b.textContent.length - a.textContent.length; }).forEach(function (b, k) {
        b.classList.add("book"); b.style.setProperty("--c", COLS[n++ % COLS.length]);
        b.style.setProperty("--w", Math.min(100, 62 + b.textContent.length * 1.6) + "%");
        b.style.setProperty("--tilt", ((n * 37) % 5 - 2) * .6 + "deg");
        pile.appendChild(b);
      });
      row.appendChild(pile);
    }
    // a skull bookend now and then: she can't help herself
    if (n % 2) { var sk = document.createElement("span"); sk.className = "bookend"; sk.setAttribute("aria-hidden", "true"); sk.textContent = "☠"; row.appendChild(sk); }
    case_.appendChild(shelf);
  });
  desk.replaceWith(case_);
})();

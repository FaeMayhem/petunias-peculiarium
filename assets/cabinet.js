/* Petunia's Peculiarium: small touches for the cabinet.
   - the ghost in the jar blinks now and then (and when you tap it on the home page)
   - a faint lamplight follows your finger or cursor
   - tap an episode image to see it large
   - "Open a drawer" takes you to a random episode, with a drawer sound
   - "Listen to the cabinet": optional clock and gaslight, off unless you switch it on */
(function () {
  var me = document.currentScript;
  var root = me ? me.src.replace(/assets\/cabinet\.js.*$/, "") : "/";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var EPISODES = [
    "episodes/ep01-forty-feet-down.html",
    "episodes/ep01-footnotes-pickwick.html",
    "episodes/bonus-spider-diary.html",
    "episodes/ep02-lady-in-black.html",
    "episodes/ep03-ether-dome.html",
    "episodes/ep04-turkey-for-mr-littlefield.html",
    "episodes/bonus-padihershef.html",
    "episodes/ep05-worth-his-weight-in-dimes.html",
    "episodes/ep06-boon-appetit.html",
    "episodes/ep07-a-long-winters-nap.html",
    "episodes/ep08-the-telephone-in-the-tomb.html"
  ];

  /* ---------- the ghost blinks ---------- */
  var jar = document.querySelector(".medallion");
  if (jar) {
    var open = jar.getAttribute("src");
    var shut = open.replace("jar-medallion.png", "jar-medallion-blink.png");
    new Image().src = shut;
    var blink = function (twice) {
      if (jar.classList.contains("reaching")) return;   // the ghost is out at the glass, reaching for the key
      jar.src = shut;
      setTimeout(function () {
        if (jar.classList.contains("reaching")) return;
        jar.src = open;
        if (twice) setTimeout(function () { blink(false); }, 160);
      }, twice ? 240 : 140);
    };
    var idle = function () {
      setTimeout(function () {
        if (!document.documentElement.classList.contains("calm")) blink(Math.random() < 0.3);
        idle();
      }, 5000 + Math.random() * 7000);
    };
    idle();
    if (!jar.closest("a")) {
      jar.style.cursor = "pointer";
      // keyboard: the jar is a button too, so Enter or Space taps the glass
      jar.setAttribute("tabindex", "0"); jar.setAttribute("role", "button");
      jar.setAttribute("aria-label", "A specimen jar holding a small ghost. Tap the glass.");
      jar.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); jar.click(); }
      });
      jar.addEventListener("click", function () {
        blink(true);
        if (!reduce) {
          jar.classList.remove("bob");
          void jar.offsetWidth;
          jar.classList.add("bob");
        }
      });
    }
  }

  /* ---------- lamplight ---------- */
  if (!reduce) {
    var lamp = document.createElement("div");
    lamp.className = "lamplight";
    document.body.appendChild(lamp);
    var move = function (x, y) {
      lamp.style.setProperty("--x", x + "px");
      lamp.style.setProperty("--y", y + "px");
      lamp.classList.add("on");
    };
    window.addEventListener("pointermove", function (e) { move(e.clientX, e.clientY); }, { passive: true });
    window.addEventListener("touchmove", function (e) {
      if (e.touches[0]) move(e.touches[0].clientX, e.touches[0].clientY);
    }, { passive: true });
  }

  /* ---------- lightbox ---------- */
  var box = null;
  var closeBox = function () { if (box) { box.remove(); box = null; } };
  document.addEventListener("click", function (e) {
    var a = e.target.closest("figure a");
    if (!a || !a.querySelector("img")) return;
    e.preventDefault();
    var fig = a.closest("figure");
    var cap = fig.querySelector("figcaption");
    box = document.createElement("div");
    box.className = "lightbox";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-label", "Enlarged image");
    box.innerHTML = '<button class="lb-close" aria-label="Close">&times;</button>' +
      '<img src="' + a.getAttribute("href") + '" alt="">' +
      (cap ? '<div class="lb-cap">' + cap.innerHTML + "</div>" : "");
    box.querySelector("img").alt = a.querySelector("img").alt;
    box.addEventListener("click", function (ev) { if (ev.target.tagName !== "A") closeBox(); });
    document.body.appendChild(box);
    box.querySelector(".lb-close").focus();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeBox(); });

  /* ---------- open a drawer ---------- */
  document.querySelectorAll("[data-drawer]").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.preventDefault();
      var here = location.pathname;
      var pick;
      do { pick = EPISODES[Math.floor(Math.random() * EPISODES.length)]; } while (here.indexOf(pick) !== -1 && EPISODES.length > 1);
      var go = function () { location.href = root + pick; };
      try {
        var s = new Audio(root + "assets/audio/drawer.mp3");
        s.volume = 0.7;
        var p = s.play();
        btn.classList.add("opening");
        setTimeout(go, 900);
        if (p && p.catch) p.catch(go);
      } catch (err) { go(); }
    });
  });

  /* ---------- listen to the cabinet ---------- */
  var tone = null;
  var sw = document.createElement("button");
  sw.className = "room-tone";
  // on the notice board the corners belong to the notes: on phones both floating buttons shrink to small round ones
  if (document.querySelector(".corkboard #cork")) document.documentElement.classList.add("board-page");
  sw.type = "button";
  sw.setAttribute("aria-pressed", "false");
  sw.innerHTML = '<span class="dot"></span>&#9834; Cabinet sounds';
  sw.title = "Listen to the cabinet: a ticking clock and gaslight";
  sw.addEventListener("click", function () {
    if (!tone) {
      tone = new Audio(root + "assets/audio/cabinet-room-tone.mp3");
      tone.loop = true;
      tone.volume = 0.25;                       // quieter (16 Dec, Marie)
      if (document.documentElement.classList.contains("witching")) {
        // after midnight the clock runs slow and low
        tone.preservesPitch = false; tone.mozPreservesPitch = false; tone.webkitPreservesPitch = false;
        tone.playbackRate = 0.8;
      }
    }
    if (tone.paused) {
      tone.play();
      sw.setAttribute("aria-pressed", "true");
      sw.classList.add("on");
    } else {
      tone.pause();
      sw.setAttribute("aria-pressed", "false");
      sw.classList.remove("on");
    }
  });
  document.body.appendChild(sw);
})();

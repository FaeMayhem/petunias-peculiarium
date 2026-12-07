/* Petunia's Peculiarium: a reanimation.
   The frame (bones), then the works (organs), then a good coat (skin),
   then the lever, the lightning, and... a twitch.
   Call window.PeculiariumReanimate.play(). Uses the anatomy stickers. */
(function () {
  "use strict";
  var me = document.currentScript;
  var root = me ? me.src.replace(/assets\/reanimate\.js.*$/, "") : "/";
  var S = root + "assets/stickers/";
  var calm = function () { return document.documentElement.classList.contains("calm"); };

  // final positions on a 360 x 580 stage: [file, left, top, width, rotate, mirror]
  var BONES = [
    ["spine.png", 150, 122, 60, 0],
    ["ribcage.png", 122, 128, 116, 0],
    ["skull.png", 146, 50, 68, 0, true],
    ["pelvis.png", 130, 248, 100, 0],
    ["humerus.png", 102, 140, 26, 10],
    ["humerus.png", 232, 140, 26, -10, true],
    ["forearm.png", 88, 234, 28, 8],
    ["forearm.png", 244, 234, 28, -8, true],
    ["hand-bones.png", 76, 326, 40, 6, true],
    ["hand-bones.png", 244, 326, 40, -6],
    ["femur.png", 146, 318, 30, 4],
    ["femur.png", 184, 318, 30, -4, true],
    ["shin.png", 146, 404, 30, 0],
    ["shin.png", 184, 404, 30, 0, true],
    ["foot.png", 140, 492, 26, -4],
    ["foot.png", 194, 492, 26, 4, true]
  ];
  var ORGANS = [
    ["brain.png", 152, 46, 58, 0],
    ["lungs.png", 132, 142, 96, 0],
    ["heart.png", 170, 168, 40, 0],
    ["liver.png", 138, 222, 62, 0],
    ["stomach.png", 182, 224, 46, 0],
    ["kidneys.png", 146, 258, 68, 0]
  ];
  var CAPTIONS = [
    [300, "Hold the lamp steady, Atticus."],
    [1800, "First, the frame."],
    [8200, "Then the works."],
    [11600, "And a good coat, for decency."],
    [13600, "Now. The lever."],
    [17000, "…Nothing?"],
    [18400, "There you are. Hold still while I take notes."]
  ];

  function skinSVG() {
    // a pale stitched figure laid over the frame and the works
    return '<svg class="ra-skin" viewBox="0 0 360 580" xmlns="http://www.w3.org/2000/svg"><g fill="rgba(214,226,205,0.86)" stroke="#4a5a46" stroke-width="2" stroke-linejoin="round">' +
      '<path d="M118 140 L100 150 L90 238 L80 330 L74 360 L80 392 L100 396 L116 380 L118 336 L122 246 L132 160 Z"/><path d="M 242 140 L 260 150 L 270 238 L 280 330 L 286 360 L 280 392 L 260 396 L 244 380 L 242 336 L 238 246 L 228 160 Z"/><path d="M136 300 L140 410 L144 490 L136 520 L136 552 L170 554 L172 520 L170 490 L176 410 L180 330 Z"/><path d="M 224 300 L 220 410 L 216 490 L 224 520 L 224 552 L 190 554 L 188 520 L 190 490 L 184 410 L 180 330 Z"/><path d="M150 130 L210 130 L214 140 L246 148 L238 250 L230 300 L232 338 L180 350 L128 338 L130 300 L122 250 L114 148 L146 140 Z"/><path d="M180 44 C150 44 144 70 144 90 C144 116 160 132 180 132 C200 132 216 116 216 90 C216 70 210 44 180 44 Z"/></g>' +
      '<g fill="none" stroke="#5b2a2a" stroke-width="1.6" stroke-linecap="round"><path d="M180 142v190"/>' +
      '<path d="M175 156h10M175 172h10M175 188h10M175 204h10M175 220h10M175 236h10M175 252h10M175 268h10M175 284h10M175 300h10M175 316h10"/>' +
      '<path d="M150 120q30 10 60 0M156 115l-1 9M168 119v9M180 120v9M192 119v9M204 115l1 9"/>' +
      '<path d="M96 240l26 4M238 244l26-4M140 408l36 0M184 408l36 0M80 330l38 2M242 332l38-2"/></g>' +
      '<g class="ra-eyes"><circle cx="168" cy="92" r="5"/><circle cx="192" cy="92" r="5"/></g></svg>';
  }
  function stageHTML() {
    return '<div class="ra-stage">' +
      '<div class="ra-window"></div><div class="ra-slab"><i></i><i></i><i></i></div>' +
      '<svg class="ra-coil" viewBox="0 0 60 160"><rect x="20" y="40" width="20" height="100" rx="4" fill="#6b3f2a" stroke="#2a140c" stroke-width="2"/>' +
      '<g stroke="#c9a063" stroke-width="3">' + [50, 60, 70, 80, 90, 100, 110, 120].map(function (y) { return '<line x1="18" y1="' + y + '" x2="42" y2="' + y + '"/>'; }).join("") + '</g>' +
      '<circle cx="30" cy="26" r="16" fill="#c9a063" stroke="#5e4220" stroke-width="2"/><rect x="10" y="138" width="40" height="14" rx="3" fill="#3a1d12"/></svg>' +
      '<div class="ra-lever"><span class="handle"></span></div>' +
      '<div class="ra-parts"></div>' +
      '<svg class="ra-bolts" viewBox="0 0 360 580"><polyline points="40,70 90,110 70,130 140,170 120,190 180,220"/><polyline points="40,70 70,160 50,190 110,260 90,300 160,330"/><polyline points="320,0 280,60 300,80 230,120 250,140 200,180"/></svg>' +
      '<img class="ra-ghost ra-petunia" src="' + S + 'ghost-petunia-normal.svg" alt="">' +
      '<img class="ra-ghost ra-atticus" src="' + S + 'ghost-atticus-normal.svg" alt="">' +
      '<p class="ra-caption" aria-live="polite"></p>' +
      '</div><button type="button" class="sc-close ra-close">Close</button>';
  }
  function thunder() {
    try {
      var A = window.AudioContext || window.webkitAudioContext, ctx = new A(), t = ctx.currentTime;
      var len = Math.floor(ctx.sampleRate * 2.4), buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0);
      for (var k = 0; k < len; k++) d[k] = (Math.random() * 2 - 1) * Math.pow(1 - k / len, 2.2) * (k < 2000 ? k / 2000 : 1);
      var src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      f.type = "lowpass"; f.frequency.value = 380; g.gain.value = 0.9;
      src.buffer = buf; src.connect(f).connect(g).connect(ctx.destination); src.start(t);
      var o = ctx.createOscillator(), g2 = ctx.createGain();
      o.type = "sawtooth"; o.frequency.setValueAtTime(1400, t); o.frequency.exponentialRampToValueAtTime(90, t + 0.35);
      g2.gain.setValueAtTime(0.12, t); g2.gain.exponentialRampToValueAtTime(0.0001, t + 0.4);
      o.connect(g2).connect(ctx.destination); o.start(t); o.stop(t + 0.45);
    } catch (e) {}
  }
  function place(img, p, fromAbove) {
    img.style.left = p[1] + "px"; img.style.top = p[2] + "px"; img.style.width = p[3] + "px";
    var final = "rotate(" + p[4] + "deg)" + (p[5] ? " scaleX(-1)" : "");
    img.dataset.final = final;
    var dx = (Math.random() < 0.5 ? -1 : 1) * (240 + Math.random() * 120), dy = fromAbove ? -420 : (Math.random() - 0.5) * 500;
    img.style.transform = "translate(" + dx + "px," + dy + "px) rotate(" + ((Math.random() - 0.5) * 720) + "deg)" + (p[5] ? " scaleX(-1)" : "");
  }

  function play() {
    if (document.querySelector(".ra-wrap")) return;
    var wrap = document.createElement("div");
    wrap.className = "ra-wrap";
    wrap.setAttribute("role", "dialog");
    wrap.setAttribute("aria-modal", "true");
    wrap.setAttribute("aria-label", "A reanimation, by Dr. P. Pickman");
    wrap.innerHTML = stageHTML();
    document.body.appendChild(wrap);
    var stage = wrap.querySelector(".ra-stage"), parts = wrap.querySelector(".ra-parts"), cap = wrap.querySelector(".ra-caption");
    var timers = [];
    var later = function (ms, fn) { timers.push(setTimeout(fn, ms)); };
    var fit = function () {
      var s = Math.min((window.innerWidth - 16) / 360, (window.innerHeight - 90) / 580);
      stage.style.transform = "scale(" + s + ")";
      stage.style.marginBottom = (580 * (s - 1)) + "px";
      stage.style.marginRight = (360 * (s - 1)) + "px";
    };
    fit(); window.addEventListener("resize", fit);
    var close = function () { timers.forEach(clearTimeout); window.removeEventListener("resize", fit); wrap.remove(); };
    wrap.querySelector(".ra-close").addEventListener("click", close);

    var add = function (p, cls, fromAbove) {
      var img = document.createElement("img");
      img.src = S + p[0]; img.alt = ""; img.className = "ra-part " + cls;
      place(img, p, fromAbove);
      parts.appendChild(img);
      return img;
    };
    var bones = BONES.map(function (p) { return add(p, "bone"); });
    var organs = ORGANS.map(function (p) { return add(p, "organ", true); });
    parts.insertAdjacentHTML("beforeend", skinSVG());
    var skin = parts.querySelector(".ra-skin");
    var pet = wrap.querySelector(".ra-petunia"), att = wrap.querySelector(".ra-atticus");
    var land = function (img) { img.classList.add("in"); img.style.transform = img.dataset.final; };

    CAPTIONS.forEach(function (c) { later(c[0], function () { cap.textContent = c[1]; }); });
    if (calm()) {
      bones.concat(organs).forEach(land);
      skin.classList.add("in"); stage.classList.add("alive");
      cap.textContent = "There you are. Hold still while I take notes.";
      return;
    }
    later(200, function () { stage.classList.add("lit"); });
    bones.forEach(function (b, i) { later(1800 + i * 380, function () { land(b); }); });
    organs.forEach(function (o, i) { later(8200 + i * 500, function () { land(o); }); });
    later(11600, function () { skin.classList.add("in"); });
    later(13600, function () { pet.src = S + "ghost-petunia-happy.svg"; wrap.querySelector(".ra-lever").classList.add("pulled"); });
    [14300, 15000, 15800].forEach(function (t, i) {
      later(t, function () {
        stage.classList.remove("zap"); void stage.offsetWidth; stage.classList.add("zap");
        if (i === 0) { thunder(); att.src = S + "ghost-atticus-surprised.svg"; }
      });
    });
    later(16600, function () { stage.classList.remove("zap"); });
    later(17000, function () { pet.src = S + "ghost-petunia-curious.svg"; });
    later(18200, function () {
      stage.classList.add("alive");
      pet.src = S + "ghost-petunia-happy.svg";
      att.src = S + "ghost-atticus-sleepy.svg";
      att.classList.add("fainted");
    });
    later(22500, function () {
      cap.innerHTML = "<em>One day you'll gather every bone and organ yourself. Then we'll see what happens.</em>";
    });
  }
  window.PeculiariumReanimate = { play: play };
})();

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

  // final positions on a 360 x 580 stage: [file, left, top, width, rotate, flip]
  // Anatomical position, facing us: thumbs, big toes, femur heads and ulnas follow the body's own left and right.
  var BONES = [
    ["skull.png", 151, 40, 58, 0],
    ["ribcage.png", 132, 104, 96, 0],
    ["spine.png", 168, 204, 24, 0],
    ["pelvis.png", 128, 244, 104, 0],
    ["humerus.png", 108, 114, 24, 6],
    ["humerus.png", 228, 114, 24, -6, "scaleX(-1)"],
    ["forearm.png", 101, 203, 24, 4],
    ["forearm.png", 235, 203, 24, -4, "scaleX(-1)"],
    ["hand-bones.png", 89, 282, 34, -4, "scaleY(-1)"],
    ["hand-bones.png", 237, 282, 34, 184],
    ["femur.png", 128, 280, 40, -3, "scaleX(-1)"],
    ["femur.png", 192, 280, 40, 3],
    ["shin.png", 132, 394, 36, -1, "scaleX(-1)"],
    ["shin.png", 192, 394, 36, 1],
    ["foot.png", 134, 498, 28, 4, "scaleX(-1)"],
    ["foot.png", 198, 498, 28, -4]
  ];
  var ORGANS = [
    ["brain.png", 154, 42, 46, 0],
    ["eyeball.png", 164, 63, 11, 0],
    ["eyeball.png", 185, 63, 11, 0],
    ["tongue.png", 174, 82, 12, 0],
    ["larynx.png", 172, 92, 16, 0],
    ["lungs.png", 137, 112, 86, 0],
    ["heart.png", 172, 140, 30, 0],
    ["liver.png", 134, 194, 54, 0],
    ["spleen.png", 208, 196, 20, 0],
    ["stomach.png", 182, 194, 38, 0],
    ["kidneys.png", 151, 220, 58, 0],
    ["guts.png", 143, 228, 74, 0]
  ];
  var CAPTIONS = [
    [300, "Hold the lamp steady, Atticus."],
    [1800, "First, the frame."],
    [8200, "Then the works."],
    [12400, "And a good coat, for decency."],
    [14400, "Now. The lever."],
    [17800, "…Nothing?"],
    [19200, "There you are. Hold still while I take notes."]
  ];

  function skinSVG() {
    // a pale stitched figure laid over the frame and the works; solid, so all of it goes inside
    return '<svg class="ra-skin" viewBox="0 0 360 580" xmlns="http://www.w3.org/2000/svg">' +
      '<defs><radialGradient id="raSkinG" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#dfe6d2"/><stop offset="1" stop-color="#b9c7ae"/></radialGradient></defs>' +
      '<g fill="url(#raSkinG)" stroke="#4a5a46" stroke-width="2" stroke-linejoin="round"><path d="M166 98 C161.0 100.0 168.3 107.0 164 110 C159.7 113.0 148.0 114.3 140 116 C132.0 117.7 121.7 116.3 116 120 C110.3 123.7 108.3 129.3 106 138 C103.7 146.7 103.0 160.7 102 172 C101.0 183.3 100.7 193.7 100 206 C99.3 218.3 98.7 232.7 98 246 C97.3 259.3 97.3 276.7 96 286 C94.7 295.3 91.0 294.7 90 302 C89.0 309.3 88.3 323.3 90 330 C91.7 336.7 96.3 339.7 100 342 C103.7 344.3 108.3 345.7 112 344 C115.7 342.3 120.3 340.7 122 332 C123.7 323.3 121.7 305.7 122 292 C122.3 278.3 123.3 263.3 124 250 C124.7 236.7 124.7 225.3 126 212 C127.3 198.7 130.7 180.3 132 170 C133.3 159.7 134.0 145.0 134 150 C134.0 155.0 132.7 185.7 132 200 C131.3 214.3 129.7 226.7 130 236 C130.3 245.3 134.3 247.0 134 256 C133.7 265.0 129.3 279.0 128 290 C126.7 301.0 125.7 310.0 126 322 C126.3 334.0 128.7 349.0 130 362 C131.3 375.0 133.7 387.0 134 400 C134.3 413.0 131.3 424.0 132 440 C132.7 456.0 138.0 482.7 138 496 C138.0 509.3 133.3 510.7 132 520 C130.7 529.3 128.3 544.3 130 552 C131.7 559.7 136.0 563.7 142 566 C148.0 568.3 161.7 571.7 166 566 C170.3 560.3 168.0 543.0 168 532 C168.0 521.0 165.7 514.3 166 500 C166.3 485.7 169.0 462.7 170 446 C171.0 429.3 171.0 414.0 172 400 C173.0 386.0 174.7 372.0 176 362 C177.3 352.0 178.7 340.0 180 340 C181.3 340.0 182.7 352.0 184 362 C185.3 372.0 187.0 386.0 188 400 C189.0 414.0 189.0 429.3 190 446 C191.0 462.7 193.7 485.7 194 500 C194.3 514.3 192.0 521.0 192 532 C192.0 543.0 189.7 560.3 194 566 C198.3 571.7 212.0 568.3 218 566 C224.0 563.7 228.3 559.7 230 552 C231.7 544.3 229.3 529.3 228 520 C226.7 510.7 222.0 509.3 222 496 C222.0 482.7 227.3 456.0 228 440 C228.7 424.0 225.7 413.0 226 400 C226.3 387.0 228.7 375.0 230 362 C231.3 349.0 233.7 334.0 234 322 C234.3 310.0 233.3 301.0 232 290 C230.7 279.0 226.3 265.0 226 256 C225.7 247.0 229.7 245.3 230 236 C230.3 226.7 228.7 214.3 228 200 C227.3 185.7 226.0 155.0 226 150 C226.0 145.0 226.7 159.7 228 170 C229.3 180.3 232.7 198.7 234 212 C235.3 225.3 235.3 236.7 236 250 C236.7 263.3 237.7 278.3 238 292 C238.3 305.7 236.3 323.3 238 332 C239.7 340.7 244.3 342.3 248 344 C251.7 345.7 256.3 344.3 260 342 C263.7 339.7 268.3 336.7 270 330 C271.7 323.3 271.0 309.3 270 302 C269.0 294.7 265.3 295.3 264 286 C262.7 276.7 262.7 259.3 262 246 C261.3 232.7 260.7 218.3 260 206 C259.3 193.7 259.0 183.3 258 172 C257.0 160.7 256.3 146.7 254 138 C251.7 129.3 249.7 123.7 244 120 C238.3 116.3 228.0 117.7 220 116 C212.0 114.3 200.3 113.0 196 110 C191.7 107.0 199.0 100.0 194 98 C189.0 96.0 171.0 96.0 166 98Z"/><path d="M180 37 C155 37 149 57 149 71 C149 92 162 105 180 105 C198 105 211 92 211 71 C211 57 205 37 180 37 Z"/></g>' +
      '<g fill="none" stroke="#5b2a2a" stroke-width="1.6" stroke-linecap="round"><path d="M180 112v210"/>' +
      '<path d="M175 122h10M175 137h10M175 152h10M175 167h10M175 182h10M175 197h10M175 212h10M175 227h10M175 242h10M175 257h10M175 272h10M175 287h10M175 302h10M175 317h10"/>' +
      '<path d="M154 95q26 8 52 0M160 92l-1 8M170 95v8M180 96v8M190 95v8M200 92l1 8"/>' +
      '<path d="M101 207l25 2M234 209l25-2M97 288l25 1M238 289l25-1M134 400l38 0M188 400l38 0"/></g>' +
      '<g fill="none" stroke="#7d8a72" stroke-width="1.4" stroke-linecap="round"><path d="M172 82q8 4 16 0M174 94q6 2 12 0"/></g>' +
      '<g class="ra-eyes"><circle cx="169" cy="69" r="4.5"/><circle cx="191" cy="69" r="4.5"/></g></svg>';
  }
  function stageHTML() {
    return '<div class="ra-box"><div class="ra-stage">' +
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
      '</div></div><button type="button" class="sc-close ra-close">Close</button>';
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
    var flip = p[5] ? " " + p[5] : "";
    var final = "rotate(" + p[4] + "deg)" + flip;
    img.dataset.final = final;
    var dx = (Math.random() < 0.5 ? -1 : 1) * (240 + Math.random() * 120), dy = fromAbove ? -420 : (Math.random() - 0.5) * 500;
    img.style.transform = "translate(" + dx + "px," + dy + "px) rotate(" + ((Math.random() - 0.5) * 720) + "deg)" + flip;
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
    var box = wrap.querySelector(".ra-box");
    var fit = function () {
      var w = document.documentElement.clientWidth || window.innerWidth, h = window.innerHeight;
      var s = Math.min((w - 16) / 360, (h - 80) / 580);
      stage.style.transform = "scale(" + s + ")";
      box.style.width = (360 * s) + "px";
      box.style.height = (580 * s) + "px";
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
    organs.forEach(function (o, i) { later(8200 + i * 300, function () { land(o); }); });
    later(12400, function () { skin.classList.add("in"); });
    later(14400, function () { pet.src = S + "ghost-petunia-happy.svg"; wrap.querySelector(".ra-lever").classList.add("pulled"); });
    [15100, 15800, 16600].forEach(function (t, i) {
      later(t, function () {
        stage.classList.remove("zap"); void stage.offsetWidth; stage.classList.add("zap");
        if (i === 0) { thunder(); att.src = S + "ghost-atticus-surprised.svg"; }
      });
    });
    later(17400, function () { stage.classList.remove("zap"); });
    later(17800, function () { pet.src = S + "ghost-petunia-curious.svg"; });
    later(19000, function () {
      stage.classList.add("alive");
      pet.src = S + "ghost-petunia-happy.svg";
      att.src = S + "ghost-atticus-sleepy.svg";
      att.classList.add("fainted");
    });
    later(23300, function () {
      cap.innerHTML = "<em>One day you'll gather every bone and organ yourself. Then we'll see what happens.</em>";
    });
  }
  window.PeculiariumReanimate = { play: play };
})();

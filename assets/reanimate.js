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
    ["eyeball.png", 186, 62, 13, 0, "scaleX(-1)"],   // the skull is in profile: both eyes sit at its socket
    ["eyeball.png", 189, 65, 13, 0, "scaleX(-1)"],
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
    // a pale, stitched, engraved coat that wraps the whole frame: outline traced around the bones,
    // grain and mottling from SVG noise, engraved hatching toward the edges, anatomy lines, stitches
    return '<svg class="ra-skin" viewBox="0 0 360 580" xmlns="http://www.w3.org/2000/svg"><defs><path id="raSkinP" d="M180.0 31.0 C174.3 31.0 167.8 32.7 163.0 35.0 C158.2 37.3 154.0 40.7 151.0 45.0 C148.0 49.3 146.0 55.7 145.0 61.0 C144.0 66.3 144.7 72.3 145.0 77.0 C145.3 81.7 145.8 85.8 147.0 89.0 C148.2 92.2 150.0 94.2 152.0 96.0 C154.0 97.8 159.7 99.0 159.0 100.0 C158.3 101.0 152.5 101.3 148.0 102.0 C143.5 102.7 137.0 103.2 132.0 104.0 C127.0 104.8 122.2 105.7 118.0 107.0 C113.8 108.3 109.8 109.5 107.0 112.0 C104.2 114.5 101.8 115.7 101.0 122.0 C100.2 128.3 101.8 140.3 102.0 150.0 C102.2 159.7 102.5 171.0 102.0 180.0 C101.5 189.0 100.0 196.0 99.0 204.0 C98.0 212.0 96.5 219.3 96.0 228.0 C95.5 236.7 96.0 247.3 96.0 256.0 C96.0 264.7 97.8 273.7 96.0 280.0 C94.2 286.3 87.2 288.8 85.0 294.0 C82.8 299.2 82.3 305.3 83.0 311.0 C83.7 316.7 86.5 322.8 89.0 328.0 C91.5 333.2 94.7 338.7 98.0 342.0 C101.3 345.3 105.3 347.7 109.0 348.0 C112.7 348.3 117.5 348.7 120.0 344.0 C122.5 339.3 123.0 328.3 124.0 320.0 C125.0 311.7 125.0 297.0 126.0 294.0 C127.0 291.0 128.8 296.3 130.0 302.0 C131.2 307.7 132.5 319.7 133.0 328.0 C133.5 336.3 133.3 344.7 133.0 352.0 C132.7 359.3 132.0 366.0 131.0 372.0 C130.0 378.0 127.3 382.5 127.0 388.0 C126.7 393.5 128.2 397.7 129.0 405.0 C129.8 412.3 131.2 421.5 132.0 432.0 C132.8 442.5 134.2 458.0 134.0 468.0 C133.8 478.0 131.8 484.7 131.0 492.0 C130.2 499.3 129.5 504.0 129.0 512.0 C128.5 520.0 127.8 531.8 128.0 540.0 C128.2 548.2 127.8 556.0 130.0 561.0 C132.2 566.0 136.7 568.3 141.0 570.0 C145.3 571.7 152.0 571.8 156.0 571.0 C160.0 570.2 163.2 569.0 165.0 565.0 C166.8 561.0 166.7 554.2 167.0 547.0 C167.3 539.8 166.7 530.5 167.0 522.0 C167.3 513.5 168.5 505.0 169.0 496.0 C169.5 487.0 169.8 478.7 170.0 468.0 C170.2 457.3 169.8 442.5 170.0 432.0 C170.2 421.5 170.7 412.7 171.0 405.0 C171.3 397.3 172.7 391.8 172.0 386.0 C171.3 380.2 168.3 375.3 167.0 370.0 C165.7 364.7 163.5 358.8 164.0 354.0 C164.5 349.2 167.3 343.8 170.0 341.0 C172.7 338.2 176.7 337.0 180.0 337.0 C183.3 337.0 187.3 338.2 190.0 341.0 C192.7 343.8 195.5 349.2 196.0 354.0 C196.5 358.8 194.3 364.7 193.0 370.0 C191.7 375.3 188.7 380.2 188.0 386.0 C187.3 391.8 188.7 397.3 189.0 405.0 C189.3 412.7 189.8 421.5 190.0 432.0 C190.2 442.5 189.8 457.3 190.0 468.0 C190.2 478.7 190.5 487.0 191.0 496.0 C191.5 505.0 192.7 513.5 193.0 522.0 C193.3 530.5 192.7 539.8 193.0 547.0 C193.3 554.2 193.2 561.0 195.0 565.0 C196.8 569.0 200.0 570.2 204.0 571.0 C208.0 571.8 214.7 571.7 219.0 570.0 C223.3 568.3 227.8 566.0 230.0 561.0 C232.2 556.0 231.8 548.2 232.0 540.0 C232.2 531.8 231.5 520.0 231.0 512.0 C230.5 504.0 229.8 499.3 229.0 492.0 C228.2 484.7 226.2 478.0 226.0 468.0 C225.8 458.0 227.2 442.5 228.0 432.0 C228.8 421.5 230.2 412.3 231.0 405.0 C231.8 397.7 233.3 393.5 233.0 388.0 C232.7 382.5 230.0 378.0 229.0 372.0 C228.0 366.0 227.3 359.3 227.0 352.0 C226.7 344.7 226.5 336.3 227.0 328.0 C227.5 319.7 228.8 307.7 230.0 302.0 C231.2 296.3 233.0 291.0 234.0 294.0 C235.0 297.0 235.0 311.7 236.0 320.0 C237.0 328.3 237.5 339.3 240.0 344.0 C242.5 348.7 247.3 348.3 251.0 348.0 C254.7 347.7 258.7 345.3 262.0 342.0 C265.3 338.7 268.5 333.2 271.0 328.0 C273.5 322.8 276.3 316.7 277.0 311.0 C277.7 305.3 277.2 299.2 275.0 294.0 C272.8 288.8 265.8 286.3 264.0 280.0 C262.2 273.7 264.0 264.7 264.0 256.0 C264.0 247.3 264.5 236.7 264.0 228.0 C263.5 219.3 262.0 212.0 261.0 204.0 C260.0 196.0 258.5 189.0 258.0 180.0 C257.5 171.0 257.8 159.7 258.0 150.0 C258.2 140.3 259.8 128.3 259.0 122.0 C258.2 115.7 255.8 114.5 253.0 112.0 C250.2 109.5 246.2 108.3 242.0 107.0 C237.8 105.7 233.0 104.8 228.0 104.0 C223.0 103.2 216.5 102.7 212.0 102.0 C207.5 101.3 201.7 101.0 201.0 100.0 C200.3 99.0 206.0 97.8 208.0 96.0 C210.0 94.2 211.8 92.2 213.0 89.0 C214.2 85.8 214.7 81.7 215.0 77.0 C215.3 72.3 216.0 66.3 215.0 61.0 C214.0 55.7 212.0 49.3 209.0 45.0 C206.0 40.7 201.8 37.3 197.0 35.0 C192.2 32.7 185.7 31.0 180.0 31.0Z"/><clipPath id="raSkinClip"><use href="#raSkinP"/></clipPath><radialGradient id="raSkinG" cx="50%" cy="38%" r="65%"><stop offset="0" stop-color="#e8dfc9"/><stop offset="0.6" stop-color="#d9cbaa"/><stop offset="1" stop-color="#bba67f"/></radialGradient><filter id="raGrain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/><feColorMatrix values="0 0 0 0 0.36  0 0 0 0 0.27  0 0 0 0 0.18  0.55 0 0 0 -0.17"/></filter><filter id="raMottle" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="11"/><feColorMatrix values="0 0 0 0 0.42  0 0 0 0 0.47  0 0 0 0 0.36  1.1 0 0 0 -0.52"/></filter><pattern id="raHatch" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><line x1="0" y1="0" x2="0" y2="3.2" stroke="#4f3e2a" stroke-width="0.8"/></pattern><filter id="raSoft"><feGaussianBlur stdDeviation="8"/></filter><mask id="raEdge" maskUnits="userSpaceOnUse" x="0" y="0" width="360" height="580"><rect width="360" height="580" fill="#fff"/><use href="#raSkinP" fill="#000" filter="url(#raSoft)"/></mask></defs><use href="#raSkinP" fill="url(#raSkinG)"/><g clip-path="url(#raSkinClip)"><rect width="360" height="580" filter="url(#raMottle)"/><rect width="360" height="580" filter="url(#raGrain)"/><g mask="url(#raEdge)"><rect width="360" height="580" fill="#6e5a3c" opacity="0.45"/><rect width="360" height="580" fill="url(#raHatch)" opacity="0.8"/></g></g><g fill="none" stroke="#5a4630" stroke-width="0.9" stroke-linecap="round" opacity="0.75"><path d="M150 108 Q165 113 176 111"/><path d="M141 138 Q160 162 178 150"/><path d="M152 212 Q146 252 158 300"/><path d="M149 312 Q163 324 174 334"/><path d="M125 128 Q124 210 122 282"/><path d="M100 205 Q106 208 112 205"/><path d="M97 286 Q108 290 120 286"/><path d="M99 330 L97 343"/><path d="M105 333 L105 346"/><path d="M111 333 L113 345"/><path d="M118 310 Q123 320 119 331"/><path d="M139 392 Q151 386 163 392"/><path d="M139 404 Q151 410 163 404"/><path d="M150 420 Q146 455 150 490"/><path d="M137 499 Q141 503 137 508"/><path d="M141 566 L141 560"/><path d="M148 568 L148 561"/><path d="M155 568 L155 561"/><path d="M161 566 L161 560"/><path d="M147 64 Q142 69 147 77"/><path d="M163 58 Q169 55 175 58"/><path d="M 210 108 Q 195 113 184 111"/><path d="M 219 138 Q 200 162 182 150"/><path d="M 208 212 Q 214 252 202 300"/><path d="M 211 312 Q 197 324 186 334"/><path d="M 235 128 Q 236 210 238 282"/><path d="M 260 205 Q 254 208 248 205"/><path d="M 263 286 Q 252 290 240 286"/><path d="M 261 330 L 263 343"/><path d="M 255 333 L 255 346"/><path d="M 249 333 L 247 345"/><path d="M 242 310 Q 237 320 241 331"/><path d="M 221 392 Q 209 386 197 392"/><path d="M 221 404 Q 209 410 197 404"/><path d="M 210 420 Q 214 455 210 490"/><path d="M 223 499 Q 219 503 223 508"/><path d="M 219 566 L 219 560"/><path d="M 212 568 L 212 561"/><path d="M 205 568 L 205 561"/><path d="M 199 566 L 199 560"/><path d="M 213 64 Q 218 69 213 77"/><path d="M 197 58 Q 191 55 185 58"/><path d="M180 64 Q176 73 177 77 Q180 79 183 77"/><ellipse cx="180" cy="250" rx="2" ry="3"/><path d="M160 180 Q180 186 200 180"/><path d="M158 194 Q180 200 202 194"/></g><use href="#raSkinP" fill="none" stroke="#3d2e1e" stroke-width="1.8" stroke-linejoin="round"/><g fill="none" stroke="#5b2a2a" stroke-width="1.4" stroke-linecap="round"><path d="M154 113 L180 140 L206 113 M180 140 V300"/><path d="M151.1 115.8 L156.9 110.2 M203.1 110.2 L208.9 115.8 M155.5 120.3 L161.2 114.7 M198.8 114.7 L204.5 120.3 M159.8 124.8 L165.5 119.2 M194.5 119.2 L200.2 124.8 M164.1 129.3 L169.9 123.7 M190.1 123.7 L195.9 129.3 M168.5 133.8 L174.2 128.2 M185.8 128.2 L191.5 133.8 M172.8 138.3 L178.5 132.7 M181.5 132.7 L187.2 138.3 M177.1 142.8 L182.9 137.2 M177.1 137.2 L182.9 142.8 M176.0 150.0 L184.0 150.0 M176.0 163.0 L184.0 163.0 M176.0 176.0 L184.0 176.0 M176.0 189.0 L184.0 189.0 M176.0 202.0 L184.0 202.0 M176.0 215.0 L184.0 215.0 M176.0 228.0 L184.0 228.0 M176.0 241.0 L184.0 241.0 M176.0 254.0 L184.0 254.0 M176.0 267.0 L184.0 267.0 M176.0 280.0 L184.0 280.0 M176.0 293.0 L184.0 293.0 "/><path d="M168 87 Q180 92 192 87"/><path d="M170.0 85.5 L170.0 91.5 M174.4 86.5 L174.4 92.5 M178.8 86.5 L178.8 92.5 M183.2 86.5 L183.2 92.5 M187.6 86.5 L187.6 92.5 M192.0 85.5 L192.0 91.5 "/><path d="M158 99 Q180 106 202 99"/><path d="M161.0 98.5 L161.0 104.5 M169.0 100.0 L169.0 106.0 M177.0 100.0 L177.0 106.0 M185.0 100.0 L185.0 106.0 M193.0 100.0 L193.0 106.0 M201.0 98.5 L201.0 104.5 "/><path d="M104 126 Q115 117 127 126"/><path d="M 256 126 Q 245 117 233 126"/><path d="M106.2 120.1 L107.8 125.9 M115.0 118.0 L115.0 124.0 M123.8 120.1 L122.2 125.9 M253.8 120.1 L252.2 125.9 M245.0 118.0 L245.0 124.0 M236.2 120.1 L237.8 125.9 "/><path d="M129 354 Q150 360 168 352"/><path d="M 231 354 Q 210 360 192 352"/><path d="M134.0 353.5 L134.0 359.5 M142.0 355.0 L142.0 361.0 M150.0 355.0 L150.0 361.0 M158.0 355.0 L158.0 361.0 M166.0 353.5 L166.0 359.5 M226.0 353.5 L226.0 359.5 M218.0 355.0 L218.0 361.0 M210.0 355.0 L210.0 361.0 M202.0 355.0 L202.0 361.0 M194.0 353.5 L194.0 359.5 "/></g><g class="ra-eyes"><circle cx="169" cy="69" r="4.5"/><circle cx="191" cy="69" r="4.5"/></g><g fill="none" stroke="#3d2e1e" stroke-width="1" stroke-linecap="round"><path d="M163 66 Q169 62 175 66"/><path d="M185 66 Q191 62 197 66"/></g></svg>';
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
      img.src = S + p[0] + "?v=2"; img.alt = ""; img.className = "ra-part " + cls;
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
  window.PeculiariumReanimate = { play: play, bones: BONES, organs: ORGANS, skin: skinSVG };
})();

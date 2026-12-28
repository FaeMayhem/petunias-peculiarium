/* The music room's sounds (28 Dec 2026): the player piano's rolls, plucked strings, held notes. Taken out of rooms.js, which still has its own copy for the picture room;
   when that room goes, this file is the only one (tests/house3d.test.js keeps the rolls the same until then). Everything is worked out here, nothing is a recording.
   Loaded by the one-house page when somebody walks into the music room. */
(function () {
  'use strict';
  var ac = null;
  function ctx() { try {             // sounds play in calm-motion mode too (16 Dec: calm is about movement, not sound)
     ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } }
  function noise(dur, freq, vol) {
    var c = ctx(); if (!c) return; var b = c.createBuffer(1, c.sampleRate * dur, c.sampleRate), d = b.getChannelData(0);
    for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
    var s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq || 2000; g.gain.value = vol || .1;
    s.connect(f); f.connect(g); g.connect(c.destination); s.start();
  }
  function mtof(m) { return 440 * Math.pow(2, (m - 69) / 12); }
  function pianoNote(f, t0, dur, vol) {
    var c = ctx(); if (!c) return;
    var g = c.createGain(), lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2600;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + .01); g.gain.exponentialRampToValueAtTime(vol * .35, t0 + .25); g.gain.exponentialRampToValueAtTime(.0001, t0 + dur + .6);
    [[1, 'triangle', 1], [2, 'sine', .35], [1.003, 'triangle', .5]].forEach(function (h) {      // a slightly honky, out-of-true upright
      var o = c.createOscillator(), og = c.createGain(); o.type = h[1]; o.frequency.value = f * h[0]; og.gain.value = h[2]; o.connect(og); og.connect(g); o.start(t0); o.stop(t0 + dur + .7);
    });
    g.connect(lp); lp.connect(c.destination);
  }
  function pluck(f, t0, vol, damp) {                    // a plucked string (Karplus-Strong): harp, banjo, a pizzicato fiddle
    var c = ctx(); if (!c) return; var n = Math.round(c.sampleRate / f), len = Math.round(c.sampleRate * 2.2), b = c.createBuffer(1, len, c.sampleRate), d = b.getChannelData(0), ring = new Float32Array(n);
    for (var i = 0; i < n; i++) ring[i] = Math.random() * 2 - 1; var k = 0, dm = damp || .996;
    for (i = 0; i < len; i++) { var nx = (k + 1) % n; d[i] = ring[k]; ring[k] = (ring[k] + ring[nx]) * .5 * dm; k = nx; }
    var src = c.createBufferSource(), g = c.createGain(); src.buffer = b; g.gain.value = vol || .25; src.connect(g); g.connect(c.destination); src.start(t0 || c.currentTime);
  }
  function voice(type, f, dur, vol, opts) {             // a held note with vibrato: fiddle, flute, horn, the saw
    var c = ctx(); if (!c) return; opts = opts || {}; var t0 = c.currentTime;
    var o = c.createOscillator(), g = c.createGain(), lp = c.createBiquadFilter(), lfo = c.createOscillator(), lg = c.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t0); if (opts.glide) o.frequency.exponentialRampToValueAtTime(opts.glide, t0 + dur);
    lfo.frequency.value = opts.vib || 5.5; lg.gain.value = f * (opts.depth || .008); lfo.connect(lg); lg.connect(o.frequency);
    lp.type = 'lowpass'; lp.frequency.value = opts.lp || 2400;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + (opts.att || .12)); g.gain.setValueAtTime(vol, t0 + dur - .2); g.gain.linearRampToValueAtTime(0, t0 + dur);
    o.connect(lp); lp.connect(g); g.connect(c.destination); o.start(t0); lfo.start(t0); o.stop(t0 + dur + .05); lfo.stop(t0 + dur + .05);
    if (opts.breath) noise(dur * .6, 1800, .02);
  }
  function phrase(notes, step, fn) { notes.forEach(function (m, i) { if (m) setTimeout(function () { fn(mtof(m)); }, i * step); }); }
  // the piano rolls: [midi or 0 for a rest, length in beats]; all long out of copyright
  var ROLLS = [
    ['Für Elise', 'Beethoven, 1810', 150, [[76,1],[75,1],[76,1],[75,1],[76,1],[71,1],[74,1],[72,1],[69,3],[48,1],[52,1],[57,1],[71,3],[52,1],[56,1],[71,1],[72,3],[52,1],[76,1],[75,1],[76,1],[75,1],[76,1],[71,1],[74,1],[72,1],[69,3],[48,1],[52,1],[57,1],[71,3],[52,1],[72,1],[71,1],[69,4]]],
    ['Toccata in D minor', 'J. S. Bach, about 1704', 150, [[81,1],[79,1],[81,6],[79,1],[77,1],[76,1],[74,1],[73,3],[74,6],[0,2],[69,1],[67,1],[69,6],[64,2],[65,2],[61,2],[62,6]]],
    ['Funeral March', 'Chopin, 1837', 430, [[58,1.5],[58,1],[58,.5],[58,2],[61,1.5],[60,.5],[60,1],[58,.5],[58,1],[57,.5],[58,2]]],
    ['Dies Irae', 'plainchant, 13th century', 420, [[65,1],[64,1],[65,1],[62,1],[64,1],[60,1],[62,1],[62,2],[65,1],[65,1],[67,1],[65,1],[64,1],[62,1],[60,1],[64,1],[62,2]]],
    ['Silent Night', 'Gruber, 1818', 300, [[67,1.5],[69,.5],[67,1],[64,3],[67,1.5],[69,.5],[67,1],[64,3],[74,2],[74,1],[71,3],[72,2],[72,1],[67,3]]],
    ['Tango of the Lodgers', 'an unsigned roll, Buenos Aires, 1913', 210, [[62,1.5],[62,.5],[65,1],[69,1],[70,2],[69,1],[67,1],[69,1.5],[67,.5],[65,1],[64,1],[62,2],[0,1],[57,1],[62,1.5],[61,.5],[62,1],[64,1],[65,2],[67,1],[69,1],[74,1.5],[73,.5],[70,1],[69,1],[67,1],[65,1],[64,1],[61,1],[62,3]]],
    ['Greensleeves', 'English ballad, 1580s', 260, [[69,1],[72,2],[74,1],[76,1.5],[77,.5],[76,1],[74,2],[71,1],[67,1.5],[69,.5],[71,1],[72,2],[69,1],[69,1.5],[68,.5],[69,1],[71,2],[68,1],[64,2]]]
  ];
  var rollT = [], on = null;
  function stopRoll() { rollT.forEach(clearTimeout); rollT = []; if (on) on(false); }
  function playRoll(r) {
    stopRoll(); var c = ctx(); if (!c) return; var t = 0, beat = r[2] / 1000;
    r[3].forEach(function (n) {
      var at = t; if (n[0]) rollT.push(setTimeout(function () { var cc = ctx(); if (!cc) return; var now = cc.currentTime;
        pianoNote(mtof(n[0]), now, n[1] * beat, .09); if (n[1] >= 2) pianoNote(mtof(n[0] - 24), now, n[1] * beat, .045); }, at * 1000));
      t += n[1] * beat;
    });
    if (on) on(true);
    rollT.push(setTimeout(stopRoll, (t + 1.2) * 1000));
  }

  window.PeculiariumMusic = { noise: noise, pluck: pluck, voice: voice, phrase: phrase, mtof: mtof, now: function () { var c = ctx(); return c ? c.currentTime : 0; }, rolls: ROLLS, play: playRoll, stop: stopRoll, onRoll: function (f) { on = f; } };
})();

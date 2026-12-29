/* A count of what people do in the night shift (Marie, 24 Dec 2026: "I'm fascinated to see how people interact with you of those I invite").
   It goes to the house's own visitor log (worker: POST /visit; read backstage, "The house ledger"), and every entry starts "night shift:".
   No names, except for Marie's Society testers: their card goes along, as it does on the home page, and the worker puts the name on only if she's
   marked them as a tester. Everybody else is a random id, and not the home page's one, so the two can't be matched up. Not sent from Marie's own devices, or when the browser asks not to be tracked. The page says so.
   Only the place as it is now is counted, not the kept versions. One small summary goes when the page is put away. */
(function () {
  if (document.querySelector('meta[name=kept]')) return;
  var note = 'Taps are counted here. No names, except testers’.', cr = document.querySelector('.cr'), p = document.createElement('div'); p.textContent = note;
  if (cr) cr.appendChild(p); else { p.style.cssText = 'position:fixed;z-index:3;right:max(1rem,env(safe-area-inset-right));top:calc(max(.6rem,env(safe-area-inset-top)) + 3.6rem);max-width:8.5rem;text-align:right;font:.75rem/1.35 Georgia,serif;color:#cfc6b4;text-shadow:0 1px 3px #000;pointer-events:none'; document.body.appendChild(p); }

  var mine = false, vid = ''; try { mine = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
  if (mine || navigator.globalPrivacyControl === true || navigator.doNotTrack === '1' || window.doNotTrack === '1') return;
  var fresh = function () { return (Math.random().toString(36).slice(2) + Date.now().toString(36)).slice(0, 16); };
  try { vid = localStorage.getItem('pec-nightshift-vid') || ''; if (!/^[a-z0-9]{8,24}$/.test(vid)) { vid = fresh(); localStorage.setItem('pec-nightshift-vid', vid); } } catch (e) { vid = fresh(); }
  var api = ''; fetch('data/notes.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (c) { api = String(c.api_url || '').replace(/\/$/, ''); }).catch(function () {});

  var taps = {}, last = '', seconds = 0, page = location.pathname, $ = function (id) { return document.getElementById(id); };
  function bump(k) { k = ('night shift: ' + k).toLowerCase().slice(0, 44); taps[k] = (taps[k] || 0) + 1; last = k; }
  function watch(el, fn) { if (el) new MutationObserver(fn).observe(el, { childList: true, characterData: true, subtree: true }); }
  bump(/bells/.test(page) ? 'in with the bells' : /roof/.test(page) ? 'up on the roof' : /dark/.test(page) ? (/lantern/.test(location.search) ? 'in the dark, lantern' : 'in the dark, no lantern') : 'the break room');

  // buttons
  var B = { 'ns-table': 'ran the marble', 'ns-read': 'read the board', 'ns-dark': 'turned to the dark door', 'rf-run': 'let the night run', 'rf-new': 'newer light', 'rf-old': 'older light', 'ns-bells': 'went to the bells', 'ns-snail': 'went to see the snail', 'bl-next': 'followed the next bell', 'bl-day': 'opened another day', 'bl-what': 'read about the bells', 'dk-lantern': 'lantern lit or put out', 'dk-back': 'turned round in the dark' };
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('button, a'); if (!b) return;
    if (B[b.id]) bump(B[b.id]); else if (b.id === 'rf-sun') setTimeout(function () { bump(/^Light/.test(b.textContent) ? 'put the sun out' : 'lit the sun'); }, 0); else if (b.closest('.tl')) bump(b.tagName === 'A' ? 'went back a version' : 'opened the record'); });
  // things touched in the break room, by what they say when you touch them
  var S = [[/^(Hot|Still warm|Stone cold)/, 'kettle'], [/^One mug/, 'mug'], [/^Boston time/, 'clock'], [/raincoat/, 'raincoat'], [/^A row for every day/, 'scarf'], [/^Sorry\. It’ll come out/, 'poked the snail'], [/^A lettuce/, 'lettuce'], [/^You’ve got the lantern/, 'took the lantern'], [/^Back on its nail/, 'hung the lantern up'], [/^A free hook/, 'free hook'], [/kept empty/, 'empty hook'], [/^Mittens on a string/, 'mittens'], [/^An amaryllis/, 'the amaryllis'], [/^A strip of smoked paper/, 'smoked paper strip']];
  watch($('r3-say'), function () { var t = $('r3-say').textContent; for (var i = 0; i < S.length; i++) if (S[i][0].test(t)) { bump(S[i][1]); return; } });
  // what they looked at in the sky
  var seen = ''; watch($('rf-card'), function () { var b = $('rf-card').querySelector('b'), n = b && b.textContent ? b.textContent.replace(/^No name.*/, 'a star with no name').split(',')[0] : ''; if (n && n !== seen) { seen = n; bump('saw ' + n.replace(/^The /, 'the ')); } });
  // the bells: which rope they touched
  watch($('bl-card'), function () { var b = $('bl-card').querySelector('b'); if (b && b.textContent) bump('bell, ' + b.textContent); });
  // how far they walked in the dark
  var far = 0; if (/dark/.test(page)) setInterval(function () { try { var d = window.DK, q = d && d.ready ? d.cam.position.x / d.info().END : 0; [[.25, 'walked a quarter of the dark'], [.5, 'walked half of the dark'], [.97, 'got to the end of the dark']].forEach(function (s, i) { if (q >= s[0] && far <= i) { far = i + 1; bump(s[1]); } }); } catch (e) {} }, 1000);
  setInterval(function () { if (!document.hidden) seconds++; }, 1000);

  function send() { if (!api || (seconds < 3 && Object.keys(taps).length < 2)) return;
    var m = ''; try { m = localStorage.getItem('pec-member') || ''; } catch (e) {}
    var body = JSON.stringify({ vid: vid, m: m, page: page, seconds: seconds, entered: false, walls: {}, taps: taps, finds: {}, last: last, device: window.matchMedia && matchMedia('(pointer: coarse)').matches ? 'phone' : 'desktop' });
    try { navigator.sendBeacon(api + '/visit', new Blob([body], { type: 'text/plain' })); } catch (e) {} taps = {}; seconds = 0; }
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') send(); }); addEventListener('pagehide', send);
})();

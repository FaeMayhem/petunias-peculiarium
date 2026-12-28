/* Backstage: "The house ledger". Reads the visitor log and the letters posted through the study door's letter slot.
   Needs the curator key saved on this device (same key as the notice board). Worker: POST {api_url}/tidy action "ledger". */
(function () {
  var box = document.getElementById('house-ledger'), btn = document.getElementById('house-ledger-open');
  if (!box || !btn) return;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var key = ''; try { key = localStorage.getItem('pec-curator-key') || ''; } catch (e) {}
  var api = '';
  function post(body) {
    body.key = key;
    try { body.member = localStorage.getItem('pec-member') || ''; } catch (e) {}
    return fetch(api + '/tidy', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(function (r) { return r.json(); });
  }
  function when(t) { var d = new Date(String(t).replace(' ', 'T') + 'Z'); return d.toLocaleString('en-US', { timeZone: 'America/New_York', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }); }
  function mins(s) { s = +s || 0; return s < 60 ? s + ' s' : Math.round(s / 60) + ' min'; }
  function top(o, n) { return Object.keys(o || {}).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, n); }
  function list(pairs, unit) { return pairs.length ? '<ol class="small">' + pairs.map(function (p) { return '<li>' + esc(p[0]) + ' <b>' + p[1] + '</b>' + (unit || '') + '</li>'; }).join('') + '</ol>' : '<p class="small">Nothing yet.</p>'; }
  function letterHtml(l) {
    var trail = top(JSON.parse(l.trail || '{}'), 8).map(function (p) { return esc(p[0]) + ' ×' + p[1]; }).join(', ');
    return '<div class="ledger-letter' + (l.status === 'new' ? ' is-new' : '') + '" data-id="' + l.id + '">' +
      '<p class="small">' + esc(when(l.created_at)) + (l.status === 'held' ? ' · <b>held by the spam filter</b>' : l.status === 'new' ? ' · <b>new</b>' : '') + '</p>' +
      '<p>' + esc(l.message) + '</p><p class="small">— ' + esc(l.name || 'unsigned') + (trail ? '<br>Before writing they tapped: ' + trail : '') + '</p>' +
      '<p><button type="button" data-mark="read">Mark read</button> <button type="button" data-mark="binned">Bin</button></p></div>';
  }
  function paint(j) {
    var d = j.days || [], tot = d.reduce(function (a, x) { a.v += x.visits; a.e += x.entered || 0; return a; }, { v: 0, e: 0 });
    // rooms are sent among the taps, as "room: the kitchen": pulled out here, so where people went comes before what they tapped
    var rooms = {}, things = {}; Object.keys(j.taps || {}).forEach(function (k) { if (k.indexOf('room: ') === 0) rooms[k.slice(6)] = j.taps[k]; else things[k] = j.taps[k]; });
    var stops = {}; Object.keys(j.lastTaps || {}).forEach(function (k) { stops[k.replace(/^room: /, '')] = j.lastTaps[k]; });
    var html = '<h3>The last 30 days</h3><p class="ledger-total"><b>' + tot.v + '</b> visits. <b>' + tot.e + '</b> of them stepped into the house.</p>';
    html += '<h3>Rooms people went into</h3>' + (Object.keys(rooms).length ? list(top(rooms, 40), '') : '<p class="small">Nothing yet. Rooms have only been counted since 28 December.</p>');
    html += '<h3>Who has been, newest first</h3><p class="small">Only your testers have names here. Everyone else is anonymous.</p>' + ((j.recent || []).length ? '<ul class="small ledger-who">' + j.recent.slice(0, 40).map(function (r) {
      var all = top(JSON.parse(r.taps || '{}'), 60), where = all.filter(function (p) { return p[0].indexOf('room: ') === 0; }).map(function (p) { return p[0].slice(6); }), t = all.filter(function (p) { return p[0].indexOf('room: ') !== 0; }).slice(0, 6).map(function (p) { return p[0] + (p[1] > 1 ? ' ×' + p[1] : ''); }).join(', ');
      return '<li>' + esc(when(r.created_at)) + ' · <b>' + esc(r.who || 'a visitor') + '</b> · ' + esc(r.device) + ' · ' + mins(r.seconds) + (r.entered ? ' · stepped in' : ' · front page only') + (where.length ? '<br>Went to: ' + esc(where.join(', ')) : '') + (t ? '<br>Tapped: ' + esc(t) : '') + '</li>';
    }).join('') + '</ul>' : '<p class="small">Nobody yet.</p>');
    html += '<h3>Day by day</h3>' + (d.length ? '<table class="small ledger-days"><tr><th>Day</th><th>Visits</th><th>People</th><th>Stepped in</th><th>Avg stay</th></tr>' +
      d.map(function (x) { return '<tr><td>' + esc(x.day) + '</td><td>' + x.visits + '</td><td>' + x.people + '</td><td>' + (x.entered || 0) + '</td><td>' + mins(x.avg_seconds) + '</td></tr>'; }).join('') + '</table>' : '');
    html += '<h3>Most tapped</h3>' + list(top(things, 25));
    html += '<h3>Walls people turned to</h3>' + list(top(j.walls, 4), ' visits');
    html += '<h3>The last thing tapped before leaving</h3><p class="small">Where people stop. A thing near the top here may be a dead end, or just the best ending.</p>' + list(top(stops, 10));
    html += '<h3>Letters through the slot</h3>' + ((j.letters || []).length ? j.letters.map(letterHtml).join('') : '<p class="small">No letters yet.</p>');
    html += '<p class="small">Counted from the last ' + (j.sample || 0) + ' visits. Your own devices aren’t counted once you’ve marked them "mine".</p>';
    box.innerHTML = html;
  }
  box.addEventListener('click', function (e) {
    var b = e.target.closest('[data-mark]'); if (!b) return;
    var card = b.closest('[data-id]');
    post({ action: 'letter_mark', id: +card.getAttribute('data-id'), status: b.getAttribute('data-mark') }).then(function () {
      if (b.getAttribute('data-mark') === 'binned') card.remove(); else card.classList.remove('is-new');
    }).catch(function () {});
  });
  if (location.hash === '#visitor-count') setTimeout(function () { btn.click(); }, 0);   // the link at the top of the page opens it too
  window.addEventListener('hashchange', function () { if (location.hash === '#visitor-count') btn.click(); });
  btn.addEventListener('click', function () {
    try { key = localStorage.getItem('pec-curator-key') || ''; } catch (e) {}
    var mem = ''; try { mem = localStorage.getItem('pec-member') || ''; } catch (e) {}
    if (!key && !mem) { box.innerHTML = '<p class="small">Save your curator key on this device first (in the Curator’s drawer above).</p>'; return; }
    box.innerHTML = '<p class="small">Opening the ledger…</p>';
    fetch('data/notes.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (c) {
      api = String(c.api_url || '').replace(/\/$/, ''); return post({ action: 'ledger' });
    }).then(function (j) {
      if (!j.ok) { box.innerHTML = '<p class="small">The ledger wouldn’t open: ' + esc(j.error || 'no reply') + '. (Has the new board helper code been pasted into Cloudflare?)</p>'; return; }
      paint(j);
    }).catch(function () { box.innerHTML = '<p class="small">Couldn’t reach the board helper.</p>'; });
  });
})();

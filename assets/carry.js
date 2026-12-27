// The ledger's "Bring your collection" slip (Marie, 10 Dec): give your three-word calling card on any
// phone or computer and your cup, your room and the jars saved with them come here. Same worker route
// as the brass token in the study's desk drawer (/society/restore). Finds are only ever added, never removed.
(function () {
  var box = document.getElementById('carry');
  if (!box) return;
  var C = window.PeculiariumCurios;
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  // The one rank (games plan, 16 Dec): worked out by the shared keep from every game you play, and shown here and nowhere else.
  // One line for each game. A game you haven't joined isn't mentioned.
  function rankBadge() {
    var rb = document.getElementById('rank-badge'), K = window.PeculiariumKeep; if (!rb) return;
    var r = K.rank(), top = !r.next, by = {}, lines = [];
    r.games.forEach(function (g) { by[g.id] = g; });
    function n(x, one, many) { return x + ' ' + (x === 1 ? one : many); }
    rb.className = 'rank-badge r' + (r.level === 0 ? 0 : top ? 3 : 1);
    rb.innerHTML = '<span class="rb-medal" aria-hidden="true"><b>' + ['·', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII'][r.level] + '</b></span>' +
      '<span class="rb-text"><span class="rb-kick">You are</span><strong>' + (top ? '' : 'A ') + r.name + '</strong>' +
      '<span class="rb-next">' + (top ? n(r.marks, 'mark', 'marks') : r.more ? n(r.more, 'mark', 'marks') + ' to ' + r.next : r.next + ' comes with the finale, April 11') + '</span></span>';
    var c = K.collector(), seen = K.finds.count('visitors');
    lines.push(['The Jar Hunt', c.n + ' of ' + c.total + ' specimens' + (seen ? ', and ' + n(seen, 'visiting specimen', 'visiting specimens') : '')]);
    lines.push(['From the episodes', n(by.episodes.found, 'find', 'finds')]);
    if (K.settings.get('works')) lines.push(['The Works', (c.n + by.works.found) + ' of 23 pieces']);
    if (K.settings.get('house')) lines.push(['Keeping House', 'the neighbours haven’t moved in yet']);
    var box = document.getElementById('rank-games'); if (!box) return;
    box.innerHTML = '<ul>' + lines.map(function (l) { return '<li><b>' + l[0] + '</b> ' + l[1] + '</li>'; }).join('') + '</ul>' +
      (r.waiting ? '<p class="small rb-wait">' + n(r.waiting, 'more find is', 'more finds are') + ' waiting to be written in. The ledger takes a few from each game every week, and does it by itself.</p>' : '') +
      (r.proposed && get('pec-curator') === '1' ? '<details class="small rb-mine"><summary>Only you see this: the ladder, for you to confirm</summary><ol>' +
        K.ladder().map(function (x) { return '<li>' + x.name + ': ' + (x.marks ? n(x.marks, 'mark', 'marks') : 'from the start') + (x.from ? ', and not before April 11' : '') + '</li>'; }).join('') + '</ol></details>' : '');
    var cm = document.getElementById('collector-mark');
    if (cm) cm.textContent = 'Notes you pin on the board carry a collector’s mark, for the ten specimens alone: Apprentice at three, Anatomist at six, and Curator with the whole collection and its wax seal.' + (c.level ? ' Yours is ' + c.name + '.' : '');
  }
  rankBadge(); window.PeculiariumKeep.on(rankBadge); document.addEventListener('pec-games', rankBadge);
  function set(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }
  var info = null; try { info = JSON.parse(get('pec-member-info') || 'null'); } catch (e) {}
  var status = box.querySelector('.carry-status');
  if (get('pec-member') && info) status.textContent = 'This device already holds your cup' + (info.name ? ', ' + info.name : '') + '. Giving the card again just tops up your jars.';
  var api = fetch('data/notes.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (c) { return String(c.api_url || '').replace(/\/$/, ''); });
  var f = box.querySelector('form'), inp = f.querySelector('input'), err = box.querySelector('.carry-err'), btn = f.querySelector('button');
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var w = inp.value.toLowerCase().replace(/[^a-z]+/g, ' ').trim();
    err.textContent = '';
    if (w.split(' ').length !== 3) { err.textContent = 'A calling card is three words.'; return; }
    btn.disabled = true;
    api.then(function (u) {
      if (!u) throw new Error('no api');
      return fetch(u + '/society/restore', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ card: w }) });
    }).then(function (r) { return r.json(); }).then(function (j) {
      btn.disabled = false;
      if (!j.ok) { err.textContent = j.error || 'No cup in this house answers to that card.'; return; }
      set('pec-member', j.token); set('pec-member-info', JSON.stringify(j.member)); set('pec-member-backstage', j.member.backstage ? '1' : null);
      var ck = get('pec-curator-key') || '';
      if (j.member.curator) { if (!ck || ck.indexOf('member:') === 0) set('pec-curator-key', 'member:' + j.token); set('pec-curator', '1'); }
      else if (ck.indexOf('member:') === 0) { set('pec-curator-key', null); set('pec-curator', null); }
      var added = window.PeculiariumKeep.finds.fromCard(j.member.jars).length;
      status.textContent = 'Welcome back' + (j.member.name ? ', ' + j.member.name : '') + '. Your cup is on this device now' + (added ? ', and ' + added + (added === 1 ? ' jar' : ' jars') + ' came with it.' : '. No new jars came with it: this device already had them all.');
      inp.value = '';
      if (added) setTimeout(function () { location.reload(); }, 1600);
    }).catch(function () { btn.disabled = false; err.textContent = 'Nothing answers. Try again in a moment.'; });
  });
})();

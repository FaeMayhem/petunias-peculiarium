// The ledger's "Bring your collection" slip (Marie, 10 Dec): give your three-word calling card on any
// phone or computer and your cup, your room and the jars saved with them come here. Same worker route
// as the brass token in the study's desk drawer (/society/restore). Finds are only ever added, never removed.
(function () {
  var box = document.getElementById('carry');
  if (!box) return;
  var C = window.PeculiariumCurios;
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  // Your rank, shown plainly (Marie, 10 Dec): Apprentice at 3, Anatomist at 6, Curator at all ten.
  (function rankBadge() {
    var rb = document.getElementById('rank-badge'); if (!rb) return;
    var f = {}; try { f = JSON.parse(get('pec-specimens') || '{}') || {}; } catch (e) {}
    var total = C ? C.specimens.length : 10;
    var n = C ? C.specimens.filter(function (s) { return f[s.id]; }).length : Object.keys(f).length;
    var R = [[0, 'Visitor', 'Not yet ranked'], [3, 'Apprentice', 'Apprentice'], [6, 'Anatomist', 'Anatomist'], [total, 'Curator', 'Curator']];
    var cur = R[0], next = null;
    R.forEach(function (r, i) { if (n >= r[0]) { cur = r; next = R[i + 1] || null; } });
    var lvl = R.indexOf(cur);
    rb.className = 'rank-badge r' + lvl;
    rb.innerHTML = '<span class="rb-medal" aria-hidden="true"><b>' + (lvl ? ['', 'I', 'II', 'III'][lvl] : '·') + '</b></span>' +
      '<span class="rb-text"><span class="rb-kick">You are</span><strong>' + (lvl === 3 ? 'Curator' : lvl ? 'An ' + cur[1] : 'A visitor') + '</strong>' +
      '<span class="rb-next">' + n + ' of ' + total + ' specimens' + (next ? ' · ' + (next[0] - n) + ' more to ' + next[1] : ' · the whole collection') + '</span></span>';
  })();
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
      var found = {}; try { found = JSON.parse(get('pec-specimens') || '{}') || {}; } catch (er) {}
      var before = Object.keys(found).length, mj = j.member.jars || {};
      Object.keys(mj).forEach(function (k) { if (mj[k] && !found[k] && (!C || C.specimens.some(function (s) { return s.id === k; }))) found[k] = Date.now(); });
      set('pec-specimens', JSON.stringify(found));
      if (C && C.specimens.every(function (s) { return found[s.id]; })) { set('pec-collector', '1'); set('pec-earned', '1'); }
      var added = Object.keys(found).length - before;
      status.textContent = 'Welcome back' + (j.member.name ? ', ' + j.member.name : '') + '. Your cup is on this device now' + (added ? ', and ' + added + (added === 1 ? ' jar' : ' jars') + ' came with it.' : '. No new jars came with it: this device already had them all.');
      inp.value = '';
      if (added) setTimeout(function () { location.reload(); }, 1600);
    }).catch(function () { btn.disabled = false; err.textContent = 'Nothing answers. Try again in a moment.'; });
  });
})();

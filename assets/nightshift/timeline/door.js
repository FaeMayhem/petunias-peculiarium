/* The way back through the night shift's versions (24 Dec 2026). Marie: "if they continue to go past whatever that experiment is, they'd
   be in the one before it, and then one before it, in a line."
   This file is shared by every version, the kept ones too, so that the oldest still knows about the newest. It draws a door back (and, in an
   older version, a door forward) if the page has a three.js place to stand in (window.NS.scene), and always a small strip in plain words,
   so the line holds however much the place itself changes. The versions are in timeline.json, written by tools/nightshift_keep.py. */
const meta = document.querySelector('meta[name=kept]'), here = meta && meta.content, page = (location.pathname.split('/').pop() || 'night-shift').replace(/\.html$/, '');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const when = t => new Date(t).toLocaleString('en-US', { timeZone: 'America/New_York', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
const list = (await (await fetch('assets/nightshift/timeline/timeline.json?v=' + Date.now())).json()).kept, i = here ? list.findIndex(e => e.id === here) : list.length - 1, me = list[i];
const url = k => { const e = list[k], p = e.pages.includes(page) ? page : 'night-shift'; return k === list.length - 1 ? 'lab/' + p + '.html' : 'assets/nightshift/kept/' + e.id + '/' + p + '.html'; };
const near = d => { for (let k = i + d; k >= 0 && k < list.length; k += d) if (list[k].pages.includes(page)) return k; return -1; }, back = near(-1), on = near(1);

const css = document.createElement('style'); css.textContent = `
.tl{position:fixed;z-index:6;top:calc(max(.6rem,env(safe-area-inset-top)) + 3.3rem);left:max(1rem,env(safe-area-inset-left));right:max(1rem,env(safe-area-inset-right));display:flex;gap:.4rem;justify-content:flex-start;pointer-events:none;font:.85rem Georgia,serif}
.tl a,.tl button{pointer-events:auto;box-sizing:border-box;min-height:40px;display:flex;align-items:center;padding:.4rem .7rem;font:inherit;color:#d8c8a8;background:rgba(12,9,7,.72);border:1px solid #5a4830;border-radius:4px;text-decoration:none;cursor:pointer}
.tl-rec{position:fixed;z-index:20;inset:0;margin:auto;width:min(34rem,94vw);height:min(44rem,88vh);overflow:auto;box-sizing:border-box;padding:0 1.2rem 1.4rem;background:#efe6cf;color:#241a12;border:1px solid #8a7a5a;border-radius:4px;box-shadow:0 10px 50px #000;font:1rem/1.5 Georgia,serif}
.tl-rec header{position:sticky;top:0;background:#efe6cf;display:flex;justify-content:space-between;align-items:center;padding:.8rem 0}.tl-rec h2{margin:0;font-size:1.3rem}.tl-rec ol{list-style:none;margin:0;padding:0}.tl-rec li{padding:.8rem 0;border-top:1px solid #c9bb98}.tl-rec small{display:block;color:#6a5a44}.tl-rec p{margin:.3rem 0 0}.tl-rec a{color:#6a2a10;font-weight:600}.tl-rec button{min-height:44px;padding:.4rem .9rem;font:inherit;background:#d9c79a;border:1px solid #8a7a5a;border-radius:4px;cursor:pointer}`; document.head.append(css);
const bar = document.createElement('nav'); bar.className = 'tl'; bar.setAttribute('aria-label', 'Earlier and later versions of this place');
bar.innerHTML = (back >= 0 ? `<a href="${url(back)}">← Before this</a>` : '') + `<button type="button">${here && i < list.length - 1 ? 'As it was, ' + esc(when(me.at)) : 'The record'}</button>` + (on >= 0 ? `<a href="${url(on)}">After this →</a>` : ''); document.body.append(bar);
const rec = document.createElement('div'); rec.className = 'tl-rec'; rec.hidden = true; rec.setAttribute('role', 'dialog'); rec.setAttribute('aria-label', 'The record'); document.body.append(rec);
rec.innerHTML = '<header><h2>The record</h2><button type="button">Close</button></header><ol>' + list.map((e, k) => `<li><small>${esc(when(e.at))} · ${esc(e.by)}${k === i ? ' · you’re here' : ''}</small><a href="${k === list.length - 1 ? 'lab/night-shift.html' : 'assets/nightshift/kept/' + e.id + '/night-shift.html'}">${esc(e.title)}</a>${e.why ? `<p>${esc(e.why)}</p>` : ''}</li>`).reverse().join('') + '</ol>';
const opener = bar.querySelector('button'), shut = () => { rec.hidden = true; opener.focus({ preventScroll: true }); }; opener.onclick = () => { rec.hidden = false; rec.querySelector('button').focus({ preventScroll: true }); }; rec.querySelector('button').onclick = shut; addEventListener('keydown', e => { if (e.key === 'Escape' && !rec.hidden) shut(); });

/* the doors themselves, for as long as the place is somewhere you can stand */
if (page === 'night-shift') { for (let n = 0; n < 240 && !(window.NS && window.NS.ready); n++) await new Promise(r => setTimeout(r, 250));
  try { if (window.NS && window.NS.scene) { const THREE = await import('../../vendor/three/three.module.min.js');
    const door = (k, x, ry, word) => { const e = list[k], g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0x6a3f24, roughness: .55 }), tr = new THREE.MeshStandardMaterial({ color: 0x3c5546, roughness: .45 });
      const b = (w, h, d, px, py, pz, mt) => { const q = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mt); q.position.set(px, py, pz); q.castShadow = q.receiveShadow = true; g.add(q); };
      b(.74, 2, .04, 0, 1, .045, m); for (const s of [-1, 1]) { b(.1, 2, .02, s * .32, 1, .07, m); b(.09, 2.1, .08, s * .415, 1.05, .035, tr); } for (const y of [.12, .98, 1.92]) b(.74, y < .5 ? .24 : .14, .02, 0, y, .07, m); b(.92, .1, .08, 0, 2.05, .035, tr);
      const kn = new THREE.Mesh(new THREE.SphereGeometry(.027, 20, 14), new THREE.MeshStandardMaterial({ color: 0xb8893a, metalness: 1, roughness: .3 })); kn.position.set(.3, .98, .11); g.add(kn);
      const c = document.createElement('canvas'); c.width = 640; c.height = 150; const q = c.getContext('2d'); q.fillStyle = '#e9dcb8'; q.fillRect(0, 0, 640, 150); q.fillStyle = '#2a1c12'; q.textAlign = 'center'; q.font = '600 52px Georgia, serif'; q.fillText(word, 320, 64); q.font = '40px Georgia, serif'; q.fillText(when(e.at), 320, 120);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const pl = new THREE.Mesh(new THREE.PlaneGeometry(.5, .117), new THREE.MeshStandardMaterial({ map: t, roughness: .8 })); pl.position.set(0, 1.5, .083); g.add(pl);
      g.position.set(x, 0, 1.28); g.rotation.y = ry; g.traverse(o => { o.userData.tap = () => { location.href = url(k); }; }); window.NS.scene.add(g); };
    if (back >= 0) door(back, -2, Math.PI / 2, 'Before this'); if (on >= 0) door(on, 2, -Math.PI / 2, 'After this'); } } catch (e) { console.warn('no doors here', e); }
  window.NS && (window.NS.doors = true); }

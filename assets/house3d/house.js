/* One house in real 3D (28 Dec 2026, segment 3 of the rebuild). Marie: "All of the rooms should be in uniform style and connected
   to each other." This is the parlor's page (assets/parlor-baked/room.js, 27 and 28 Dec) made into one page for the whole house:
   each room is a folder of baked files (room.glb, the colour and light maps, room.json), and `house.json` says which door leads
   where. Walking through a door fetches the next room and lets go of the last, so only one room is ever in memory (a phone ran out
   on 12 Dec with two). A room not rebuilt yet still goes to its picture page (index.html?room=...), so the house always works.
   Lamps: every baked source has its own switch; gas has a slide from off through low to full. Petunia's hours (assets/hours.js)
   say how she left the lamps; a visitor's own choice holds until she would next touch that room's lamps.
   Nothing runs when nobody is here: the page draws only when the view moves or the fire flickers, and after three minutes untouched
   the fire banks itself and the drawing stops.
   Who may come in (28 Dec, segment 4): a room marked `open` in house.json is open to everybody; the others are Marie's devices only, and a visitor's door
   to one leads to its picture room instead. A phone that can't do 3D, or loses it, gets pictures of the room with every line still there (`flatRoom`). */
import * as THREE from '../vendor/three/three.module.min.js';
import { GLTFLoader } from '../vendor/three/GLTFLoader.js';
import { Reflector } from '../vendor/three/Reflector.js';
import { MeshoptDecoder } from '../vendor/three/meshopt_decoder.module.js';

const $ = id => document.getElementById(id);
const HV = '?v=25', MAXL = 4;                                             // MAXL: baked lights a room may add up besides the sky (the shader's vec4); group lamps in the bake if a room has more
/* how solid a glass is, seen straight on and at its edge, where you look through more of it (tools/props_glass.py names them). A lamp's shine on it is always solid. */
const GLASS = { houseglass: [0.07, 0.3], clearglass: [0.07, 0.5], spiritglass: [0.16, 0.5], greenglass: [0.6, 0.97], brownglass: [0.62, 0.97], decanterglass: [0.12, 0.5], rubyglass: [0.42, 0.9], bottleglass: [0.12, 0.5], lanternglass: [0.1, 0.45] };
/* a clear drink (see drinkBody): how much the room seen through it is blurred, how strongly light gathers on its far side and how tightly, and a little glow of its own */
const DRINKQ = new URLSearchParams(location.search), DRINK = { blur: DRINKQ.get('dblur') === null ? 0.5 : +DRINKQ.get('dblur'), back: +DRINKQ.get('dback') || 1.5, gather: +DRINKQ.get('dgather') || 0.45, tight: +DRINKQ.get('dtight') || 40, body: DRINKQ.get('dbody') === null ? 0.3 : +DRINKQ.get('dbody'), rim: DRINKQ.get('drim') === null ? 0.5 : +DRINKQ.get('drim'), floor: DRINKQ.get('dfloor') === null ? 0.15 : +DRINKQ.get('dfloor'), day: DRINKQ.get('dday') === null ? 0.7 : +DRINKQ.get('dday') };
/* the colour 8 cm of a drink gives to what is seen through it, by its material's name. The parlor's sherry and the library's amontillado share `liq-sherry` (Marie, 29 Dec: "more orange gold or browner like pale tea"; pale gold read as juice, lighter amber as worse; then "Darker", which also took the inner glow down). A room can overrule one with `drink` in its room.json; a drink not listed takes its baked paint */
const DRINKS = { 'liq-sherry': (DRINKQ.get('dtint') || '0.27,0.12,0.013').split(',').map(Number) };
const glassOf = name => GLASS[name.replace(/[-.].*$/, '')] || (name.includes('glass') ? [0.35, 0.6] : null);
let curator = false; try { curator = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
const mine = curator || !!window.__pbOpen;
// a room's `open` in house.json: true = everyone with the house key; a word = only those let into the room of that name (HOUSEHOLD.may: the Society's members, a tester, a key's holder); nothing = Marie's devices
const houseName = id => id === 'parlor' ? 'frontparlor' : id === 'seance' ? 'parlor' : id;                    // the picture rooms, the keys and Keeping House call the séance parlor `parlor`
const letIn = id => { const o = (house.rooms[id] || {}).open; return mine || o === true || (typeof o === 'string' && HOUSEHOLD.may(o)); };
const keyed = () => { try { return localStorage.getItem('pec-housekey') === '1' || !!localStorage.getItem('pec-member'); } catch (e) { return false; } };
let house = null, flatNow = false;
fetch('assets/house3d/house.json' + HV).then(r => r.json()).then(j => {
  house = j; Object.values(house.rooms).forEach(r => Object.values(r.doors || {}).forEach(d => { if (d.else && !mine && !HOUSEHOLD.may(d.page)) { Object.assign(d, d.else); delete d.page; } }));   // `else`: where a door leads for someone who may not go on yet (Celandine's kitchen is open, the 1871 street isn't)
  const q = new URLSearchParams(location.search), ask = q.get('room'), id = ask && house.rooms[ask] ? ask : house.first;
  if (ask && !house.rooms[ask] && /^[a-z0-9]+$/.test(ask) && !window.__pbOpen) { location.replace('index.html?room=' + ask); return; }   // a room not rebuilt yet: its picture room, never the wrong room
  // the house key (or a Society room) opens the house, here as on the front page; the front parlor is for anyone who finds it
  if (!mine && id !== 'parlor' && !keyed()) { location.replace('index.html?room=' + (house.rooms[id].page || 'hall')); return; }
  if (!letIn(id)) { location.replace(typeof house.rooms[id].open === 'string' && letIn('hall') ? 'lab/house.html?room=hall' : 'index.html?room=' + (house.rooms[id].page || 'hall')); return; }      // (a room with a list goes to the hall: its picture room would only send them back)
  if (q.get('flat') || !canDo3D()) { flatRoom(id); return; }
  return main(id).catch(e => { console.warn('house3d:', e); flatRoom(id, 'The room wouldn’t open in 3D, so here it is in pictures.'); });
}).catch(e => { $('pb-wait').hidden = false; $('pb-wait').innerHTML = 'The house wouldn’t open just now.<br><a href="index.html?room=hall">Back to the hall</a>'; console.warn('house3d:', e); });
const script = src => document.querySelector('script[src="' + src + '"]') ? null : new Promise((ok, no) => { const e = document.createElement('script'); e.src = src; e.onload = ok; e.onerror = no; document.head.append(e); });   // what one room alone needs
function canDo3D() { try { const g = document.createElement('canvas').getContext('webgl2'); if (!g) return false; const x = g.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); return true; } catch (e) { return false; } }

async function main(firstRoom) {
  const q = new URLSearchParams(location.search), coarse = matchMedia('(pointer: coarse)').matches;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('calm'), still = q.get('still') === '1', IDLE_MS = +q.get('idle') || 180000;
  const stage = $('pb-stage');
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setClearColor(0x000000, 0);
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, coarse ? 1.75 : 2)); renderer.setSize(innerWidth, innerHeight);
  const CT = 'vec3 CustomToneMapping( vec3 color ) { return color; }';
  if (THREE.ShaderChunk.tonemapping_pars_fragment.includes(CT)) THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(CT,
    `vec3 CustomToneMapping( vec3 color ) {
      vec3 c = pow( clamp( AgXToneMapping( color ), 0.0, 1.0 ), vec3( 1.0 / 2.2 ) );
      vec3 lo = 0.5 * pow( c / 0.5, vec3( ${(+q.get('con') || 1.18).toFixed(3)} ) ), hi = 1.0 - 0.5 * pow( ( 1.0 - c ) / 0.5, vec3( ${(+q.get('con') || 1.18).toFixed(3)} ) );
      c = mix( lo, hi, step( 0.5, c ) );
      float l = dot( c, vec3( 0.3, 0.6, 0.1 ) ); c = clamp( mix( vec3( l ), c, ${(+q.get('sat') || 1.22).toFixed(3)} ), 0.0, 1.0 );
      return pow( c, vec3( 2.2 ) );
    }`);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.CustomToneMapping; const EXPO = renderer.toneMappingExposure = +q.get('expo') || 0.88;
  stage.appendChild(renderer.domElement);
  renderer.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); if (R) flatRoom(R.id, 'The 3D gave out on this device, so here is the room in pictures.'); });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(52, innerWidth / innerHeight, 0.05, 40);
  const Y = p => new THREE.Vector3(p[0], p[2], -p[1]);                       // Blender's axes to the page's
  const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;
  const C = THREE.ShaderChunk.lights_fragment_maps, A = 'vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );',
    B = 'iblIrradiance += getIBLIrradiance( geometryNormal );', R1 = 'radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );',
    R2 = 'clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );';
  [A, B, R1, R2].forEach(s => { if (!C.includes(s)) console.warn('house3d: three.js changed; missing', s); });
  const shineU = { value: q.get('shine') === null ? 1 : +q.get('shine') };

  /* ---------- the daylight: Boston's real sun and weather, as the rest of the house has them ---------- */
  let wxNow = null; const day = { level: 0, tint: [0.5, 0.6, 1], alt: -30, cloud: 0 };
  function daylight() {
    let alt = -30; try { alt = window.PecSky.sky().sun.alt; } catch (e) {}
    const cloud = wxNow && wxNow.cloud_cover != null ? wxNow.cloud_cover / 100 : 0.3, wet = wxNow && window.PecSky ? window.PecSky.kind(wxNow) : '';
    const up = sm(-7, 9, alt), high = sm(0, 38, alt);
    let lv = up * (0.5 + 0.5 * high) * (1 - 0.62 * cloud) * (wet ? 0.75 : 1);
    const blue = [0.42, 0.52, 1.0], north = [0.8, 0.89, 1.0], grey = [0.93, 0.95, 0.97], k = sm(-3, 14, alt);
    let t = blue.map((b, i) => b + (north[i] - b) * k).map((c, i) => c + (grey[i] - c) * cloud * 0.85);
    if (lv < 0.012) { lv = 0.012 * (1 - 0.5 * cloud); t = [0.5, 0.62, 1.0]; }
    { const u = up, mixc = [[9, 14, 38], [150, 188, 226], [168, 176, 186]]; $('pb-sky').style.background = `rgb(${[0, 1, 2].map(i => { const d = mixc[1][i] + (mixc[2][i] - mixc[1][i]) * cloud; return Math.round(mixc[0][i] + (d - mixc[0][i]) * u); })})`; }
    day.level = lv; day.tint = t; day.alt = alt; day.cloud = cloud;
  }
  const SKYGAIN = +q.get('skygain') || 2.4;

  /* ---------- the sun: a real patch of it through a window that faces it (29 Dec 2026; the library's south window is the first) ----------
     Nothing of the patch is baked. Once a minute, and only while the sun can reach the window, the room is drawn once from the sun's side
     into a small picture (r.sun.map): for every spot of the window's opening, how far into the room the first thing stands that the sun
     meets there. The picture is laid out on the window itself (sunlight is parallel, so one sheared drawing does it), which puts all its
     detail where the light comes in: about a tenth of an inch a dot. Every surface then asks of it: does a line from me toward the sun leave by
     the opening, and am I the first thing on it? The frame, the curtains, the furniture and the houses across the way all answer by being
     in the picture, so they shadow the patch, and the patch moves as the real sun does. The edge is soft by the sun's own width, wider
     the farther the light has come. What bounces off the patch into the room is one baked map (tools/room_sun.py), scaled by how much
     sun is really coming in. Cloud dims and softens it; rain, snow and fog put it out. For Marie's PowerVR chip: no list is looked up by
     a worked-out number, every division is guarded, and the depth is packed into four plain bytes (no float pictures). */
  const SUNEYE = q.get('suneye') === null ? 0.5 : +q.get('suneye'), SUNBOUNCE = +q.get('sunbounce') || 100, SUNGAIN = +q.get('sungain') || 8, SUNPX = coarse ? 512 : 768;
  const SUNF = `uniform sampler2D pbSunMap; uniform vec4 pbSunC; uniform vec3 pbSunL; uniform vec4 pbSunP; uniform vec2 pbSunT; varying vec3 vPbSun;
    float pbSunTap( vec2 uv, float z ) { return step( z, unpackRGBAToDepth( texture2D( pbSunMap, uv ) ) ); }
    float pbSunVis( float ndl ) {
      if ( pbSunC.a <= 0.0 || ndl <= 0.001 ) return 0.0;
      vec3 s = vPbSun;
      if ( s.x <= 0.0 || s.x >= 1.0 || s.y <= 0.0 || s.y >= 1.0 || s.z <= 0.0 || s.z >= 1.0 ) return 0.0;
      float z = s.z - pbSunP.z * ( 1.0 + 1.5 * min( sqrt( max( 1.0 - ndl * ndl, 0.0 ) ) / ndl, 10.0 ) );
      vec2 r = max( pbSunP.xy * s.z, pbSunT );
      float n = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) * 6.2831853, c = cos( n ), d = sin( n );
      vec2 a = vec2( c, d ) * r, b = vec2( -d, c ) * r;
      float v = pbSunTap( s.xy, z );
      v += pbSunTap( s.xy + a * 0.31 + b * 0.10, z ) + pbSunTap( s.xy - a * 0.18 + b * 0.36, z ) + pbSunTap( s.xy - a * 0.29 - b * 0.33, z ) + pbSunTap( s.xy + a * 0.22 - b * 0.47, z );
      v += pbSunTap( s.xy + a * 0.71 + b * 0.24, z ) + pbSunTap( s.xy + a * 0.26 + b * 0.75, z ) + pbSunTap( s.xy - a * 0.42 + b * 0.68, z ) + pbSunTap( s.xy - a * 0.80 + b * 0.12, z );
      v += pbSunTap( s.xy - a * 0.64 - b * 0.55, z ) + pbSunTap( s.xy - a * 0.05 - b * 0.88, z ) + pbSunTap( s.xy + a * 0.60 - b * 0.62, z ) + pbSunTap( s.xy + a * 0.96 - b * 0.16, z );
      return v / 13.0;
    }
    float pbSunLit( float ndl ) { float n = clamp( ndl, 0.0, 1.0 ); return pbSunVis( n ) * n; }`;
  const sunMaker = flat => new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { pbSunM: { value: new THREE.Matrix4() }, pbFlat: { value: flat } },
    vertexShader: 'uniform mat4 pbSunM; uniform float pbFlat; varying float vD; void main() { vec3 s = ( pbSunM * modelMatrix * vec4( position, 1.0 ) ).xyz; vD = pbFlat > 0.5 ? 0.0015 : s.z; gl_Position = vec4( s.xy * 2.0 - 1.0, vD * 2.0 - 1.0, 1.0 ); }',
    fragmentShader: '#include <packing>\nvarying float vD; void main() { gl_FragColor = packDepthToRGBA( clamp( vD, 0.0, 0.9999 ) ); }' }), sunMat = sunMaker(0), sunFlat = sunMaker(1);          // two made, not one copied (her chip's rule)
  const sunCam = new THREE.Camera(), sunRay = new THREE.Raycaster();
  function sunSet(r) {
    const S = r.sun; if (!S) return; const info = r.info, RAD = Math.PI / 180;
    let alt = -30, az = 0; try { const s = window.PecSky.sky().sun; alt = s.alt; az = s.az; } catch (e) {}
    if (q.get('sunat')) [alt, az] = q.get('sunat').split(',').map(Number);                       // ?sunat=alt,az tries any sun
    const SG = info.winwall === 'right' ? 1 : -1, off = (az - (info.heading || 0)) * RAD, a = alt * RAD;
    const L = new THREE.Vector3(SG * Math.cos(off) * Math.cos(a), Math.sin(a), SG * Math.sin(off) * Math.cos(a)), c = SG * L.x;   // L: the way to the sun; c: how squarely it faces the window
    const wet = wxNow && window.PecSky ? window.PecSky.kind(wxNow) : '', clear = wet ? 0 : Math.pow(1 - day.cloud, 1.5);
    const air = Math.pow(0.7, Math.pow(1 / Math.max(Math.sin(a), 0.03), 0.678)) / 0.7;        // the air's dimming toward the horizon (1 with the sun overhead)
    const k = sm(-0.4, 2.5, alt) * (r.spec.sun.all ? 1 : sm(0.04, 0.16, c)) * air * clear;
    S.k = k; S.alt = alt; S.c = c; S.bounce = 0; S.L.value.copy(L);
    const warm = [[1, 0.42, 0.16], [1, 0.74, 0.5], [1, 0.93, 0.82]], t1 = sm(0, 12, alt), t2 = sm(10, 42, alt), col = warm[0].map((v, i) => { const m = v + (warm[1][i] - v) * t1; return m + (warm[2][i] - m) * t2; });
    S.C.value.set(col[0] * k * SUNGAIN, col[1] * k * SUNGAIN, col[2] * k * SUNGAIN, k > 0.003 ? 1 : 0);
    if (k <= 0.003) return;
    // the window's opening with a little round it, on the outer face of the wall, in Blender's metres: along the wall, and up
    if (r.spec.sun.all) { sunAll(r, S, L, alt); S.bounce = k * SUNBOUNCE * (col[0] * 0.3 + col[1] * 0.6 + col[2] * 0.1) * sm(0, 30, alt) * S.open; return; }
    const [wt, ww, sill, wh] = info.win, out = r.spec.sun.out || 0.045, pv = 0.06 + out * L.y / c, ph = 0.06 + out * Math.abs(L.z) / c,       // out: how far the frame stands out past the wall's face; the margin grows as the sun slants, so no ray that clears the frame is lost
      y0 = wt - ww / 2 - ph, dy = ww + 2 * ph, z0 = sill - pv, dz = wh + 2 * pv, x0 = SG * (info.size[0] / 2 + out), SMAX = info.size[0] + 0.4, A = -SG, B = SG * x0;
    S.M.value.set(-L.z * A / (c * dy), 0, -1 / dy, (-L.z * B / c - y0) / dy,
                   L.y * A / (c * dz), 1 / dz, 0, (L.y * B / c - z0) / dz,
                   A / SMAX, 0, 0, B / SMAX,
                   0, 0, 0, 1);
    if (!S.rt) {
      const H = SUNPX * 2, W = Math.max(64, Math.round(H * (ww + 0.12) / (wh + 0.12))); S.rt = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true, generateMipmaps: false });
      S.map.value = S.rt.texture; S.scene = new THREE.Scene(); S.scene.matrixWorldAutoUpdate = false;
      const add = (o, m) => { const x = new THREE.Mesh(o.geometry, m); o.updateWorldMatrix(true, false); x.matrixAutoUpdate = false; x.matrixWorld.copy(o.matrixWorld); x.frustumCulled = false; S.scene.add(x); if (o.userData.slides) S.slid.push([x, o]); }; S.slid = [];
      r.painted.forEach(([o, name]) => { if (!glassOf(name)) add(o, sunMat); });                    // glass lets the sun by
      r.root.traverse(o => { if (o.isMesh && o.material.userData.frost) add(o, sunMat); });       // a frosted pane scatters it: no patch, but the pane itself glows
      r.outside.forEach(o => { if (o.geometry.type === 'BoxGeometry' && !o.userData.second) add(o, sunFlat); });          // the houses across the way stand in the sun's way when it is low
    }
    S.slid.forEach(([x, o]) => { o.updateWorldMatrix(true, false); x.matrixWorld.copy(o.matrixWorld); });                       // a raised sash: its bars stand where they now are in the sun's way too
    const soft = 1 + 3 * day.cloud, rad = 0.00465 * SMAX / c * soft;                              // the sun's half-width, as a blur on the window, per unit of depth
    S.P.value.set(rad / dy, rad / dz, 0.011 * c / SMAX, 0); S.T.value.set(0.9 / S.rt.width, 0.9 / S.rt.height);
    sunMat.uniforms.pbSunM.value.copy(S.M.value); sunFlat.uniforms.pbSunM.value.copy(S.M.value);
    const was = renderer.getRenderTarget(), ca = renderer.getClearAlpha(), cc = renderer.getClearColor(new THREE.Color());
    renderer.setRenderTarget(S.rt); renderer.setClearColor(0xffffff, 1); renderer.clear(); renderer.render(S.scene, sunCam); renderer.setRenderTarget(was); renderer.setClearColor(cc, ca);
    // how much of the window the houses opposite leave open to the sun: nine lines from the opening toward it
    let open = 0; const boxes = r.outside.filter(o => o.geometry.type === 'BoxGeometry' && !o.userData.second), p = new THREE.Vector3();
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { p.copy(Y([x0, wt + (i - 1) * ww * 0.35, sill + wh * (0.15 + j * 0.35)])); sunRay.set(p, L); sunRay.far = 80; if (!sunRay.intersectObjects(boxes, false).length) open++; }
    S.open = open / 9;
    const at = r.spec.sun.at || [40, 15], c0 = Math.cos(at[1] * RAD) * Math.cos(at[0] * RAD);
    S.bounce = k * SUNBOUNCE * (col[0] * 0.3 + col[1] * 0.6 + col[2] * 0.1) * c / c0 * S.open;   // far more than the patch on the screen would give: the eye has closed on the patch, and the true sun is that much stronger than a lamp
  }

  /* A room that is glass on more than one side (`all` in its `sun`: the glasshouse): the picture is of the whole room, taken square on from the sun, and the house's own walls
     (`blocks` in its `garden`) stand in it at their true places. The same shader reads it; only the edge's softness is one width everywhere. */
  function sunAll(r, S, L, alt) {
    const [W, D, H] = r.info.size, u = new THREE.Vector3(0, 1, 0).cross(L), v = new THREE.Vector3(), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], p = new THREE.Vector3(); if (u.length() < 1e-3) u.set(1, 0, 0); u.normalize(); v.crossVectors(L, u);
    for (let i = 0; i < 8; i++) { p.copy(Y([i & 1 ? W / 2 + 0.3 : -W / 2 - 0.15, i & 2 ? D / 2 + 0.15 : -D / 2 - 0.2, i & 4 ? H + 0.1 : -0.05])); [u, v, L].forEach((a, k) => { const d = a.dot(p); lo[k] = Math.min(lo[k], d); hi[k] = Math.max(hi[k], d); }); }
    const su = 1 / (hi[0] - lo[0]), sv = 1 / (hi[1] - lo[1]), near = hi[2] + 40, sz = 1 / (near - lo[2] + 0.5);
    S.M.value.set(u.x * su, u.y * su, u.z * su, -lo[0] * su, v.x * sv, v.y * sv, v.z * sv, -lo[1] * sv, -L.x * sz, -L.y * sz, -L.z * sz, near * sz, 0, 0, 0, 1);
    if (!S.rt) {
      const N = coarse ? 1024 : 1536; S.rt = new THREE.WebGLRenderTarget(N, N, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true, generateMipmaps: false });
      S.map.value = S.rt.texture; S.scene = new THREE.Scene(); S.scene.matrixWorldAutoUpdate = false;
      const add = o => { const x = new THREE.Mesh(o.geometry, sunMat); o.updateWorldMatrix(true, false); x.matrixAutoUpdate = false; x.matrixWorld.copy(o.matrixWorld); x.frustumCulled = false; S.scene.add(x); };
      r.painted.forEach(([o, name]) => { if (!glassOf(name) && !/glass/.test(name)) add(o); }); r.outside.forEach(o => { if (o.userData.block) add(o); });
    }
    const soft = (0.011 + 0.03 * day.cloud); S.P.value.set(0, 0, 0.012 * sz, 0); S.T.value.set(Math.max(soft * su, 0.7 / S.rt.width), Math.max(soft * sv, 0.7 / S.rt.height));
    sunMat.uniforms.pbSunM.value.copy(S.M.value);
    const was = renderer.getRenderTarget(), ca = renderer.getClearAlpha(), cc = renderer.getClearColor(new THREE.Color());
    renderer.setRenderTarget(S.rt); renderer.setClearColor(0xffffff, 1); renderer.clear(); renderer.render(S.scene, sunCam); renderer.setRenderTarget(was); renderer.setClearColor(cc, ca);
    let open = 0; const boxes = r.outside.filter(o => o.userData.block); boxes.forEach(b => { b.visible = true; b.updateWorldMatrix(true, false); });
    for (let i = 0; i < 9; i++) { p.copy(Y([(i % 3 - 1) * W * 0.36, (Math.floor(i / 3) - 1) * D * 0.36, 0.9])); sunRay.set(p, L); sunRay.far = 80; if (!sunRay.intersectObjects(boxes, false).length) open++; }
    boxes.forEach(b => { b.visible = false; }); S.open = open / 9;
  }

  /* ---------- the room that is loaded now: everything below belongs to it and is let go when you leave ---------- */
  let R = null;                                                           // the current room
  let dirty = true, raf = 0, frames = 0;
  const draw = () => { dirty = true; if (!raf) raf = requestAnimationFrame(frame); };
  function frame(now) {
    raf = 0; if (!dirty || !R) return; dirty = false; place(); if (R.skyPanels) R.skyPanels(); if (R.nearDue) nearShot(R); renderer.render(scene, camera); frames++;
    if (R.walk) stride(now); if (R && R.turn) turning(now); if (R && R.wind) R.wind.wake();
  }
  let pos = new THREE.Vector3(), yaw = 0, pitch = 0, zoom = 1, home = new THREE.Vector3(), yaw0 = 0, pitch0 = 0;
  function lens() {
    const a = innerWidth / innerHeight; camera.aspect = a;
    const base = a >= 1.2 ? (R ? R.fov : 52) : Math.min(70, 2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(30)) / a)));
    camera.fov = base / zoom; camera.updateProjectionMatrix();
  }
  function place() { camera.position.copy(pos); camera.rotation.set(pitch, yaw, 0, 'YXZ'); if (R) R.props.forEach(p => { if (p.turn) p.mesh.rotation.y = Math.atan2(pos.x - p.mesh.position.x, pos.z - p.mesh.position.z); if (p.look) p.look(); }); }
  function standAt(st) { home = Y(st.at); pos.copy(home); const l = Y(st.look).sub(home); yaw0 = yaw = Math.atan2(-l.x, -l.z); pitch0 = pitch = Math.atan2(l.y, Math.hypot(l.x, l.z)); zoom = 1; if (R) R.fov = st.fov || R.info.fov; lens(); }

  /* ---------- the lamps: each baked source has a level, 0 to 1; gas slides, the rest switch ---------- */
  const hoursNow = () => { try { return window.PecHours.at(new Date(q.get('hourt') ? q.get('hourt') + ':00-05:00' : Date.now())); } catch (e) { return null; } };
  function saved(room) { try { return JSON.parse(localStorage.getItem('pec-lights3-' + room) || 'null'); } catch (e) { return null; } }
  function keep(room, on) { try { const h = hoursNow(); localStorage.setItem('pec-lights3-' + room, JSON.stringify({ on, key: h ? h.key : '' })); } catch (e) {} }
  // the fire is lit all the time she is up, afternoons too; the lamps wait for the dusk
  function startLevels(room, SRC) {                                       // how Petunia left this room's lamps, unless the visitor's own choice still holds
    const h = hoursNow(), s = saved(room); if (s && h && s.key === h.key && s.on) return SRC.includes('geyser') ? { ...s.on, geyser: HOUSEHOLD.kept('pec-bath').gey ? 1 : 0 } : s.on;
    const lv = h ? (h.rooms[room] == null ? 0 : h.rooms[room]) : 1, on = {};
    const lit = house.rooms[room].lit || [];                              // lamps somebody always leaves on (the Society's candles, Penelope's desk lamp)
    SRC.forEach(src => { on[src] = lit.includes(src) ? 1 : src === 'geyser' ? (HOUSEHOLD.kept('pec-bath').gey ? 1 : 0) : src === 'below' ? (h ? Math.max(0.18, h.rooms.hall || 0) : 1) : src === 'fire' && h && h.phase === 'afternoon' ? 1 : src === 'fire' || src === 'lamp' || src === 'candle' ? (lv >= 0.5 ? 1 : 0) : src === 'stair' ? (h ? Math.max(0.3, h.rooms.land || 0) : 1) : lv; });
    return on;
  }

  /* a lamp's shade: its glow is even, but its own colour (what you see when it is out) is shaded by which way the glass faces, or it looks cut from paper */
  /* live coals seen close to (`coals` in house.json: Celandine's hearth): yellow-hot where they face you, going down to a dull red at the edges. Drawn past the film curve, as the flames are, because that
     turns a deep orange pink. The colour the page gives the material is only its strength */
  const hotCoal = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPbN; varying vec3 vPbV;').replace('#include <project_vertex>', '#include <project_vertex>\n  vPbN = mat3( modelMatrix ) * normal; vPbV = cameraPosition - ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPbN; varying vec3 vPbV;')
      .replace('vec3 outgoingLight = reflectedLight.indirectDiffuse;', `float pbK = clamp( dot( normalize( vPbN + vec3( 0.0, 1e-5, 0.0 ) ), normalize( vPbV + vec3( 0.0, 1e-5, 0.0 ) ) ), 0.0, 1.0 ), pbL = clamp( diffuseColor.r * 4.5, 0.0, 1.0 );
      vec3 outgoingLight = mix( vec3( 0.09, 0.008, 0.002 ), mix( vec3( 0.62, 0.07, 0.008 ), vec3( 1.0, 0.36, 0.045 ), pbK * pbK ), 0.25 + 0.75 * pbK ) * ( 0.12 + 0.88 * pbL );`);
  };
  const shadeOwn = (body, from) => sh => {
    sh.uniforms.pbBody = body; sh.uniforms.pbFrom = { value: from };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPbN; varying vec3 vPbV;').replace('#include <project_vertex>', '#include <project_vertex>\n  vPbN = mat3( modelMatrix ) * normal; vPbV = cameraPosition - ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 pbBody; uniform vec3 pbFrom; varying vec3 vPbN; varying vec3 vPbV;')
      .replace('vec3 outgoingLight = reflectedLight.indirectDiffuse;', `vec3 pbN = normalize( vPbN + vec3( 0.0, 1e-5, 0.0 ) ), pbV = normalize( vPbV + vec3( 0.0, 1e-5, 0.0 ) ); float pbF = 0.5 + 0.5 * dot( pbN, pbFrom ), pbH = clamp( dot( pbN, normalize( pbFrom + pbV + vec3( 0.0, 1e-4, 0.0 ) ) ), 0.0, 1.0 ); pbH *= pbH; pbH *= pbH; pbH *= pbH; pbH *= pbH; pbH *= pbH;
      vec3 outgoingLight = reflectedLight.indirectDiffuse + pbBody * ( 0.22 + 0.9 * pbF * pbF ) + vec3( 0.5 * pbH * dot( pbBody, vec3( 0.4 ) ) );`);
  };

  /* ---------- loading a room: its files, its materials, its lights, its taps, the floor you can walk on ---------- */
  async function loadRoom(id, arriveKey) {
    const spec = house.rooms[id]; if (!spec) throw new Error('no such room: ' + id);
    const D = spec.dir, V = spec.v || '', tex = (f, srgb) => new THREE.TextureLoader().loadAsync(D + f + V).then(t => {
      t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.channel = 0;
      if (srgb) t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; });
    await Promise.all((spec.scripts || []).map(script));
    const info = await fetch(D + 'room.json' + V).then(r => r.json());
    const SRC = info.sources.filter(s => s !== 'sky').slice(0, MAXL), GR = info.loose ? ['shell', 'things', 'loose'] : ['shell', 'things'], SKY = info.sources.includes('sky') ? ['sky'] : [];   // a room with no window has no sky maps
    const [gltf, ...maps] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(D + 'room.glb' + V),
      ...GR.flatMap(g => [tex('alb-' + g + '.webp', true), ...SRC.concat(SKY).map(s => tex('lm-' + g + '-' + s + '.webp', false))])]);
    const NS = SRC.length + 1 + SKY.length, T = {}; GR.forEach((g, i) => { const lm = maps.slice(i * NS + 1, i * NS + NS); T[g] = { alb: maps[i * NS], lm: lm.slice(0, SRC.length), sky: lm[SRC.length], w: { value: new THREE.Vector4() }, skyw: { value: new THREE.Vector3() } }; });
    const r = { id, spec, info, SRC, GR, T, on: startLevels(id, SRC), flick: 1, banked: false, glowMats: [], made: {}, plainMade: {}, painted: [], solids: [], outside: [], lits: [], flames: [], panels: [], boxes: [], props: [], disposables: [], fov: info.fov, way: 0, seen: [], flameSaw: [], drinks: [], loose: {}, nearU: { value: null }, nearC: { value: new THREE.Vector4() } };
    maps.forEach(t => r.disposables.push(t));
    // the real sun (a room with a window and `sun` in house.json): its patch is worked out live, see sunSet(); what bounces off the patch is one more baked map, in the next free place
    r.sun = spec.sun && info.win && !q.get('nosun') ? { M: { value: new THREE.Matrix4() }, map: { value: black }, C: { value: new THREE.Vector4() }, L: { value: new THREE.Vector3(0, 1, 0) }, P: { value: new THREE.Vector4() }, T: { value: new THREE.Vector2() }, k: 0, bounce: 0, at: -1, tops: null } : null;
    if (r.sun && spec.sun.tops && SRC.length < MAXL) { const sm_ = await Promise.all(GR.map(g => spec.sun.tops[g] ? tex('lm-' + g + '-sun.webp', false) : null)); GR.forEach((g, i) => { if (!sm_[i]) return; T[g].lm[SRC.length] = sm_[i]; r.disposables.push(sm_[i]); }); r.sun.at = SRC.length; r.sun.tops = spec.sun.tops; }
    const level = s => s === 'sky' ? 0 : (r.on[s] || 0) * (s === 'fire' ? (r.banked ? 0.2 : r.flick) : s === 'gas' && r.gasd != null ? r.gasd : s === 'house' ? 1 - 0.75 * Math.min(1, day.level * 1.6) : 1);      // house: what comes from the next rooms' windows, hardly seen by day
    r.level = level;
    function weights() {
      GR.forEach(g => { const w = [0, 0, 0, 0]; SRC.forEach((s, i) => { w[i] = level(s) * (info.tops[g][s] || 0); }); if (r.sun && r.sun.at >= 0) w[r.sun.at] = r.sun.bounce * (r.sun.tops[g] || 0); T[g].w.value.set(...w); T[g].skyw.value.set(...day.tint.map(c => c * day.level * SKYGAIN * (info.tops[g].sky || 0))); });
      r.outside.forEach(o => o.material.color.setRGB(...o.userData.col.map((c, i) => (o.userData.self && day.level >= 0.1 ? 0.05 : c) * (o.userData.self && day.level < 0.1 ? 1 : day.tint[i] * (day.level * o.userData.k + 0.004))))); if (r.garden) r.garden.weigh();
      r.glowMats.forEach(m => { const e = m.userData.emit, s = m.userData.glow, k = e[3] * (s === 'sky' ? Math.min(1, day.level * 1.6) * (m.userData.frost && r.sun ? 1 + 2.5 * r.sun.k * (r.sun.open || 0) : 1) : level(s)) * (s === 'fire' ? 0.14 : s === 'sky' ? 0.9 : 1.4), t = s === 'sky' ? day.tint : [1, 1, 1];
        if (m.userData.flame) { m.visible = k > 0; }
        const o = m.userData.own, b = o ? lightAt(r, m.userData.at, s).map((v, i) => 0.012 + o[i] * v) : [0.02, 0.02, 0.02];   // a shade that is out still has its own colour, by whatever else lights it: the day, the other lamps
        m.color.setRGB(e[0] * k * t[0] + (o ? 0 : b[0]), e[1] * k * t[1] + (o ? 0 : b[1]), e[2] * k * t[2] + (o ? 0 : b[2])); if (o) m.userData.body.value.set(...b); });
      r.props.forEach(p => { const l = lightAt(r, p.at, null, p.air), t = p.tint; if (p.lit) { p.lit(l); return; } p.mesh.material.color.setRGB(...(t ? l.map((v, i) => v * t[i]) : l)); });
    }
    r.weights = weights;
    // the lamps the shader works out a live highlight for: only sources with a place in SRC (the sky has none)
    const LN = Object.keys(info.lights).filter(n => !info.lights[n].quiet && SRC.includes(n.slice(2).replace(/\d+$/, ''))).sort(), NL = LN.length;
    const lampP = LN.map(n => { const l = info.lights[n], v = Y(l.at); return new THREE.Vector4(v.x, v.y, v.z, l.watts); });
    const lampC = LN.map(n => { const l = info.lights[n]; return new THREE.Vector4(l.col[0], l.col[1], l.col[2], SRC.indexOf(n.slice(2).replace(/\d+$/, ''))); });
    const lampR = LN.map(n => info.lights[n].r);
    const srcOf = n => 'xyzw'[SRC.indexOf(n.slice(2).replace(/\d+$/, ''))];
    const chunk = C.replace(A, `vec3 pbA = texture2D( lightMap, vLightMapUv ).rgb, pbB = texture2D( pbLmB, vLightMapUv ).rgb, pbC = texture2D( pbLmC, vLightMapUv ).rgb, pbE = texture2D( pbLmE, vLightMapUv ).rgb, pbD = texture2D( pbLmD, vLightMapUv ).rgb;
      pbA *= pbA * pbA * pbW.x; pbB *= pbB * pbB * pbW.y; pbC *= pbC * pbC * pbW.z; pbE *= pbE * pbE * pbW.w;
      vec3 pbIrr = ( pbA + pbB + pbC + pbE + pbD * pbD * pbD * pbSky ) * pbDim;
      ${r.sun ? `vec3 pbSl = normalize( ( viewMatrix * vec4( pbSunL, 0.0 ) ).xyz ); float pbSN = saturate( dot( geometryNormal, pbSl ) ), pbSV = pbSunVis( pbSN ) * pbSN;
      pbIrr += pbSunC.rgb * pbSV * pbDim;` : ''}
      float pbSO = clamp( dot( pbIrr, vec3( 0.3, 0.6, 0.1 ) ) / ${(+q.get('so') || 0.14).toFixed(3)}, 0.0, 1.0 );
      vec4 pbGot = vec4( dot( pbA, vec3( 0.3, 0.6, 0.1 ) ), dot( pbB, vec3( 0.3, 0.6, 0.1 ) ), dot( pbC, vec3( 0.3, 0.6, 0.1 ) ), dot( pbE, vec3( 0.3, 0.6, 0.1 ) ) ), pbDue = vec4( 1e-4 );
      vec3 pbTo; float pbD2; float pbEi;
      ${LN.map((n, i) => `pbTo = ( viewMatrix * vec4( pbLp[ ${i} ].xyz, 1.0 ) ).xyz - geometryPosition; pbD2 = max( dot( pbTo, pbTo ), 0.01 );
      pbDue.${srcOf(n)} += pbLp[ ${i} ].w / ( 4.0 * PI * PI * pbD2 ) * saturate( dot( geometryNormal, pbTo ) * inversesqrt( pbD2 ) ) * dot( pbLc[ ${i} ].rgb, vec3( 0.3, 0.6, 0.1 ) );`).join('\n      ')}
      vec4 pbVis = clamp( pbGot / pbDue, 0.0, 1.0 ); pbVis *= pbVis;
      float pbR0 = material.roughness; vec3 pbSp = vec3( 0.0 );
      #ifdef USE_CLEARCOAT
        vec3 pbCo = vec3( 0.0 );
      #endif
      ${LN.map((n, i) => `pbTo = ( viewMatrix * vec4( pbLp[ ${i} ].xyz, 1.0 ) ).xyz - geometryPosition; pbD2 = max( dot( pbTo, pbTo ), 0.01 ); pbTo *= inversesqrt( pbD2 );
      pbEi = pbLp[ ${i} ].w / ( 4.0 * PI * pbD2 ) * pbVis.${srcOf(n)} * pbShine; material.roughness = clamp( pbR0 + pbLr[ ${i} ] * 0.6 * inversesqrt( pbD2 ), 0.06, 1.0 );
      pbSp += pbLc[ ${i} ].rgb * pbEi * saturate( dot( geometryNormal, pbTo ) ) * BRDF_GGX( pbTo, geometryViewDir, geometryNormal, material );
      #ifdef USE_CLEARCOAT
        pbCo += pbLc[ ${i} ].rgb * pbEi * saturate( dot( geometryClearcoatNormal, pbTo ) ) * BRDF_GGX_Clearcoat( pbTo, geometryViewDir, geometryClearcoatNormal, material );
      #endif`).join('\n      ')}
      ${r.sun ? `material.roughness = clamp( pbR0, 0.12, 1.0 );
      pbSp += pbSunC.rgb * ( PI * pbSV * pbShine ) * BRDF_GGX( pbSl, geometryViewDir, geometryNormal, material );
      #ifdef USE_CLEARCOAT
        pbCo += pbSunC.rgb * ( PI * pbSV * pbShine ) * BRDF_GGX_Clearcoat( pbSl, geometryViewDir, geometryClearcoatNormal, material );
      #endif` : ''}
      material.roughness = pbR0;
      reflectedLight.directSpecular += pbReal( pbSp );
      #ifdef USE_CLEARCOAT
        clearcoatSpecularDirect += pbReal( pbCo );
      #endif
      #ifdef USE_SHEEN
        reflectedLight.indirectDiffuse += pbIrr / ( 1.0 + pbIrr * 2.5 ) * material.sheenColor * pow( 1.0 - saturate( dot( geometryNormal, geometryViewDir ) ), 2.5 ) * ${(+q.get('rim') || 0.4).toFixed(2)};
      #endif
      vec4 lightMapTexel = vec4( pbIrr * PI, 1.0 );`)
      .replace(B, '').replace(R1, 'radiance += pbReal( getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) ) * pbSO;').replace(R2, 'clearcoatRadiance += pbReal( getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness ) ) * pbSO;');
    const lmOr = (g, i) => T[g].lm[i] || black;
    /* A clear drink (29 Dec; Marie: "pale gold sherry you can see through, deeper in colour where it's thicker, with light catching in it"). The drink is not
       painted. Each point of it is worked out: the line of sight bends going in (water bends light by 1.33), crosses the drink, and bends again going out, and
       what shows is the room in that direction (the all-round picture the polish already uses, so nothing is drawn twice), coloured by how much drink it came
       through. `drink` in room.json is the colour 8 cm of it gives; without one, its baked paint is taken. Each lamp, and the window, gathers on the side away from
       it. For that the page needs each pool's middle, floor and width: found once here, and kept with its points (two numbers for the middle, the floor, the width). */
    function drinkBody(o) {
      const ge = o.geometry, P = ge.attributes.position, N = ge.attributes.normal, n = P.count, v = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(o.matrixWorld);
      const W = new Float32Array(n * 3), up = new Uint8Array(n), par = new Int32Array(n), at = new Map(), ix = ge.index, find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
      for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); W.set([v.x, v.y, v.z], i * 3); const k = Math.round(v.x * 5e3) + ',' + Math.round(v.y * 5e3) + ',' + Math.round(v.z * 5e3);
        par[i] = at.has(k) ? at.get(k) : (at.set(k, i), i); up[i] = N && v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize().y > 0.7 ? 1 : 0; }
      for (let i = 0, m = ix ? ix.count : n; i + 2 < m; i += 3) { const a = find(ix ? ix.getX(i) : i); par[find(ix ? ix.getX(i + 1) : i + 1)] = a; par[find(ix ? ix.getX(i + 2) : i + 2)] = a; }   // each pool is the points joined to one another
      const pools = {}, out = new Float32Array(n * 4);
      for (let i = 0; i < n; i++) { const b = pools[find(i)] || (pools[find(i)] = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9, 0]); for (let k = 0; k < 3; k++) { b[k * 2] = Math.min(b[k * 2], W[i * 3 + k]); b[k * 2 + 1] = Math.max(b[k * 2 + 1], W[i * 3 + k]); } }
      for (let i = 0; i < n; i++) { const b = pools[find(i)]; if (W[i * 3 + 1] > b[3] - 0.003) b[6] = Math.max(b[6], Math.hypot(W[i * 3] - (b[0] + b[1]) / 2, W[i * 3 + 2] - (b[4] + b[5]) / 2)); }   // how wide its top is
      for (let i = 0; i < n; i++) { const b = pools[find(i)], ax = (b[0] + b[1]) / 2, az = (b[4] + b[5]) / 2; out.set([ax, az, b[2], up[i] ? b[6] : Math.max(0.003, Math.hypot(W[i * 3] - ax, W[i * 3 + 2] - az))], i * 4); }
      ge.setAttribute('pbBody', new THREE.BufferAttribute(out, 4));
    }
    function material(name, g) {
      const key = g + '|' + name; if (r.made[key]) return r.made[key];
      const d = info.mats[name] || { rough: 0.6, metal: 0, coat: 0 }, coat = d.coat >= 0.4 && !q.get('nocoat'), nap = d.sheen >= 0.25 && !q.get('nonap');
      const m = new (coat || nap ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial)({ map: T[g].alb, lightMap: lmOr(g, 0), roughness: d.rough, metalness: d.metal });
      if (coat) { m.clearcoat = d.coat * 0.6; m.clearcoatRoughness = 0.16; }
      if (/^coat\d|^duck/.test(name)) m.side = THREE.DoubleSide;                                     // hung cloth: its inside shows where a fold or a sleeve opens
      if (nap) { m.sheen = d.sheen * (+q.get('nap') || 0.4); m.sheenRoughness = 0.5; m.sheenColor = new THREE.Color(1, 1, 1); }
      const glass = glassOf(name), drink = name.startsWith('liq');
      if (glass) { m.transparent = true; m.depthWrite = false; m.opacity = glass[0]; }
      m.onBeforeCompile = sh => {
        sh.uniforms.pbLmB = { value: lmOr(g, 1) }; sh.uniforms.pbLmC = { value: lmOr(g, 2) }; sh.uniforms.pbW = T[g].w; sh.uniforms.pbLmE = { value: lmOr(g, 3) }; sh.uniforms.pbLmD = { value: T[g].sky || black }; sh.uniforms.pbSky = T[g].skyw; sh.uniforms.pbDim = { value: d.dim || 1 };
        if (r.sun) { sh.uniforms.pbSunM = r.sun.M; sh.uniforms.pbSunMap = r.sun.map; sh.uniforms.pbSunC = r.sun.C; sh.uniforms.pbSunL = r.sun.L; sh.uniforms.pbSunP = r.sun.P; sh.uniforms.pbSunT = r.sun.T;
          sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 pbSunM; varying vec3 vPbSun;').replace('#include <project_vertex>', '#include <project_vertex>\n  vPbSun = ( pbSunM * modelMatrix * vec4( transformed, 1.0 ) ).xyz;'); }
        if (drink) { const sk = info.lights.L_sky, tp = info.tops[g]; sh.uniforms.pbSkyL = { value: sk && tp.sky ? new THREE.Vector4(...Y(sk.at).toArray(), sk.watts / tp.sky) : new THREE.Vector4() }; sh.uniforms.pbTopI = { value: new THREE.Vector4(...[0, 1, 2, 3].map(i => 1 / (tp[SRC[i]] || 1e9))) }; sh.uniforms.pbNear = r.nearU; sh.uniforms.pbNearC = r.nearC;
          sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 pbBody; varying vec4 vPbBody;').replace('#include <project_vertex>', '#include <project_vertex>\n  vPbBody = pbBody;'); }
        sh.uniforms.pbLp = { value: lampP }; sh.uniforms.pbLc = { value: lampC }; sh.uniforms.pbLr = { value: lampR }; sh.uniforms.pbShine = shineU;
        sh.fragmentShader = sh.fragmentShader.replace('#include <lightmap_pars_fragment>', `#include <lightmap_pars_fragment>\nuniform sampler2D pbLmB, pbLmC, pbLmD, pbLmE; uniform vec4 pbW; uniform vec3 pbSky; uniform float pbDim; uniform vec4 pbLp[ ${Math.max(1, NL)} ]; uniform vec4 pbLc[ ${Math.max(1, NL)} ]; uniform float pbLr[ ${Math.max(1, NL)} ]; uniform float pbShine;\n${drink ? 'varying vec4 vPbBody; uniform vec4 pbSkyL; uniform vec4 pbTopI; uniform samplerCube pbNear; uniform vec4 pbNearC;' : ''}\n${r.sun ? SUNF : ''}\nvec3 pbReal( vec3 v ) { return vec3( v.r > 0.0 ? min( v.r, 60.0 ) : 0.0, v.g > 0.0 ? min( v.g, 60.0 ) : 0.0, v.b > 0.0 ? min( v.b, 60.0 ) : 0.0 ); }`)
          .replace('#include <lights_fragment_maps>', chunk + (glass ? `
      { float pbE1 = 1.0 - saturate( dot( geometryNormal, geometryViewDir ) ); pbE1 *= pbE1; vec3 pbHi = reflectedLight.directSpecular;
      #ifdef USE_CLEARCOAT
        pbHi += clearcoatSpecularDirect;
      #endif
      diffuseColor.a = clamp( mix( ${glass[0].toFixed(2)}, ${glass[1].toFixed(2)}, pbE1 ) + max( pbHi.r, max( pbHi.g, pbHi.b ) ), 0.0, 1.0 ); }` : drink ? `
      { vec3 pbWn = inverseTransformDirection( geometryNormal, viewMatrix ), pbWv = inverseTransformDirection( geometryViewDir, viewMatrix ), pbWp = cameraPosition - pbWv * length( vViewPosition );
      float pbR = max( vPbBody.w, 0.003 ); vec2 pbO = pbWp.xz - vPbBody.xy;
      if ( dot( pbO, pbO ) > 1e-8 ) pbWn = normalize( vec3( normalize( pbO ) * length( pbWn.xz ), pbWn.y ).xzy );   // a drink is round: its side faces straight out from its middle, whatever flat pieces it is built of (they drew a wedge of light in a glass)
      vec3 pbIn = refract( - pbWv, pbWn, 0.75 );                                  // into the drink
      float pbQa = max( dot( pbIn.xz, pbIn.xz ), 1e-4 ), pbQb = dot( pbO, pbIn.xz ), pbQc = min( dot( pbO, pbO ) - pbR * pbR, 0.0 );
      float pbT = ( - pbQb + sqrt( max( pbQb * pbQb - pbQa * pbQc, 0.0 ) ) ) / pbQa, pbTb = pbIn.y < - 1e-3 ? max( ( vPbBody.z - pbWp.y ) / pbIn.y, 0.0 ) : 1e3;   // across to its far side, or down to its floor
      vec2 pbEx = normalize( pbO + pbIn.xz * min( pbT, pbTb ) + 1e-5 ); float pbFl = clamp( ( pbT - pbTb ) / ( 0.6 * pbR ) + 0.5, 0.0, 1.0 ); vec3 pbNe = normalize( mix( vec3( pbEx.x, 0.0, pbEx.y ), vec3( 0.0, - 1.0, 0.0 ), pbFl ) ); pbT = min( min( pbT, pbTb ), pbR * 3.0 );   // side and floor meet in a curve, not a corner (a corner drew a hard wedge in a wine glass)
      float pbTe = 0.09 * ( 1.0 - exp( - pbT / 0.09 ) );                                                                                              // depth counts for less and less, so a glass is plainly amber and a full decanter doesn't go red
      vec3 pbOut = refract( pbIn, - pbNe, 1.33 ); if ( dot( pbOut, pbOut ) < 0.5 ) pbOut = reflect( pbIn, pbNe );                                   // and out again
      vec3 pbPe = pbWp + pbIn * pbT, pbSee = pbOut.y < - 0.02 ? pbPe + pbOut * min( ( vPbBody.z - 0.004 - pbPe.y ) / pbOut.y, 0.6 ) - pbNearC.xyz : pbPe + pbOut * 0.35 - pbNearC.xyz;   // where that line lands: on the table under it, or out in the room
      vec3 pbBack = mix( pbIrr * 0.5, textureCube( pbNear, pbSee, ${DRINK.blur.toFixed(2)} ).rgb, pbNearC.w );
      vec3 pbK = clamp( ${(d.drink || DRINKS[name]) ? 'vec3( ' + (d.drink || DRINKS[name]).map(c => (+c).toFixed(3)).join(', ') + ' )' : 'pow( diffuseColor.rgb, vec3( 0.6 ) )'}, 0.003, 0.995 ), pbTr = pow( pbK, vec3( pbTe / 0.08 ) ); float pbSide = mix( 1.0, 0.25, pbFl ), pbTop = 1.0 - smoothstep( 0.25, 0.6, pbWn.y );   // no streak seen down through the drink's flat top; the more drink in the way, the deeper its colour
      vec3 pbGl = vec3( 0.0 ), pbCt = vec3( vPbBody.x, pbPe.y, vPbBody.y ), pbLd;                                                                    // a round drink is a lens: each lamp's light, and the window's, gathers into a bright streak on the side away from it
      ${LN.map((n, i) => `pbLd = pbLp[ ${i} ].xyz - pbCt; pbGl += pbLc[ ${i} ].rgb * ( pbLp[ ${i} ].w * pbW.${srcOf(n)} * pbTopI.${srcOf(n)} / ( 4.0 * PI * PI * max( dot( pbLd, pbLd ), 0.05 ) ) * pbSide * pbTop * pow( saturate( dot( pbEx, - normalize( pbLd.xz ) ) ), ${DRINK.tight.toFixed(1)} ) );`).join('\n      ')}
      pbLd = pbSkyL.xyz - pbCt; pbGl += pbSky * ( pbSkyL.w / ( 4.0 * PI * PI * max( dot( pbLd, pbLd ), 0.05 ) ) * pbSide * pbTop * pow( saturate( dot( pbEx, - normalize( pbLd.xz ) ) ), ${DRINK.tight.toFixed(1)} ) );
      vec3 pbKs = pow( pbK, vec3( 0.8 + pbTe * 11.5 ) ); float pbDeep = 1.0 - dot( pbTr, vec3( 0.3, 0.6, 0.1 ) ), pbRim = pbWn.y > 0.5 ? pow( saturate( length( pbO ) / pbR ), 12.0 ) : 0.0;   // its colour at this depth; how much is in the way; the bright ring where its top meets the glass
      float pbCalm = 1.0 - ${DRINK.day.toFixed(2)} * saturate( dot( pbD * pbD * pbD * pbSky * pbDim, vec3( 0.3, 0.6, 0.1 ) ) / max( dot( pbIrr, vec3( 0.3, 0.6, 0.1 ) ), 1e-4 ) );   // by day the window's light made the same drink far paler than by lamplight; Marie chose the lamplit look, so daylight glows in it less
      totalEmissiveRadiance += pbReal( pbBack * pbTr * ( ${DRINK.back.toFixed(2)} * ( 0.6 + 0.4 * pbCalm ) ) + pbCalm * pbKs * ( pbGl * ${DRINK.gather.toFixed(2)} + pbIrr * ( ${DRINK.body.toFixed(2)} * pbDeep + ${DRINK.rim.toFixed(2)} * pbRim + ${DRINK.floor.toFixed(2)} * ( 1.0 - pbSide ) ) ) );
      material.diffuseColor = vec3( 0.0 ); }` : ''));
      };
      m.customProgramCacheKey = () => 'pb' + id + (r.sun ? 'S' : '') + (coat ? 'c' : nap ? 'n' : 's') + (glass ? 'g' + glass.join() : drink ? 'd' + (d.drink || name) : '');
      r.disposables.push(m); return (r.made[key] = m);
    }
    function plain(name, g) {
      const key = g + '|' + name; if (r.plainMade[key]) return r.plainMade[key]; const d = info.mats[name] || {}, L = T[g];
      const m = new THREE.ShaderMaterial({ transparent: name.includes('glass'), depthWrite: !name.includes('glass'), uniforms: { map: { value: L.alb }, a: { value: lmOr(g, 0) }, b: { value: lmOr(g, 1) }, c: { value: lmOr(g, 2) }, e: { value: lmOr(g, 3) }, s: { value: L.sky || black }, w: L.w, sky: L.skyw, k: { value: (d.dim || 1) * (d.metal > 0.5 ? 0.8 : 1) }, o: { value: glassOf(name) ? Math.max(0.2, glassOf(name)[0]) : 1 }, ...(r.sun ? { pbSunM: r.sun.M, pbSunMap: r.sun.map, pbSunC: r.sun.C, pbSunL: r.sun.L, pbSunP: r.sun.P, pbSunT: r.sun.T } : {}) },
        vertexShader: r.sun ? 'uniform mat4 pbSunM; varying vec3 vPbSun; varying vec3 vPbN; varying vec2 vUv; void main() { vUv = uv; vPbN = mat3( modelMatrix ) * normal; vPbSun = ( pbSunM * modelMatrix * vec4( position, 1.0 ) ).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }'
          : 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
        fragmentShader: `uniform sampler2D map; uniform sampler2D a; uniform sampler2D b; uniform sampler2D c; uniform sampler2D e; uniform sampler2D s; uniform vec4 w; uniform vec3 sky; uniform float k; uniform float o; varying vec2 vUv;
          ${r.sun ? '#include <packing>\nvarying vec3 vPbN;\n' + SUNF : ''}
          void main() { vec3 A = texture2D( a, vUv ).rgb, B = texture2D( b, vUv ).rgb, C = texture2D( c, vUv ).rgb, E = texture2D( e, vUv ).rgb, S = texture2D( s, vUv ).rgb;
            gl_FragColor = vec4( texture2D( map, vUv ).rgb * ( A * A * A * w.x + B * B * B * w.y + C * C * C * w.z + E * E * E * w.w + S * S * S * sky${r.sun ? ' + pbSunC.rgb * pbSunLit( dot( normalize( vPbN ), pbSunL ) )' : ''} ) * k, o );
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }` });
      r.disposables.push(m); return (r.plainMade[key] = m);
    }
    r.plain = plain; r.material = material;
    const room = gltf.scene; r.root = room; scene.add(room); room.updateMatrixWorld(true); let mirrorSrc = null; r.tris = 0;
    const dayFrom = new THREE.Vector3(info.win ? (info.winwall === 'right' ? 0.85 : -0.85) : 0.2, 0.45, 0.3).normalize();        // where the light on a shade that is out mostly comes from: the window, or above
    room.traverse(o => {
      if (!o.isMesh) return;
      let g = null; for (let n = o; n && !g; n = n.parent) { const k = (n.name || '').split(/[_.]/)[0]; if (k === 'shell' || k === 'things' || k === 'glows' || k === 'mirror') g = k; else if (k === 'loose') { g = k; r.loose[n.name.slice(6)] = n; o.userData.loose = n; } }
      r.tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; r.disposables.push(o.geometry);
      o.userData.stuff = o.material.name; r.solids.push(o);
      if (g === 'mirror') { mirrorSrc = o; return; }
      if (g === 'glows') {
        const d = info.mats[o.material.name] || {}; const m = new THREE.MeshBasicMaterial(); o.geometry.computeBoundingBox(); const c = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).getCenter(new THREE.Vector3());
        m.userData = { glow: d.glow || 'gas', emit: d.emit || [1, 0.8, 0.5, 2], own: d.own || null, frost: /_frost/.test(o.material.name), body: { value: new THREE.Vector3() }, flame: /_flame/.test(o.material.name) && !d.own, at: [c.x, -c.z, c.y] }; if (d.own) m.onBeforeCompile = shadeOwn(m.userData.body, dayFrom); else if (r.spec.coals && /_embers/.test(o.material.name)) { m.onBeforeCompile = hotCoal; m.toneMapped = false; } r.glowMats.push(m); o.material = m; r.disposables.push(m); return; }
      if (o.material.name.startsWith('liq')) { drinkBody(o); r.drinks.push(o); }
      r.painted.push([o, o.material.name, g || 'things']); o.material = material(o.material.name, g || 'things');
    });
    /* the loose things (the kitchen's spreads, the cat's two places, the bells: roombake.loose): each its own node on the `loose` maps. Those that take each other's place share an `alt`,
       and one is there at a time: the `first`, until r.show(key) says otherwise. ?loose=key,key tries others. A thing that isn't there can't be tapped or stand in the way of a tap */
    { const L = info.loose || {}; r.show = key => { const a = (L[key] || {}).alt; if (!r.loose[key]) return false; Object.keys(r.loose).forEach(k => { if (a ? L[k] && L[k].alt === a : k === key) r.loose[k].visible = k === key; }); draw(); return true; };
      r.shown = alt => Object.keys(r.loose).find(k => L[k] && L[k].alt === alt && r.loose[k].visible);
      Object.keys(r.loose).forEach(k => { r.loose[k].visible = !(L[k] && L[k].alt) || !!L[k].first; }); (q.get('loose') || '').split(',').filter(Boolean).forEach(k => r.show(k)); }
    /* the overmantel mirror, where a room has one */
    r.mirror = null;
    if (mirrorSrc) {
      mirrorSrc.geometry.computeBoundingBox(); const bb = mirrorSrc.geometry.boundingBox.clone().applyMatrix4(mirrorSrc.matrixWorld), sz = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
      mirrorSrc.visible = false; const px = coarse ? 512 : 1024;
      const side = sz.x < sz.z, mw = side ? sz.z : sz.x, sg = c.x > 0 ? 1 : -1;                                                     // hung on a side wall (the bathroom's) or on the far one (the parlor's)
      r.mirror = new Reflector(new THREE.PlaneGeometry(mw, sz.y), { textureWidth: px, textureHeight: Math.round(px * sz.y / mw), color: spec.mirror ? new THREE.Color(spec.mirror).getHex() : 0x8a8a8a, multisample: 4 });
      if (side) { r.mirror.rotation.y = -sg * Math.PI / 2; r.mirror.position.set((sg > 0 ? bb.min.x : bb.max.x) - sg * 0.001, c.y, c.z); } else r.mirror.position.set(c.x, c.y, bb.max.z + 0.001); scene.add(r.mirror); r.mirrorAt = { side, sg, w: mw, h: sz.y, at: r.mirror.position.clone() };
    }
    (spec.behind || []).forEach(b => { const g = new THREE.BoxGeometry(b[1] - b[0], b[5] - b[4], b[3] - b[2]), m = new THREE.MeshBasicMaterial({ color: 0x060404 }), o = new THREE.Mesh(g, m); o.position.copy(Y([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])); room.add(o); r.disposables.push(g, m); });      // something dark behind a joint, so neither the sky nor pale plaster glints through it
    if (spec.cards) await cards(r, room, D, V);
    if (info.win) street(r); else r.skyPanels = null;
    if (info.lights.L_fire) fire(r);
    shineSetup(r);
    walking(r); if (info.climb) climbing(r);
    taps(r); if (r.climb) r.climb.list(); if (spec.wind) { const was = r.SAY.window; breezes(r); windowView(r, was); }
    lampsPanel(r);
    R = r; standAt(arrival(r, arriveKey)); if (r.climb) { r.climb.arrive(arriveKey); r.climb.tell(); }
    r.frontier = {}; Object.entries(spec.doors || {}).forEach(([k, d]) => { r.frontier[k] = d; });
    return r;
  }
  /* ---------- stairs you climb (1 Jan 2027; Marie: "I would like to be able to see locomotion on the stairs rather than magically have everything go black
     and now you're on another floor"). A room with `climb` in its room.json is walked along one line, `path` (points on the floor, in the room's metres), resting
     at `rest` (the foot, the half-landing, the top). Step forward, a tap, or the up arrow climbs to the next rest in the direction you face; the eye rises with the
     treads and turns with the stair unless a finger is turning it. At either end the next room is come into by a dissolve (softTo), never a dark.
     Nothing runs while you stand still. Calm motion goes from rest to rest at once. ---------- */
  function climbing(r) {
    const c = r.info.climb, P = c.path.map(Y), cum = [0]; for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + P[i].distanceTo(P[i - 1]));
    const total = cum[cum.length - 1], rests = c.rest.map(k => { const i = Math.min(P.length - 2, Math.floor(k)); return cum[i] + (cum[i + 1] - cum[i]) * (k - i); });
    const seg = s => { let i = 0; while (i < P.length - 2 && s > cum[i + 1]) i++; return i; };
    const at = s => { const i = seg(s), t = (s - cum[i]) / Math.max(1e-6, cum[i + 1] - cum[i]); return P[i].clone().lerp(P[i + 1], Math.max(0, Math.min(1, t))); };
    const st = r.climb = { s: 0, to: null, raf: 0, rests, total };
    const put = () => { const i = seg(st.s), p = at(st.s), slope = (P[i + 1].y - P[i].y) / Math.max(1e-6, Math.hypot(P[i + 1].x - P[i].x, P[i + 1].z - P[i].z));
      const run = Math.hypot(p.x - P[i].x, p.z - P[i].z), bob = slope && !calm ? Math.abs(Math.sin(Math.PI * run / c.tread)) * 0.03 : 0; pos.set(p.x, p.y + c.eye + bob, p.z); return [i, slope]; };
    const ends = { 0: r.spec.doors && r.spec.doors.foot, 1: r.spec.doors && r.spec.doors.top };
    const arrived = () => { st.to = null; home.copy(pos); yaw0 = yaw; pitch0 = pitch; const e = st.s < 0.01 ? 0 : st.s > total - 0.01 ? 1 : -1; if (e >= 0 && st.out && ends[e]) { st.out = false; const d_ = ends[e]; setTimeout(() => softTo(d_), 0); } st.out = false;
      if (e < 0 && st.dir && !pts.size) { const f = at(Math.max(0, Math.min(total, st.s + st.dir * 2.4))); f.y += c.eye + (st.dir > 0 ? 0.1 : -0.5); face(f); home.copy(pos); }      // on the half-landing, turn to the flight that comes next
      draw(); if (st.tell) st.tell(); };
    function step(now) {
      st.raf = 0; if (R !== r || st.to == null) return; const dt = st.t ? Math.min(0.05, (now - st.t) / 1000) : 0.016; st.t = now;
      const dir = Math.sign(st.to - st.s), i = seg(st.s + dir * 0.01), flat = Math.abs(P[i + 1].y - P[i].y) < 0.01, v = flat ? 1.25 : 0.95;
      st.s += dir * v * dt; if ((st.to - st.s) * dir <= 0) st.s = st.to;
      const [, slope] = put(), ahead = at(Math.max(0, Math.min(total, st.s + dir * 1.7))), here = at(st.s), d = ahead.clone().sub(here);
      if (!pts.size && d.lengthSq() > 1e-4) {                              // the head turns with the stair, and looks a little up a flight going up, down one going down
        const y1 = Math.atan2(-d.x, -d.z), dy = Math.atan2(Math.sin(y1 - yaw), Math.cos(y1 - yaw)), p1 = slope ? (dir * slope > 0 ? 0.03 : -0.4) : -0.04, k = 1 - Math.exp(-dt * 3.2);
        yaw += dy * k; pitch += (p1 - pitch) * k; }
      if (st.s === st.to) arrived(); else { draw(); st.raf = requestAnimationFrame(step); }
    }
    const start = (to, out) => { st.to = to; st.dir = Math.sign(to - st.s) || st.dir; st.out = !!out; st.t = 0; r.turn = r.walk = null; if (calm || still) { st.s = to; put(); const a = at(Math.max(0, Math.min(total, to + (to > 0.01 ? -0.6 : 0.6)))), h = at(to), d = to > total - 0.01 || to < 0.01 ? h.clone().sub(a) : a.clone().sub(h); if (to > total - 0.01 || to < 0.01) { yaw = Math.atan2(-d.x, -d.z); pitch = 0; } arrived(); return; } if (!st.raf) st.raf = requestAnimationFrame(step); };
    st.toEnd = k => start(k === 'top' ? total : 0, true);                    // a tap on the arch below or the landing above: all the way there, and on through
    st.arrive = key => { st.s = key === 'top' ? total : key === 'half' ? rests[1] : 0; st.to = null; put(); home.copy(pos); };
    st.begin = () => { const up = st.s < total / 2; start(up ? rests.find(x => x > st.s + 0.01) : [...rests].reverse().find(x => x < st.s - 0.01)); };      // come in at the foot: up to the half-landing; at the top: down to it
    r.go = function (dir) {                                                // forward is the way you face: up if you look up the stair, down if you look down it
      if (st.to != null) { const back = Math.sign(st.to - st.s); start(back * dir > 0 ? st.to : rests.filter(x => (x - st.s) * -back > 0.01).sort((a, b) => Math.abs(a - st.s) - Math.abs(b - st.s))[0] ?? st.s); return; }
      const a = at(Math.min(total, st.s + 0.5)), b = at(Math.max(0, st.s - 0.5)), t = a.sub(b), f = -Math.sin(yaw) * t.x - Math.cos(yaw) * t.z, sg = (f >= 0 ? 1 : -1) * dir;
      const next = sg > 0 ? rests.find(x => x > st.s + 0.01) : [...rests].reverse().find(x => x < st.s - 0.01);
      if (next == null) { const e = ends[sg > 0 ? 1 : 0]; if (e) softTo(e); return; }
      start(next, next < 0.01 || next > total - 0.01);
    };
    r.goTo = function (x, z, then) { r.go(1); if (then) then(); return true; };
    const next = sg => sg > 0 ? rests.find(x => x > st.s + 0.01) : [...rests].reverse().find(x => x < st.s - 0.01), name = x => x < 0.01 ? 'foot' : x > total - 0.01 ? 'top' : 'half';
    st.step = sg => { const n = next(sg), e = ends[sg > 0 ? 1 : 0]; if (n == null) { if (e) softTo(e); } else start(n, name(n) !== 'half'); };      // one flight up or down, whichever way you face
    /* for a screen reader or a keyboard: two buttons, a flight at a time, that say where they lead, and a line read out when you get there (nothing of it is seen unless focused) */
    const WHERE = { foot: 'At the foot of the stairs. The hall is behind you.', half: 'On the half-landing, by the stair window.', top: 'At the top of the stairs. The landing is ahead.' }, LEAD = { foot: 'Down to the hall', half: 'to the half-landing', top: 'Up to the landing' };
    st.list = () => { const box = $('pb-list'), mk = (k, sg) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.addEventListener('click', () => { touched(); st.step(sg); }); box.prepend(b); return b; };
      st.dn = mk('climbdown', -1); st.up = mk('climbup', 1); st.live = document.createElement('p'); st.live.setAttribute('role', 'status'); st.live.style.cssText = 'position:absolute;width:1px;height:1px;margin:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap'; box.append(st.live); st.told = ''; st.tell(); };
    st.tell = () => { if (!st.up || st.to != null) return; const n = name(st.s); [[st.up, 1], [st.dn, -1]].forEach(([b, sg]) => { const x = next(sg), to = x == null ? (sg > 0 ? 'top' : 'foot') : name(x); b.textContent = to === 'half' ? (sg > 0 ? 'Up ' : 'Down ') + LEAD.half : LEAD[to]; }); if (st.told !== n) { st.told = n; st.live.textContent = WHERE[n]; } };
    st.state = () => ({ s: +st.s.toFixed(2), total: +total.toFixed(2), rests: rests.map(x => +x.toFixed(2)), at: st.to == null ? name(st.s) : '', moving: st.to != null, y: +pos.y.toFixed(2) });
  }
  /* ---------- a window that opens, and curtains in the real Boston wind (1 Jan 2027; Marie: "in breezy weather, the curtains have different responses to a light breeze
     or a gale force"). A room with `wind` in house.json. Nothing is baked again: when the room has loaded, the lower sash's bars and the curtains are lifted out of the room's
     own mesh, corner for corner, with the colour and light they were baked with. The sash slides up behind the upper one on a tap; the curtains hang from their pole and
     are moved by the wind's real speed and bearing (the weather the sky already fetches), strongly when it blows at the window, a flutter when it blows across, hardly
     at all in the lee. NOTHING MOVES UNLESS THE WINDOW IS OPEN AND THE CURTAINS ARE IN VIEW: the loop stops itself otherwise, and looking back starts it. Calm motion: the
     sash moves at once and the curtains hang still. `?window=open` starts it open; `?wx=code,cloud,snow,mph,bearing` sets the wind. ---------- */
  function breezes(r) {
    const W = r.spec.wind, prims = []; r.root.traverse(o => { if (o.isMesh && o.geometry.index && o.geometry.attributes.uv && r.painted.some(p => p[0] === o)) prims.push(o); });
    const inb = (p, b, m) => p.x > b[0] - m && p.x < b[1] + m && -p.z > b[2] - m && -p.z < b[3] + m && p.y > b[4] - m && p.y < b[5] + m, v3 = [0, 1, 2].map(() => new THREE.Vector3()), cen = new THREE.Vector3();
    function take(o, test, leave) {                                               // the triangles of one mesh that pass the test, in the room's own space; the mesh keeps the rest
      const g = o.geometry, P = g.attributes.position, U = g.attributes.uv, N = g.attributes.normal, I = g.index, keep = [], out = []; o.updateMatrixWorld();
      for (let t = 0; t < I.count; t += 3) { const ids = [I.getX(t), I.getX(t + 1), I.getX(t + 2)]; ids.forEach((i, k) => v3[k].fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld));
        if (test(v3)) out.push(ids.map((i, k) => ({ p: v3[k].clone(), u: [U.getX(i), U.getY(i)], n: N ? [N.getX(i), N.getY(i), N.getZ(i)] : [0, 1, 0] }))); else keep.push(...ids); }
      if (out.length && !leave) g.setIndex(keep); return out;
    }
    function made(tris, src, moving) {
      const n = tris.length * 3, P = new Float32Array(n * 3), U = new Float32Array(n * 2), N = new Float32Array(n * 3); let k = 0;
      tris.forEach(t => t.forEach(c => { P.set([c.p.x, c.p.y, c.p.z], k * 3); U.set(c.u, k * 2); N.set(c.n, k * 3); k++; }));
      const g = new THREE.BufferGeometry(), pa = new THREE.BufferAttribute(P, 3); if (moving) pa.setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', pa); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
      const m = new THREE.Mesh(g, src.material), e = r.painted.find(q => q[0] === src); m.frustumCulled = !moving; r.root.add(m); r.disposables.push(g); if (e) r.painted.push([m, e[1], e[2]]); return m;
    }
    // the lower sash: every bar inside the frame is cut at the meeting rail; what is below it moves
    const called = o => { const e = r.painted.find(q => q[0] === o); return e ? e[1] : o.material.name || ''; }, fits = (T, o) => (!T.of || new RegExp(T.of).test(called(o))) && !(T.not && new RegExp(T.not).test(called(o)));   // `of`, `not`: which materials, by name, where the box alone is not enough
    const S = W.sash, mid = W.mid, lerp = (a, b, t) => ({ p: a.p.clone().lerp(b.p, t), u: [a.u[0] + (b.u[0] - a.u[0]) * t, a.u[1] + (b.u[1] - a.u[1]) * t], n: a.n });
    const cut = (tri, below) => { const o = []; for (let i = 0; i < 3; i++) { const a = tri[i], b = tri[(i + 1) % 3], ia = below ? a.p.y <= mid : a.p.y >= mid, ib = below ? b.p.y <= mid : b.p.y >= mid; if (ia) o.push(a); if (ia !== ib) o.push(lerp(a, b, (mid - a.p.y) / (b.p.y - a.p.y))); } const t = []; for (let i = 1; i + 1 < o.length; i++) t.push([o[0], o[i], o[i + 1]]); return t; };
    const inside = v => { cen.copy(v[0]).add(v[1]).add(v[2]).multiplyScalar(1 / 3); return v.every(q => inb(q, S, 0.004)) && inb(cen, S, -0.004); };
    let sash = null; const sgn = W.normal[0] || 0, sgz = -(W.normal[1] || 0);
    prims.forEach(o => { if (W.frame && called(o) !== W.frame) return; const got = take(o, inside); if (!got.length) return; const lo = got.flatMap(t => cut(t, true)), hi = got.flatMap(t => cut(t, false)), copy = (t, dx, dy, dz) => t.map(c => ({ p: c.p.clone().add(new THREE.Vector3(dx, dy, dz)), u: c.u, n: c.n }));
      const rail = lo.filter(t => t.every(c => c.p.y >= mid - 0.03)), along = c => W.normal[0] ? -c.p.z : c.p.x, stile = lo.filter(t => !rail.includes(t) && t.every(c => Math.abs(along(c) - W.t) < 0.03));
      const extra = [...rail.map(t => copy(t, 0, -(mid - 0.026 - S[4]), 0)), ...[-1, 1].flatMap(sd => stile.map(t => W.normal[0] ? copy(t, 0, 0, -sd * (W.w / 2 - 0.024)) : copy(t, sd * (W.w / 2 - 0.024), 0, 0)))];
      if (hi.length) made(hi, o, false); const m = made(lo.concat(extra), o, false); m.position.set(sgn * 0.024, 0, sgz * 0.024); m.userData.slides = true; (sash = sash || []).push(m); });
    // the curtains
    const count = (o, test) => { const P = o.geometry.attributes.position, I = o.geometry.index; let n = 0; o.updateMatrixWorld(); for (let t = 0; t < I.count; t += 3) { for (let k = 0; k < 3; k++) v3[k].fromBufferAttribute(P, I.getX(t + k)).applyMatrix4(o.matrixWorld); if (test(v3)) n++; } return n; };
    const curtains = []; (W.curtains || []).forEach((b, ci) => { const test = v => v.every(q => inb(q, b, 0)), best = prims.filter(o => !W.drape || called(o) === W.drape).map(o => [count(o, test), o]).sort((x, y) => y[0] - x[0])[0];      // the cloth is the one material with most of itself in the box; the pole, its rings and the wall behind stay where they are
      [best && best[0] > 50 ? best[1] : null].forEach(o => { if (!o) return; const got = take(o, test); if (!got.length) return; const m = made(got, o, true), base = m.geometry.attributes.position.array.slice(); let top = -1e9, bot = 1e9; for (let i = 1; i < base.length; i += 3) { top = Math.max(top, base[i]); bot = Math.min(bot, base[i]); }
      m.geometry.computeBoundingBox(); curtains.push({ m, base, top, bot, ph: ci * 2.1, box: m.geometry.boundingBox.clone().expandByScalar(0.9) }); }); });
    /* what else answers the wind (Marie, 1 Jan: "the room needed to demonstrate the wind... planned sequences for each speed"). No physics: each thing has a rehearsed answer that grows
       with the wind that reaches it (the wind at the window, less with distance). `things` in the room's `wind`: `rock` (stands on something and tips: Caruso's cage), `swing` (hangs:
       the gasolier), `bird` (fluffs in a little wind, shuffles in more, and in a stiff one is blown off his perch to the floor of his cage until it drops). `fire: true`: the flames
       lean and flutter, the firelight shivers, and a wind that stays stiff banks the fire. `leaves`: in autumn a fair wind brings leaves in, in spring a stiff one green ones, and
       when it is snowing, snow; they come to rest and stay. All of it only while the window is open and in view. */
    /* an open book's leaves: three copies of the page on the window's side lie on it unseen; the wind gets under the free edge, and they rise, riffle over and fall back. Each corner is
       kept as how far it is from the spine and where it is along it, so a leaf can be bent without a bone in it. */
    function leaves3(lot) {
      const mean = tr => { const c = new THREE.Vector3(); tr.forEach(t => t.forEach(q => c.add(q.p))); return c.multiplyScalar(1 / (tr.length * 3)); }, c = lot.map(l => mean(l[0])), w = W.normal[0] ? c.map(v => v.x * W.normal[0]) : c.map(v => -v.z * W.normal[1]), i = w[0] < w[1] ? 0 : 1;
      const out = c[i].clone().sub(c[1 - i]).setY(0).normalize(), side = new THREE.Vector3(-out.z, 0, out.x), [tris, src] = lot[i]; let lo = 1e9, hi = -1e9, low = 1e9; tris.forEach(t => t.forEach(q => { const d = q.p.dot(out); lo = Math.min(lo, d); hi = Math.max(hi, d); low = Math.min(low, q.p.y); }));
      const both = tris.concat(tris.map(t => [t[0], t[2], t[1]]));
      return [0, 1, 2].map(k => { const m = made(both.map(t => t.map(q => ({ ...q, p: q.p.clone() }))), src, true); m.visible = false; const B = m.geometry.attributes.position.array, at = new Float32Array(B.length); for (let j = 0; j < B.length; j += 3) { const v = new THREE.Vector3(B[j], B[j + 1], B[j + 2]); at[j] = (v.dot(out) - lo) / (hi - lo); at[j + 1] = v.dot(side); at[j + 2] = v.y; }
        return { m, leaf: { at, out, side, lo, w: hi - lo, low, k, th: 0 } }; }).map(x => x);
    }
    const all = []; r.root.traverse(o => { if (o.isMesh && o.geometry.index && o.geometry.attributes.uv) all.push(o); });
    const things = (W.things || []).map(T => { const g = new THREE.Group(), pv = Y(T.pivot), soft = [], leafs = T.kind === 'riffle', lot = []; g.position.copy(pv); let n = 0;
      all.forEach(o => { if (!fits(T, o)) return; const got = take(o, v => v.every(q => inb(q, T.box, 0)), leafs); if (!got.length) return; got.forEach(t => t.forEach(c => c.p.sub(pv))); n += got.length; if (leafs) { lot.push([got, o]); return; }
        const m = made(got, o, T.kind === 'flutter'); g.add(m); if (T.kind === 'flutter') soft.push({ m, base: m.geometry.attributes.position.array.slice() }); });
      if (leafs && lot.length === 2) soft.push(...leaves3(lot));
      return { ...T, g, n, soft, at: new THREE.Vector2(T.pivot[0], T.pivot[1]), s: 0, down: 0, since: 0 }; });
    things.forEach(T => { const up = T.on && things.find(x => x.k === T.on); if (up) { T.g.position.sub(up.g.position); up.g.add(T.g); } else r.root.add(T.g); T.soft.forEach(f => T.g.add(f.m)); });
    const winAt = new THREE.Vector2(W.normal[0] ? S[1] : W.t, W.normal[0] ? W.t : S[3]), reach = (a, x, y) => { const d = Math.hypot(x - winAt.x, y - winAt.y); return a.mph * Math.max(0.14, a.into, 0.4 * a.cross) / (1 + (d / 4.5) * (d / 4.5)); };
    const fireAt = r.info.lights.L_fire, leaves = [], LEAFMAX = { autumn: 40, spring: 14, snow: 30, drop: 26 }; let leafDue = 0, dropDue = 0, fireStiff = 0, told = false, toldWet = false;
    const NX = W.normal[0] || 0, NZ = -(W.normal[1] || 0);                   // the way into the room from the window, in the page's axes
    const seasonNow = () => { let k = ''; try { k = window.PecSky.season(); } catch (e) {} const w = wxNow || {}, c = +w.weather_code; if ((c >= 71 && c <= 77) || c === 85 || c === 86) return 'snow'; return /autumn|fall/.test(k) ? 'autumn' : /spring/.test(k) ? 'spring' : ''; };
    const precip = () => { const v = +(wxNow || {}).precipitation; return v > 0 ? v : 0; }, sharpen = (b, full) => { const v = precip(); return b && v ? Math.min(1, (b + Math.min(1, v / full)) / 2 + 0.1) : b; };   // the feed's precipitation (mm of water) moves the code's figure up or down
    const wetNow = () => { const c = +(wxNow || {}).weather_code; return sharpen(c >= 95 ? 0.9 : c === 65 || c === 67 || c === 82 ? 1 : c === 63 || c === 81 ? 0.7 : c === 61 || c === 66 || c === 80 ? 0.45 : c >= 51 && c <= 57 ? 0.22 : 0, 3); };
    const snowNow = () => { const c = +(wxNow || {}).weather_code; return sharpen(c === 75 || c === 86 ? 1 : c === 73 || c === 85 ? 0.6 : c === 71 ? 0.3 : c === 77 ? 0.2 : 0, 1.2); };            // how hard it is snowing, 0 to 1
    const lying = () => Math.max(0, +(wxNow || {}).snow_depth || 0);                                          // metres of snow on the ground in Boston   // how hard it is raining in Boston, 0 to 1
    const stormy = () => +(wxNow || {}).weather_code >= 95;
    /* what lies under a falling leaf: the room's own tops, read once from its mesh, a few thousand triangles a frame, so a leaf comes to rest on the table, a chair seat or the floor,
       and stops against a chair's back instead of going through it */
    const CELL = 0.06, GX = Math.ceil(2 * r.RX / CELL), GZ = Math.ceil(2 * r.RZ / CELL); let tops = null, topsJob = null;
    function topsStart() {
      tops = new Float32Array(GX * GZ); const list = []; r.root.traverse(o => { if (o.isMesh && o.geometry.index && !o.userData.air) list.push(o); });
      topsJob = (function* () { const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(); let n = 0;
        for (const o of list) { const P = o.geometry.attributes.position, I = o.geometry.index; o.updateMatrixWorld();
          for (let t = 0; t < I.count; t += 3) { if (++n % 25000 === 0) yield;
            a.fromBufferAttribute(P, I.getX(t)).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(P, I.getX(t + 1)).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(P, I.getX(t + 2)).applyMatrix4(o.matrixWorld);
            const top = Math.max(a.y, b.y, c.y); if (top > 1.7 || top < 0.004) continue;
            const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, vx = c.x - a.x, vy = c.y - a.y, vz = c.z - a.z, ny = uz * vx - ux * vz, len = Math.hypot(uy * vz - uz * vy, ny, ux * vy - uy * vx); if (len < 1e-9 || Math.abs(ny) / len < 0.5) continue;
            const i0 = Math.max(0, Math.floor((Math.min(a.x, b.x, c.x) + r.RX) / CELL)), i1 = Math.min(GX - 1, Math.floor((Math.max(a.x, b.x, c.x) + r.RX) / CELL)), j0 = Math.max(0, Math.floor((Math.min(a.z, b.z, c.z) + r.RZ) / CELL)), j1 = Math.min(GZ - 1, Math.floor((Math.max(a.z, b.z, c.z) + r.RZ) / CELL));
            for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const px = (i + 0.5) * CELL - r.RX - a.x, pz = (j + 0.5) * CELL - r.RZ - a.z, s = (px * vz - pz * vx) / -ny, q = (ux * pz - uz * px) / -ny;
              if ((i0 === i1 && j0 === j1) || (s >= -0.02 && q >= -0.02 && s + q <= 1.02)) { const y = i0 === i1 && j0 === j1 ? top : a.y + s * uy + q * vy, k = j * GX + i; if (y > tops[k] && y <= top + 0.001) tops[k] = y; } } } }
        topsJob = null; })();
    }
    const hAt = (x, z) => { if (!tops) return 0; const i = Math.floor((x + r.RX) / CELL), j = Math.floor((z + r.RZ) / CELL); return i < 0 || j < 0 || i >= GX || j >= GZ ? 0 : tops[j * GX + i]; };
    // the leaves themselves: three shapes drawn here, folded a little along the rib, darker at the rib; lit by whatever lights the floor by the window
    let kit = null;
    function leafKit() {
      const blade = (rf, n, fold, rim, rib) => { const P = [0, 0, 0], C = [...rib], I = []; for (let i = 0; i <= n; i++) { const th = i / n * 6.2832, d = rf(th), x = d * Math.sin(th); P.push(x, Math.abs(x) * fold, d * Math.cos(th)); C.push(...rim); }
        for (let i = 1; i <= n; i++) I.push(0, i, i + 1); const b = P.length / 3, L = rf(Math.PI); P.push(-0.0022, 0, -L + 0.004, 0.0022, 0, -L + 0.004, 0, 0, -L - 0.022); C.push(...rib, ...rib, ...rib); I.push(b, b + 1, b + 2); return { P, C, I }; };
      const geo = f => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(f.P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(f.C, 3)); g.setIndex(f.I); r.disposables.push(g); return g; };
      const oval = (L, Wd) => th => L * Wd / Math.hypot(Wd * Math.cos(th), L * Math.sin(th)) * (1 + 0.3 * Math.pow(Math.max(0, Math.cos(th)), 10)) * (1 + 0.04 * Math.sin(16 * th));
      const one = [1, 1, 1], rib = [0.55, 0.45, 0.4], elm = oval(0.046, 0.024), oak = oval(0.055, 0.026);
      const forms = [blade(elm, 32, 0.3, one, rib), blade(th => { const d = th > Math.PI ? th - 6.2832 : th; return 0.013 + Math.max(...[[0, 0.05], [0.95, 0.041], [-0.95, 0.041], [1.85, 0.024], [-1.85, 0.024]].map(([c, am]) => am * Math.max(0, 1 - Math.abs(d - c) / 0.44))); }, 60, 0.14, one, rib), blade(th => oak(th) * (1 + 0.24 * Math.sin(9 * th)), 45, 0.2, one, rib)].map(geo);
      // a green twig for a stiff spring wind: a stick and five small leaves, one piece
      const tw = { P: [-0.003, 0, -0.12, 0.003, 0, -0.12, 0.002, 0, 0.11, -0.002, 0, 0.11], C: [0.2, 0.12, 0.06, 0.2, 0.12, 0.06, 0.2, 0.12, 0.06, 0.2, 0.12, 0.06], I: [0, 1, 2, 0, 2, 3] };
      [[-0.07, 1], [-0.03, -1], [0.01, 1], [0.05, -1], [0.1, 0]].forEach(([z, side], n) => { const f = blade(elm, 20, 0.3, [0.2 + 0.05 * (n % 2), 0.5, 0.07], [0.11, 0.3, 0.05]), b = tw.P.length / 3, an = side * 0.95, co = Math.cos(an), si = Math.sin(an), sc = 0.72;
        for (let i = 0; i < f.P.length; i += 3) { const x = f.P[i] * sc, zz = (f.P[i + 2] + 0.05) * sc; tw.P.push(x * co + zz * si, f.P[i + 1] * sc + 0.002, z - x * si + zz * co); } tw.C.push(...f.C); f.I.forEach(i => tw.I.push(b + i)); });
      const plain = g => { g.setAttribute('color', new THREE.Float32BufferAttribute(new Array(g.attributes.position.count * 3).fill(1), 3)); r.disposables.push(g); return g; };
      const drop = plain(new THREE.PlaneGeometry(0.005, 0.07)); if (NX) drop.rotateY(Math.PI / 2); const flake = plain(new THREE.CircleGeometry(0.011, 6)); flake.rotateX(-Math.PI / 2);
      const tints = { autumn: [[0.62, 0.16, 0.03], [0.72, 0.36, 0.04], [0.38, 0.05, 0.02], [0.5, 0.27, 0.05], [0.27, 0.11, 0.03]], spring: [[0.16, 0.42, 0.05], [0.26, 0.52, 0.08], [0.1, 0.3, 0.04]], twig: [[1, 1, 1]], snow: [[0.85, 0.88, 0.92]], drop: [[0.6, 0.66, 0.72]] }, mats = {}, every = [];
      Object.keys(tints).forEach(k => { mats[k] = tints[k].map(t => { const m = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, transparent: k === 'drop', opacity: k === 'drop' ? 0.5 : 1, depthWrite: k !== 'drop' }); m.userData.t = t; r.disposables.push(m); every.push(m); return m; }); });
      const speck = new THREE.CircleGeometry(0.02, 7); speck.rotateX(-Math.PI / 2); r.disposables.push(speck);
      const inst = (n, mat) => { const m = new THREE.InstancedMesh(speck, mat, n); m.count = 0; m.frustumCulled = false; m.userData.air = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); r.root.add(m); r.disposables.push(mat); return { m, at: 0, n, t0: 0 }; };
      const white = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }); white.userData.t = [0.86, 0.89, 0.93]; every.push(white);
      const dark = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.4, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
      kit = { forms, twig: geo(tw), drop, flake, mats, dust: inst(700, white), splat: inst(140, dark), white };
      const lit = l => every.forEach(m => m.color.setRGB(...m.userData.t.map((t, i) => t * Math.min(1.2, l[i] * 0.7))));
      const inAt = [winAt.x + (W.normal[0] || 0) * 1.1, winAt.y + (W.normal[1] || 0) * 1.1, 0.2]; r.props.push({ k: 'leaves', mesh: new THREE.Object3D(), at: inAt, air: 0.3, lit }); lit(lightAt(r, inAt, null, 0.3));
    }
    const M4 = new THREE.Matrix4(), Q0 = new THREE.Quaternion(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3();
    function speckAt(S_, x, y, z, sc) { const i = S_.at % S_.n; M4.compose(V1.set(x, y, z), Q0, V2.set(sc * (0.7 + Math.random() * 0.6), 1, sc * (0.7 + Math.random() * 0.6))); S_.m.setMatrixAt(i, M4); S_.at++; S_.m.count = Math.min(S_.n, S_.at); S_.m.instanceMatrix.needsUpdate = true; }
    function dropAt(pos, vx, vy, vz) { if (!kit) leafKit(); const m = new THREE.Mesh(kit.drop, kit.mats.drop[0]); m.userData.air = true; m.scale.setScalar(0.6); m.position.copy(pos); r.root.add(m); leaves.push({ m, kind: 'drop', v: new THREE.Vector3(vx, vy, vz), ph: 0, fly: true, age: 0, loose: true }); }
    const nearWin = (x, z) => Math.hypot(x - winAt.x, -z - winAt.y);                                               // how far a spot on the floor is from the window, in metres
    function leafIn(kind, eff) {
      if (!kit) leafKit(); if (!tops) topsStart();
      const twig = kind === 'spring' && eff >= 26 && Math.random() < 0.22, ms = kit.mats[twig ? 'twig' : kind], geo = twig ? kit.twig : kind === 'snow' ? kit.flake : kind === 'drop' ? kit.drop : kit.forms[Math.floor(Math.random() * 3)];
      const m = new THREE.Mesh(geo, ms[Math.floor(Math.random() * ms.length)]), sc = kind === 'snow' || kind === 'drop' || twig ? 1 : kind === 'spring' ? 0.5 + Math.random() * 0.25 : 0.8 + Math.random() * 0.55; m.scale.setScalar(sc); m.userData.air = true;
      const along = W.t + (Math.random() - 0.5) * (W.w - 0.2), z = S[4] + 0.08 + Math.random() * (W.travel || 0.6) * 0.9, p0 = W.normal[0] ? Y([S[1] - 0.12, along, z]) : Y([along, S[3] - 0.12, z]); m.position.copy(p0); r.root.add(m);
      const push = (kind === 'drop' ? 0.12 + eff / 7 : 1.2 + eff / 9) * (0.6 + Math.random() * 0.8);
      leaves.push({ m, kind, twig, v: new THREE.Vector3(NX * push, kind === 'drop' ? -2.8 : 0.25 + Math.random() * 0.5, NZ * push), ph: Math.random() * 6.3, fly: true, age: 0 });
    }
    function leavesStep(dt, a, inView) {
      if (topsJob) topsJob.next();
      const kind = seasonNow(), eff = reach(a, winAt.x, winAt.y) * st.open, sn = snowNow(), need = kind === 'autumn' ? 12 : kind === 'spring' ? 20 : kind === 'snow' ? 1.5 : 1e9, count = k => leaves.reduce((n, l) => n + (l.kind === k ? 1 : 0), 0);
      if (kind && inView && eff >= need && count(kind) < (kind === 'snow' ? 6 + 34 * sn : LEAFMAX[kind])) { leafDue -= dt; if (leafDue <= 0) { leafIn(kind, eff); leafDue = (kind === 'spring' ? 1.6 : kind === 'snow' ? 0.11 / (0.15 + sn) : 0.28) / Math.min(2.4, (eff - need + 4) / 8) * (0.5 + Math.random()); } }
      if (kind === 'snow' && st.open > 0.3) { st.snowIn = Math.min(1, st.snowIn + dt * (0.004 + 0.02 * sn) * (0.4 + Math.min(1, eff / 14))); if (kit) kit.dust.t0 = performance.now();
        if (kit && tops && !topsJob && inView) { st.lay = (st.lay || 0) + dt * (4 + 26 * sn) * (0.4 + Math.min(1, eff / 14)); while (st.lay >= 1) { st.lay--; const d = 0.1 + Math.pow(Math.random(), 1.8) * 1.3, al = (Math.random() - 0.5) * (W.w + d), px = NX ? winAt.x + NX * d : W.t + al, pz = NX ? -(W.t + al) : -(winAt.y - NZ * d), h = hAt(px, pz); if (h < 1.7) speckAt(kit.dust, px, h + 0.003 + Math.random() * 0.004, pz, 0.3 + Math.random() * 0.5); } } }
      const wet = wetNow(); if (wet > 0 && inView && st.open > 0.3 && count('drop') < LEAFMAX.drop) { dropDue -= dt; if (dropDue <= 0) { leafIn('drop', eff); dropDue = 1 / (wet * (5 + 28 * a.into * Math.min(1, a.mph / 14))); } }
      let moving = false;
      for (let i = leaves.length - 1; i >= 0; i--) { const l = leaves[i], p = l.m.position; if (!l.fly) { if (l.kind === 'snow') { l.age += dt; if (l.age > 2.5) { r.root.remove(l.m); leaves.splice(i, 1); } else moving = true; } continue; }
        const step = inView ? dt : 3; l.age += step; moving = true;
        if (l.kind === 'drop') { p.x += l.v.x * step; p.z += l.v.z * step; p.y += l.v.y * step; if (l.loose) l.v.y -= 6 * step; const h = hAt(p.x, p.z); if (p.y <= h + 0.02 || l.age > 2) { if (!l.loose) st.wet = Math.min(1, st.wet + 0.01 * (0.5 + wet)); if (l.age <= 2 && tops && !topsJob) speckAt(kit.splat, p.x, h + 0.004, p.z, 0.5 + Math.random() * 1.3); r.root.remove(l.m); leaves.splice(i, 1); } continue; }
        l.v.x *= Math.pow(0.3, step); l.v.z *= Math.pow(0.3, step); l.v.y = Math.max(-0.75, l.v.y - 1.6 * step); const ox = p.x, oz = p.z;
        p.x += (l.v.x + Math.sin(l.age * 5 + l.ph) * 0.25) * step; p.z += (l.v.z + Math.cos(l.age * 4.3 + l.ph) * 0.25) * step; p.y += l.v.y * step; l.m.rotation.set(l.age * 5 + l.ph, l.age * 3.1, l.age * 4.2);
        p.x = Math.max(-r.RX + 0.15, Math.min(r.RX - 0.1, p.x)); p.z = Math.max(-r.RZ + 0.15, Math.min(r.RZ - 0.15, p.z));
        if (hAt(p.x, p.z) > p.y + 0.04) { p.x = ox; p.z = oz; l.v.x = l.v.z = 0; }                                        // up against the side of something: down it goes, where it is
        const g = hAt(p.x, p.z); if (p.y <= g + 0.012) { p.y = g + 0.006 + Math.random() * 0.005; l.m.rotation.set(0, Math.random() * 6.3, l.twig ? 0 : (Math.random() - 0.5) * 0.3); l.fly = false; l.age = 0;
          if (l.kind === 'snow' && nearWin(p.x, p.z) < 1.7 && tops && !topsJob) { speckAt(kit.dust, p.x, g + 0.003 + Math.min(0.02, kit.dust.at * 0.00008), p.z, 0.3 + Math.random() * 0.5); r.root.remove(l.m); leaves.splice(i, 1); }
          else if (l.kind !== 'snow' && inView && st.clock > (au.rustle || 0)) { au.rustle = st.clock + 0.22; burst(0.1 + Math.random() * 0.08, 'highpass', 2600, 0, 0.03, q => Math.pow(1 - q, 2)); } } }
      return moving;
    }
    /* the weather at the window (Marie, 1 Jan: "if you open a window and it's raining, there should be water coming in... rain should spatter against the window. Both being noise and a visual").
       Rain or snow falling outside the glass (two sheets of streaks that slide, slanted by the wind), drops on the panes that gather and run (a small picture redrawn about twelve times a second),
       rain blown in when the sash is up (drops, and a wet patch that grows on the floor), lightning with its thunder after it, and the sound of all of it. Only while the window is in view;
       the sounds keep on while you are in the room and stop when you leave, look at another tab, or have been gone three minutes. */
    let glass = null, sheet = null, patch = null, gdt = 0, busyGlass = 0;
    const winBox = new THREE.Box3().setFromPoints([Y([S[0], S[2], S[4]]), Y([S[1], S[3], S[5]])]).expandByScalar(0.25);
    function glassMake() {
      let gx = null; sash.forEach(m => { m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox; gx = NX ? (b.min.x + b.max.x) / 2 : (b.min.z + b.max.z) / 2; });
      const c = document.createElement('canvas'); c.width = 160; c.height = 232; const g = c.getContext('2d'), tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const mat = new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, side: THREE.DoubleSide });
      const quad = (z0, z1) => { const a0 = W.t - W.w / 2, a1 = W.t + W.w / 2, pt = (al, z) => NX ? [gx, z, -al] : [al, z, gx], v = zz => (zz - S[4]) / (S[5] - S[4]), geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.Float32BufferAttribute([...pt(a0, z0), ...pt(a1, z0), ...pt(a1, z1), ...pt(a0, z1)], 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(NX > 0 || NZ < 0 ? [1, v(z0), 0, v(z0), 0, v(z1), 1, v(z1)] : [0, v(z0), 1, v(z0), 1, v(z1), 0, v(z1)], 2)); geo.setIndex([0, 1, 2, 0, 2, 3]);
        const m = new THREE.Mesh(geo, mat); m.userData.air = true; m.renderOrder = 3; r.root.add(m); r.disposables.push(geo); return m; };
      glass = { c, g, tx, mat, lo: quad(S[4], mid), hi: quad(mid, S[5]), drops: [] }; glass.lo.position.set(NX * 0.024, 0, NZ * 0.024); r.disposables.push(tx, mat); slide();
    }
    function glassStep(dt, a, wet) {
      const G = glass, g = G.g, Wc = 160, Hc = 232; g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,' + Math.min(0.6, dt * 0.45).toFixed(3) + ')'; g.fillRect(0, 0, Wc, Hc); g.globalCompositeOperation = 'source-over';
      if (wet <= 0 && busyGlass <= 0) { g.clearRect(0, 0, Wc, Hc); G.drops.length = 0; }
      let n = wet * (5 + 70 * a.into * Math.min(1, a.mph / 16)) * dt; n = Math.floor(n) + (Math.random() < n % 1 ? 1 : 0);
      const dot = (x, y, d) => { g.fillStyle = 'rgba(10,16,24,.5)'; g.beginPath(); g.ellipse(x, y, d * 0.85, d * 1.1, 0, 0, 6.3); g.fill(); g.fillStyle = 'rgba(216,228,240,.72)'; g.beginPath(); g.ellipse(x, y + d * 0.3, d * 0.62, d * 0.7, 0, 0, 6.3); g.fill(); if (d > 1.3) { g.fillStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(x - d * 0.28, y - d * 0.35, d * 0.2, 0, 6.3); g.fill(); } };
      while (n-- > 0) { const x = Math.random() * Wc, y = Math.random() * Hc, d = 0.7 + Math.random() * Math.random() * 2.4; dot(x, y, d); if (d > 1.9 && G.drops.length < 30) G.drops.push({ x, y, d, v: 0 }); }
      for (let i = G.drops.length - 1; i >= 0; i--) { const d = G.drops[i]; d.v = Math.min(130, d.v + (20 + Math.random() * 110) * dt); d.y += d.v * dt; const px = d.x, py = d.y - d.v * dt; d.x += (Math.random() - 0.5) * 0.9 - a.side * Math.min(1, a.mph / 30) * 6 * dt; g.strokeStyle = 'rgba(205,218,232,.4)'; g.lineWidth = d.d * 0.45; g.beginPath(); g.moveTo(px, py); g.lineTo(d.x, d.y); g.stroke(); dot(d.x, d.y, d.d * 0.8); if (d.y > Hc + 4) G.drops.splice(i, 1); }
      G.mat.color.setScalar(0.28 + 0.72 * Math.min(1, day.level * 1.4)); G.tx.needsUpdate = true; busyGlass = wet > 0 ? 7 : busyGlass - dt;
    }
    function sheetMake(kind) {
      if (sheet) { r.root.remove(sheet.g); }
      const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d');
      if (kind === 'snow') for (let i = 0; i < 44; i++) { const x = Math.random() * 128, y = Math.random() * 256, d = 1.2 + Math.random() * 2.3; g.fillStyle = 'rgba(96,108,126,.55)'; g.beginPath(); g.arc(x, y, d + 0.9, 0, 6.3); g.fill(); g.fillStyle = 'rgba(246,248,252,' + (0.7 + Math.random() * 0.3).toFixed(2) + ')'; g.beginPath(); g.arc(x, y, d, 0, 6.3); g.fill(); }
      else for (let i = 0; i < 50; i++) { const x = Math.random() * 128, y = Math.random() * 256, l = 16 + Math.random() * 34; g.strokeStyle = 'rgba(222,230,240,' + (0.3 + Math.random() * 0.4).toFixed(2) + ')'; g.lineWidth = 0.7 + Math.random() * 0.5; [0, -256].forEach(o => { g.beginPath(); g.moveTo(x, y + o); g.lineTo(x, y + l + o); g.stroke(); }); }
      const grp = new THREE.Group(), out = d => NX ? Y([NX < 0 ? S[1] + d : S[0] - d, W.t, mid]) : Y([W.t, W.normal[1] < 0 ? S[3] + d : S[2] - d, mid]); grp.position.copy(out(0));
      const layers = [[0.35, 3.4, 3.4, 2.4, 1.7], [2.6, 10, 7, 7, 3.6]].map(([d, w, h, ru, rv]) => { const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(ru, rv); tx.colorSpace = THREE.SRGBColorSpace;
        const geo = new THREE.PlaneGeometry(w, h), mat = new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, side: THREE.DoubleSide, opacity: 0 }), m = new THREE.Mesh(geo, mat); if (NX) m.rotation.y = Math.PI / 2; m.position.copy(out(d)).sub(grp.position); m.userData.air = true; grp.add(m); r.disposables.push(tx, geo, mat); return { m, tx }; });
      r.root.add(grp); sheet = { g: grp, kind, layers, t: 0 };
    }
    function patchMake() {
      if (!kit) leafKit();
      const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 3, 32, 32, 31); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(0.6, 'rgba(0,0,0,.75)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
      const c2 = document.createElement('canvas'); c2.width = c2.height = 128; const g2 = c2.getContext('2d'); let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;      // standing water: a few pools run together, a bright edge toward the window
      g2.fillStyle = 'rgba(255,255,255,.55)'; for (let i = 0; i < 16; i++) { g2.beginPath(); g2.ellipse(64 + (rnd() - 0.5) * 70, 64 + (rnd() - 0.5) * 52, 9 + rnd() * 20, 6 + rnd() * 13, rnd() * 3, 0, 6.3); g2.fill(); }
      g2.globalCompositeOperation = 'source-atop'; const sh = g2.createLinearGradient(0, 20, 0, 108); sh.addColorStop(0, 'rgba(255,255,255,.95)'); sh.addColorStop(0.35, 'rgba(255,255,255,.25)'); sh.addColorStop(1, 'rgba(255,255,255,.5)'); g2.fillStyle = sh; g2.fillRect(0, 0, 128, 128);
      const flat = (w, d) => { const geo = new THREE.PlaneGeometry(w, d); geo.rotateX(-Math.PI / 2); if (NX) geo.rotateY(NX < 0 ? -Math.PI / 2 : Math.PI / 2); r.disposables.push(geo); return geo; };
      const tx = new THREE.CanvasTexture(c), tx2 = new THREE.CanvasTexture(c2), mat = new THREE.MeshBasicMaterial({ map: tx, color: 0x000000, transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), m = new THREE.Mesh(W.seat ? flat(W.seat[1], W.seat[2]) : flat(1.5, 1.0), mat); m.userData.air = true;
      const mat2 = new THREE.MeshBasicMaterial({ map: tx2, transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 }), pool = new THREE.Mesh(flat(1.2, 0.8), mat2); pool.userData.air = true; mat2.userData.t = [0.5, 0.56, 0.64];
      const at = Y([winAt.x + (W.normal[0] || 0) * 0.6, winAt.y + (W.normal[1] || 0) * 0.6, 0]); let low = 9; for (let i = -2; i <= 2; i++) for (let j = -1; j <= 1; j++) low = Math.min(low, hAt(at.x + (NX ? j * 0.2 : i * 0.25), at.z + (NX ? i * 0.25 : j * 0.2)));
      m.position.set(at.x, (low > 1 ? 0 : low) + 0.006, at.z); pool.position.copy(m.position); pool.position.y += 0.002; r.root.add(m, pool); r.disposables.push(tx, tx2, mat, mat2); if (W.seat) m.position.copy(Y([winAt.x + (W.normal[0] || 0) * W.seat[0], winAt.y + (W.normal[1] || 0) * W.seat[0], W.seat[3]])); patch = m; patch.pool = pool;                 // `seat` (how far in, how wide, how deep, how high): under this window there is a cushion, which soaks up what the boards would have let stand
      const lit = l => mat2.color.setRGB(...mat2.userData.t.map((t, i) => Math.min(1, t * (l[i] + day.tint[i] * day.level * 0.8)))); r.props.push({ k: 'pool', mesh: new THREE.Object3D(), at: [winAt.x + (W.normal[0] || 0) * 0.6, winAt.y + (W.normal[1] || 0) * 0.6, 0.1], air: 0.4, lit }); lit(lightAt(r, [winAt.x, winAt.y, 0.1], null, 0.4));
    }
    function patchStep(dt, rainingIn) {
      if (!rainingIn) st.wet = Math.max(0, st.wet - dt * 0.003); if (st.wet > 0.02 && !patch && tops && !topsJob) patchMake();
      if (patch) { patch.material.opacity = 0.62 * Math.min(1, st.wet * 1.6); const k = Math.max(0, (st.wet - 0.22) / 0.78); patch.pool.material.opacity = 0.75 * Math.min(1, k * 1.5); patch.pool.scale.setScalar(0.45 + 0.75 * k); patch.pool.visible = k > 0 && !W.seat; }
      if (kit) kit.splat.m.material.opacity = 0.42 * Math.min(1, st.wet * 3);
      if (st.wet > 0.3 && !toldWet) { toldWet = true; say('It is raining in. That carpet is older than your grandmother, and drier, until now.', 'The window'); }
    }
    /* snow lying on the sill: outside by how much lies in Boston (the feed's snow depth) and more while it falls; inside, on the sill and on whatever is near, only while the sash is up,
       and it melts when the window is shut (the room is warm). */
    let drift = null;
    function driftMake() {
      if (!kit) leafKit(); let gx = NX ? (NX < 0 ? S[1] - 0.12 : S[0] + 0.12) : (NZ > 0 ? -S[3] + 0.12 : -S[2] - 0.12); if (sash) sash.forEach(m => { m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox; gx = NX ? (b.min.x + b.max.x) / 2 : (b.min.z + b.max.z) / 2; });
      const heap = off => { const geo = new THREE.CylinderGeometry(0.06, 0.06, W.w - 0.04, 12, 6, false, 0, Math.PI), P = geo.attributes.position; for (let i = 0; i < P.count; i++) P.setX(i, P.getX(i) * (0.8 + 0.3 * Math.sin(P.getY(i) * 9 + off) + 0.12 * Math.sin(P.getY(i) * 31)));
        geo.rotateZ(Math.PI / 2); geo.rotateX(-Math.PI / 2); if (NX) geo.rotateY(Math.PI / 2); const m = new THREE.Mesh(geo, off ? kit.white : new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); m.userData.air = true; m.visible = false; r.root.add(m); r.disposables.push(geo); if (!off) r.disposables.push(m.material); return m; };
      const put = (m, d) => { if (NX) m.position.set(gx - NX * d, S[4], -W.t); else m.position.set(W.t, S[4], gx - NZ * d); };
      drift = { out: heap(0), in: heap(2) }; put(drift.out, 0.075); put(drift.in, -0.085); draw();
    }
    function driftStep(dt, snow) {
      const sn = snowNow(), deep = lying(); if (!drift) { if (!(snow || deep > 0.005 || st.snowIn > 0)) return; driftMake(); }
      if (snow) st.snowOut = Math.min(1, (st.snowOut || 0) + dt * 0.01 * (0.3 + sn)); const ho = Math.min(1.6, deep * 4 + (st.snowOut || 0) * 0.7 + (snow ? 0.25 : 0)), hi = st.snowIn * 0.8;
      drift.out.material.color.setRGB(...day.tint.map(c => Math.min(1, 0.1 + (0.45 + 0.55 * c) * Math.min(1, day.level * 1.5)))); drift.out.visible = ho > 0.03; drift.out.scale.set(1, Math.max(0.05, ho), 1); drift.in.visible = hi > 0.03; drift.in.scale.set(1, Math.max(0.05, hi), 1);
      if (kit && !(snow && st.open > 0.3)) { const D = kit.dust, gone = Math.floor((performance.now() - (D.t0 || performance.now())) / 90); if (gone > 0) { D.t0 = (D.t0 || performance.now()) + gone * 90; D.m.count = Math.max(0, D.m.count - gone); if (!D.m.count) D.at = 0; st.snowIn = Math.max(0, st.snowIn - gone * 0.004); } }
    }
    function weatherStep(dt, a, wet, snow) {
      const kind = snow ? 'snow' : 'rain'; if ((wet > 0 || snow) && (!sheet || sheet.kind !== kind)) sheetMake(kind);
      if (sheet) { const on = sheet.kind === 'snow' ? (snow ? 0.35 + 0.65 * snowNow() : 0) : wet, lightness = 0.1 + 0.9 * Math.min(1, day.level * 1.3); sheet.t += dt;
        sheet.layers.forEach((L, i) => { L.tx.offset.y = (L.tx.offset.y + (sheet.kind === 'snow' ? 0.14 + 0.16 * snowNow() : 2.5) * (i ? 0.62 : 1) * dt) % 1; if (sheet.kind === 'snow') L.tx.offset.x = Math.sin(sheet.t * (0.5 + i * 0.2)) * 0.03; L.m.material.opacity = on * (sheet.kind === 'snow' ? (i ? 0.8 : 1) : (i ? 0.42 : 0.55)); L.m.material.color.setScalar(lightness); L.m.visible = on > 0; });
        sheet.g.rotation[NX ? 'x' : 'z'] = (NX ? -W.normal[0] : W.normal[1]) * a.side * Math.min(0.55, a.mph / 45) * (sheet.kind === 'snow' ? 1.3 : 1); }
      if (wet > 0 && !glass && sash) glassMake();
      if (glass) { gdt += dt; if (gdt > 0.08) { glassStep(gdt, a, wet); gdt = 0; } }
    }
    /* The sounds are REAL RECORDINGS (2 Jan; Marie, of the ones worked out by the page: first "a vacuum", then "a rain stick or instruments... this needs to sound like rain and wind"). She downloaded
       them; tools/weather_clips.py cuts them into loops, all levelled alike. Each is fetched when its weather first wants it, and let go when you leave. CLOSE DROPS LEAD (`sill`, on the sill; `glass`, on the
       pane; `driven`, thrown at the glass by wind) and the downpour in the street lies quietly behind, because by itself a downpour is an even roar. Wind: `gust`, small gusts, from about 7 mph; `howl` comes in
       from 24. Thunder by how far off it was. Loudest to quietest: thunder, drops, wind (a gale's gusts may top the rain). Loudness is root mean square, 1 is full, as a phone's speaker gives it. */
    const au = { chk: 0, flap: 0, v: {} }; let bus = null; let st_meter = null;
    const AC = () => { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } }, live_ = () => !calm && !still && ac && ac.state === 'running';
    const out = () => { if (!bus) { bus = ac.createDynamicsCompressor(); bus.threshold.value = -9; bus.knee.value = 6; bus.ratio.value = 10; bus.attack.value = 0.004; bus.release.value = 0.2; bus.connect(ac.destination); } return bus; };
    const rmsOf = d => { let s = 0; for (let i = 0; i < d.length; i++) s += d[i] * d[i]; return Math.sqrt(s / d.length) || 1; };
    const hiss = (dur, shape) => { const n = Math.ceil(ac.sampleRate * dur), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (shape ? shape(i / n) : 1); return b; };
    const clips = {}, fetched = k => { if (clips[k]) return clips[k].b; const c = clips[k] = { b: null }; fetch('assets/house3d/weather/' + k + '.mp3?v=1').then(x => { if (!x.ok) throw 0; return x.arrayBuffer(); }).then(x => new Promise((ok, no) => ac.decodeAudioData(x, ok, no))).then(b => { c.b = b; if (R === r) voices(); }).catch(() => {}); return null; };
    const LOOP = { street: 24, sill: 22, glass: 20, driven: 9, gust: 34, howl: 44 }, LEVEL = 0.1;             // seconds round; every loop is this loud as it lies in its file
    function voice(k, loud, freq, slow) {                                    // one going sound at a loudness; fetched and begun when first wanted (somewhere in its middle, so no two visits begin alike), let go when it falls silent
      let v = au.v[k]; if (loud < 0.0004) { if (v) { au.v[k] = null; try { v.g.gain.setTargetAtTime(0, ac.currentTime, 0.4); v.s.stop(ac.currentTime + 2.4); } catch (e) {} } return; }
      if (!v) { const b = fetched(k); if (!b) return; const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; s.loop = true; s.loopStart = 0.25; s.loopEnd = 0.25 + LOOP[k]; f.type = 'lowpass'; f.frequency.value = freq || 14000; f.Q.value = 0.4; g.gain.value = 0; s.connect(f); f.connect(g); g.connect(out()); s.start(0, 0.25 + Math.random() * LOOP[k]); v = au.v[k] = { s, f, g }; }
      v.g.gain.setTargetAtTime(loud / LEVEL, ac.currentTime, slow || 0.4); if (freq) v.f.frequency.setTargetAtTime(freq, ac.currentTime, slow || 0.4);
    }
    function shot(k, vol, at = 0, from = 0, dur = 0, freq = 0) { if (!live_()) return; const b = fetched(k); if (!b) return; try { const t = ac.currentTime + at, s = ac.createBufferSource(), g = ac.createGain(), f = ac.createBiquadFilter(); s.buffer = b; f.type = 'lowpass'; f.frequency.value = freq || 15000; f.Q.value = 0.4; g.gain.value = vol; s.connect(f); f.connect(g); g.connect(out()); if (dur) s.start(t, from, dur); else s.start(t); } catch (e) {} }
    function burst(dur, type, f0, f1, vol, shape, at = 0) { if (!live_()) return; try { const t = ac.currentTime + at, s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = hiss(dur, shape); f.type = type; f.frequency.setValueAtTime(f0, t); if (f1) f.frequency.exponentialRampToValueAtTime(f1, t + dur); g.gain.value = vol; s.connect(f); f.connect(g); g.connect(out()); s.start(t); } catch (e) {} }
    const ping = (f0, f1, dur, vol) => { if (!live_()) return; try { const t = ac.currentTime, o = ac.createOscillator(), g = ac.createGain(); o.type = 'sine'; o.frequency.setValueAtTime(f0, t); o.frequency.linearRampToValueAtTime(f1, t + dur); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g); g.connect(out()); o.start(t); o.stop(t + dur + 0.02); } catch (e) {} };
    const severe = (wet, mph) => Math.max(0, Math.min(1, Math.max((mph - 32) / 13, (wet - 0.85) / 0.15 * Math.min(1, mph / 22), stormy() ? 0.2 + 0.8 * Math.min(1, mph / 38) : 0))), hold = (wet, mph, open) => open + (1 - open) * (0.3 + 0.7 * severe(wet, mph));      // what the shut sash lets by: a third of it on an ordinary wet day, all of the old amount in a severe storm
    const CRASH = ['near', 'strike1', 'strike2', 'strike3'], pace = () => { const v = severe(wetNow(), air().mph); return v * v * v; }; let lastCrash = '';      // pace: 0 in ordinary weather, 1 in the worst storms; everything is held down by it (Marie, 2 Jan: "dampened down a bit more, both open and closed. Except for the worst storms")
    const thunder = (near, at) => { let k = near > 0.33 ? 'mid' : 'far'; if (near > 0.6) { const C = CRASH.filter(c => c !== lastCrash && clips[c] && clips[c].b); k = lastCrash = C.length ? pick('crash', C) : 'near'; } const o = st.open, a = air(); shot(k, (0.38 + 0.62 * near) * (0.65 + 0.35 * pace()) * (o + (1 - o) * (0.3 + 0.3 * severe(wetNow(), a.mph))), at, 0, 0, 15000 * o + (1 - o) * (650 + 750 * near)); };      // the loudest thing there is
    const flap = k => { const n = Math.floor(Math.random() * 6); shot('cloth', 0.06 + 0.24 * k, 0, 0.02 + n, 0.74, 5000); };       // velvet, cracked by the wind: one of six
    const gustNow = mph => { const t = performance.now() / 1000, g = 0.5 + 0.5 * Math.sin(t / 2.3) * Math.sin(t / 5.3 + 1) + 0.3 * Math.sin(t / 0.9 + 2), lull = Math.max(0, Math.min(0.6, (mph - 22) / 20)); return Math.max(lull, Math.max(0, Math.min(1, (g - 0.45) / 0.6))); };   // 0 between gusts (until the wind is stiff), 1 at a gust's height
    const LOUD = (wet, mph, open, dir, env, into) => { const k = Math.max(0, Math.min(1.1, (mph - 7) / 38)), h = Math.max(0, Math.min(1.1, (mph - 24) / 21)), thrown = wet * into * Math.min(1, mph / 20), w = (0.25 + 0.75 * open) * dir;
      return { sill: 0.021 * Math.pow(wet, 0.8) * (0.14 + 0.86 * open), glass: 0.0125 * Math.pow(wet, 0.6) * (1 - 0.45 * open), driven: 0.0145 * thrown * (1 - 0.3 * open), street: 0.0065 * wet * (0.12 + 0.88 * open), gust: 0.017 * Math.pow(k, 1.2) * (0.35 + 0.65 * env) * w, howl: 0.021 * Math.pow(h, 1.1) * (0.45 + 0.55 * env) * w }; };
    function voices() {
      const gone = R !== r || document.hidden || performance.now() > idleAt || !live_(); if (!ac) return; const a = air(), env = gustNow(a.mph), L = gone ? {} : LOUD(wetNow(), a.mph, st.open, Math.max(0.5, a.into, 0.7 * a.cross), env, a.into), shut = 1 - st.open;
      const h = hold(wetNow(), a.mph, st.open), dull = (bright, shutAt) => st.open * bright + shut * (shutAt + 700 * severe(wetNow(), a.mph)); const all = 0.55 + 0.45 * pace(); for (const k in L) L[k] *= all * (k === 'gust' || k === 'howl' ? Math.max(h, 1.3 - 0.3 * st.open) : h);      // (wind has less to lose: it was faint already)
      try { voice('sill', L.sill || 0, dull(12000, 700)); voice('glass', L.glass || 0, dull(12000, 1300)); voice('driven', L.driven || 0, dull(11000, 1000)); voice('street', L.street || 0, dull(9000, 600)); voice('gust', L.gust || 0, dull(6000, 600), 0.9); voice('howl', L.howl || 0, dull(7000, 900), 0.9); if (!gone && stormy()) CRASH.concat('mid', 'far').forEach(fetched); if (!gone && st.open > 0 && a.mph >= 20) fetched('cloth'); } catch (e) {}
      const any = Object.values(au.v).some(Boolean) || (!gone && a.mph > 7 && (st.open > 0 || a.mph > 12)); if (any && !au.chk) au.chk = setInterval(voices, 500); else if (!any && au.chk) { clearInterval(au.chk); au.chk = 0; }
      st.loud = gone ? {} : L;
    }
    st_meter = () => { if (!bus) return null; if (!au.an) { au.an = ac.createAnalyser(); au.an.fftSize = 32768; bus.connect(au.an); } const d = new Float32Array(au.an.fftSize); au.an.getFloatTimeDomainData(d); let pk = 0; for (let i = 0; i < d.length; i++) pk = Math.max(pk, Math.abs(d[i])); return { rms: +rmsOf(d).toFixed(4), peak: +pk.toFixed(3) }; };
    const hushAll = () => { if (R !== r) Object.keys(clips).forEach(k => delete clips[k]); Object.keys(au.v).forEach(k => { const v = au.v[k]; if (v) { au.v[k] = null; try { v.g.gain.setTargetAtTime(0, ac.currentTime, 0.1); v.s.stop(ac.currentTime + 0.6); } catch (e) {} } }); };
    // lightning: one strike lights the sky, the street and the room together, twice in half a second and no more, and the thunder comes after by how far off it was
    if (!document.getElementById('pb-storm-css')) { const s = document.createElement('style'); s.id = 'pb-storm-css'; s.textContent = '#pb-sky.pb-storm .pk-flash.on{animation:none}#pb-sky.pb-storm .pk-flash.pb-strike{animation:pkfl .7s}'; document.head.appendChild(s); }
    $('pb-sky').classList.add('pb-storm'); let stormT = 0;
    /* the bolt itself, on the nearer strikes (Marie, 2 Jan): a forked one behind the roofs across the way, a new shape every time, drawn as one strip of light with a soft edge. It stands where
       whoever is looking would see it through the window, the houses in front hide its foot, and it pulses with the same light as the room. */
    let bolt = null;
    function boltMake(near) {
      boltGone(); looked(); const SGN = -(W.normal[0] || 0), far = (r.spec.rise || 0) > 6 ? 33 : 26; if (!SGN || !fr.intersectsBox(winBox)) return; const px = SGN * (r.RX + far), c = camera.position, wy = W.t + (Math.random() - 0.5) * W.w * 0.7, k = (px - c.x) / (S[SGN > 0 ? 1 : 0] - c.x), y0 = -c.z + (wy + c.z) * k, tall = (S[5] - 0.1 - c.y) * k + c.y;
      const P = [], C = [], I = [], lean = (Math.random() - 0.5) * 5, top = Math.max(tall, 9) + 5, foot = -1, jag = (a, b, am) => { let L = [a, b]; for (let n = 0; n < 6; n++) { const o = []; for (let i = 0; i + 1 < L.length; i++) { const [y, z] = L[i], [v, w] = L[i + 1]; o.push(L[i], [(y + v) / 2 + (Math.random() - 0.5) * am, (z + w) / 2 + (Math.random() - 0.5) * am * 0.35]); } o.push(L[L.length - 1]); L = o; am *= 0.54; } return L; };
      const strip = (L, w0, w1, lit) => { const b = P.length / 3; L.forEach(([y, z], i) => { const [ya, za] = L[Math.max(0, i - 1)], [yb, zb] = L[Math.min(L.length - 1, i + 1)], d = Math.hypot(yb - ya, zb - za) || 1, sy = (zb - za) / d, sz = -(yb - ya) / d, f = i / (L.length - 1), w = w0 + (w1 - w0) * f, al = lit * (1 - 0.55 * f * (w1 < w0 * 0.5 ? 1 : 0));
          [[-7, 0], [-2, 0.16], [-1, 1], [1, 1], [2, 0.16], [7, 0]].forEach(([m, a]) => { P.push(px, z + sz * w * m, -(y + sy * w * m)); C.push(0.86, 0.9, 1, a * al); }); if (i) for (let j = 0; j < 5; j++) { const q = b + (i - 1) * 6 + j; I.push(q, q + 1, q + 6, q + 1, q + 7, q + 6); } }); };
      const W0 = 0.035 + 0.05 * near, main = jag([y0 - lean, top], [y0 + lean, foot], 5.5); strip(main, W0, W0 * 0.8, 1); const forks = 2 + Math.floor(Math.random() * 3); let sd = Math.random() < 0.5 ? -1 : 1;
      for (let n = 0; n < forks; n++) { const at = main[Math.floor(main.length * (0.15 + 0.5 * (n + Math.random()) / forks))], len = 3 + Math.random() * 6, br = jag(at, [at[0] + sd * len * (0.55 + Math.random() * 0.5), at[1] - len], 2.2); strip(br, W0 * 0.55, W0 * 0.12, 0.85); if (Math.random() < 0.6) { const a2 = br[Math.floor(br.length * 0.45)]; strip(jag(a2, [a2[0] - sd * len * 0.3, a2[1] - len * 0.5], 1), W0 * 0.35, W0 * 0.08, 0.7); } sd = -sd; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); m.frustumCulled = false; m.userData.air = true; scene.add(m); bolt = m; st.bolts = (st.bolts || 0) + 1; st.boltAt = [+y0.toFixed(1), main.length, forks];
    }
    const boltGone = () => { if (!bolt) return; scene.remove(bolt); bolt.geometry.dispose(); bolt.material.dispose(); bolt = null; };
    function strike(near = Math.random()) {
      if (R !== r || calm || still) return; document.querySelectorAll('#pb-sky .pk-flash').forEach(el => { el.classList.remove('pb-strike'); void el.offsetWidth; el.classList.add('pb-strike'); }); if (near > 0.45) boltMake(near);
      [[0, 1], [70, 0.2], [150, 0.75], [330, 0.3], [560, 0]].forEach(([ms, k]) => setTimeout(() => { if (R !== r) { boltGone(); return; } if (bolt) { if (k) bolt.material.opacity = Math.min(1, k * 1.15); else boltGone(); } daylight(); if (k) { day.level = Math.max(day.level, (0.3 + 0.7 * near) * k); day.tint = [0.8, 0.86, 1]; } r.weights(); draw(); }, ms));
      const wait = 0.25 + (1 - near) * 4.5; thunder(near, wait); st.struck = (st.struck || 0) + 1;
      if (near > 0.7) setTimeout(() => { if (R === r && live_()) chirp(); }, wait * 1000 + 900);
    }
    function stormArm() { clearTimeout(stormT); stormT = 0; if (!stormy() || calm || still) return; stormT = setTimeout(() => { stormT = 0; if (R !== r) return; if (!document.hidden && performance.now() < idleAt) strike(); stormArm(); }, 7000 + Math.random() * 16000); }
    /* a browser plays nothing until the visitor has really tapped: a phone counts the finger LIFTING, not landing (the first version listened for the landing, once, so nothing was heard until the window was
       opened; Marie, 2 Jan). Any tap or key anywhere will do, and it keeps listening until the sound is running; if they have tapped before, in the last room, it begins as they come in. */
    const TAPS_ = ['pointerup', 'click', 'keydown'], deaf = () => TAPS_.forEach(t => removeEventListener(t, firstTap, true));
    function firstTap() { if (R !== r) { deaf(); return; } if (calm || still || !(wetNow() > 0 || stormy() || st.open > 0 || air().mph >= 8)) return; const a = AC(); if (!a) return; const on = () => { if (R !== r || a.state !== 'running') return; deaf(); voices(); }; if (a.state === 'running') on(); else a.resume().then(on, () => {}); }
    TAPS_.forEach(t => addEventListener(t, firstTap, true)); if (ac || (navigator.userActivation && navigator.userActivation.hasBeenActive)) setTimeout(firstTap, 400);
    { const t0 = r.tick; r.tick = () => { if (t0) t0(); if (!stormT) stormArm(); voices(); st.wake(); }; }
    function riffle(f, e, k, t) {
      const L = f.leaf, i = L.k, g = 0.5 + 0.5 * Math.sin(t * 1.3 - i * 0.5) * Math.sin(t * 0.47 + 1), up = Math.max(0, Math.min(1, 2.6 * k * g - 0.14 - 0.16 * i)), th = Math.max(0, 2.75 * up * up * (3 - 2 * up) + 0.35 * Math.min(1, k * 2.5) * (0.5 + 0.5 * Math.sin(t * (8 + i) + i * 1.7)) * (1 - up)); L.th = th; f.m.visible = e > 3 && th > 0.02; if (!f.m.visible) return;
      const P = f.m.geometry.attributes.position, A = P.array, N = 12, X = [0], Z = [0]; for (let n = 1; n <= N; n++) { const s = (n - 0.5) / N, an = Math.min(2.95, th * (0.42 + 0.58 * s) + 0.22 * k * s * Math.sin(t * 13 - 5 * s + i)); X.push(X[n - 1] + Math.cos(an) / N); Z.push(Z[n - 1] + Math.max(-0.1, Math.sin(an)) / N); }
      const flat = Math.max(0, 1 - th / 1.2); for (let j = 0; j < A.length; j += 3) { const s = L.at[j] * N, n = Math.min(N - 1, Math.max(0, Math.floor(s))), q = s - n, x = L.lo + L.w * (X[n] + (X[n + 1] - X[n]) * q), z = L.w * (Z[n] + (Z[n + 1] - Z[n]) * q), h = L.low + (L.at[j + 2] - L.low) * flat + 0.02 * (1 - flat) + 0.0012 * (i + 1) + z; A[j] = L.out.x * x + L.side.x * L.at[j + 1]; A[j + 1] = h; A[j + 2] = L.out.z * x + L.side.z * L.at[j + 1]; } P.needsUpdate = true;
    }
    function thingsStep(dt, t, a) {
      things.forEach(T => { const e = reach(a, T.at.x, T.at.y) * st.open, k = Math.min(1, e / 45), nx = W.normal[0] || 0, nz = -(W.normal[1] || 0);
        if (T.kind === 'rock') { const th = (T.max || 0.08) * (0.35 * k + Math.pow(k, 1.3) * Math.sin(t * (2.2 + 3 * k) + 1)); T.g.rotation.set(nz * th, 0, -nx * th); if (e >= 16 && t - (T.sq || 0) > 2.2 + Math.random() * 2) { T.sq = t; ping(1700 + Math.random() * 500, 1300, 0.11, 0.006 + 0.01 * k); } }
        else if (T.kind === 'tap') {                                       // hangs against something (a picture on its nail, the chain on the case): a gust lifts it off and it falls back, and in enough wind is heard to
          const p = t * (T.hz || 4) + T.at.y * 7, am = Math.max(0, Math.min(1, (e - 7) / 26)) * (0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * 0.9 + T.at.y * 3) * Math.sin(t * 0.37), 0.8)), th = (T.max || 0.05) * am * Math.max(0, Math.sin(p)); T.g.rotation.set(-nz * th, 0, nx * th);
          const beat = Math.floor((p + Math.PI) / (2 * Math.PI)); if (beat !== T.beat) { if (T.beat != null && e >= (T.heard || 12) && am > 0.12) { T.knocks = (T.knocks || 0) + 1; if (T.metal) { ping(2500 + Math.random() * 500, 2200, 0.09, 0.004 + 0.008 * am); setTimeout(() => ping(3100 + Math.random() * 400, 2900, 0.06, 0.003 + 0.005 * am), 45 + Math.random() * 40); } else burst(0.05, 'lowpass', 520, 190, 0.05 + 0.1 * am, q => Math.pow(1 - q, 3)); } T.beat = beat; } }
        else if (T.kind === 'flutter') {                                   // a sheet of paper held at its foot (the page in the typewriter)
          T.soft.forEach(f => { const P = f.m.geometry.attributes.position, A = P.array, B = f.base, z0 = T.from - T.pivot[2], sp = T.tall || 0.18; for (let i = 0; i < B.length; i += 3) { const h = Math.max(0, (B[i + 1] - z0) / sp), u = nx ? B[i] : B[i + 2], d = (T.max || 0.03) * k * Math.pow(h, 1.5) * (Math.sin(t * (7 + 5 * k) - h * 2.6 + u * 14) + 0.45 * Math.sin(t * 15.3 + u * 30)); A[i] = B[i] + (nx ? 0 : d); A[i + 2] = B[i + 2] + (nx ? d : 0); } P.needsUpdate = true; }); }
        else if (T.kind === 'riffle') T.soft.forEach(f => riffle(f, e, k, t));
        else if (T.kind === 'swing') { const th = (T.max || 0.08) * k * (0.45 + Math.sin(t * (T.hz || 3.2)) * (0.6 + 0.4 * Math.sin(t * 0.7))); T.g.rotation.set(-nz * th, 0, nx * th); }
        else if (T.kind === 'bird') {
          T.s += ((e > 2.5 ? Math.min(1, e / 12) : 0) - T.s) * Math.min(1, dt * 3); const was = T.down, rw = wetNow() * st.open;
          T.wet = Math.max(0, Math.min(1, (T.wet || 0) + dt * (rw > 0.4 && e >= 5 ? 0.07 * rw : -0.015))); let shake = 0;
          if (T.wet > 0.35 && !T.down) { if (t > (T.shakeAt || 0)) { T.shakeAt = t + 5 + Math.random() * 7; T.shook = t; if (Math.random() < 0.5) chirp(); const wp = T.g.getWorldPosition(new THREE.Vector3()); for (let n = 0; n < 6; n++) dropAt(wp, (Math.random() - 0.5) * 1.6, 0.6 + Math.random() * 0.8, (Math.random() - 0.5) * 1.6);
              if (!T.toldWet && T.wet > 0.6) { T.toldWet = true; say('Caruso is soaked, and he will sulk about it until Thursday.', 'Caruso'); } }
            const sh = t - (T.shook || -9); if (sh < 0.55) shake = Math.sin(sh * 46) * 0.55 * (1 - sh / 0.55); }
          if (!T.down && e >= 24) { T.down = 1; T.since = 0; chirp(); setTimeout(chirp, 260); } else if (T.down) { T.since = e < 17 ? T.since + dt : 0; if (T.since > 1.6) { T.down = 0; chirp(); } }
          T.fall = (T.fall || 0) + ((T.down ? 1 : 0) - (T.fall || 0)) * Math.min(1, dt * (T.down ? 9 : 4)); const f = T.fall, fl = (1 + 0.16 * T.s + 0.03 * T.s * Math.sin(t * 7) + 0.1 * f) * (1 - 0.09 * (T.wet || 0)) * (1 + 0.12 * Math.abs(shake)), hop = !T.down && e > 9 ? Math.max(0, Math.sin(t * 6.5)) * 0.006 * Math.min(1, e / 20) : 0;
          T.g.scale.setScalar(fl); T.g.position.set(T.home.x + nx * (T.lee || 0.05) * f + (e > 9 && !T.down ? Math.sin(t * 2.3) * 0.006 : 0) * (nx ? 0 : 1), T.home.y - (T.drop || 0.08) * f + hop, T.home.z + nz * (T.lee || 0.05) * f + (e > 9 && !T.down ? Math.sin(t * 2.3) * 0.006 : 0) * (nx ? 1 : 0)); T.g.rotation.set(0, f * 0.6 + shake, f * 1.1 * (nx || 1));
        } });
      if (W.fire && fireAt && r.flames.length) { const e = reach(a, fireAt.at[0], fireAt.at[1]) * st.open, k = Math.min(1, e / 34), lit = r.on.fire > 0 && !r.banked;
        r.flames.forEach((m, i) => { m.rotation.z = -(W.normal[0] || 0) * k * (0.5 + 0.18 * Math.sin(t * 9 + i)); m.scale.set(1 + 0.25 * k, 1 - 0.4 * k + 0.22 * k * Math.sin(t * 11 + i * 2), 1); });
        r.draught = 1 - 0.6 * k * (0.5 + 0.5 * Math.sin(t * 13) * Math.sin(t * 5.1));
        if (lit && e >= 24) { fireStiff += dt; if (fireStiff > 9) { fireStiff = 0; bank(r, true); burst(0.5, 'lowpass', 520, 140, 0.4, q => Math.sin(Math.PI * q)); if (!told) { told = true; say('There goes the fire. Shut the window and I may forgive you.', 'The fire'); } } } else fireStiff = Math.max(0, fireStiff - dt); }
      const gl = r.info.lights.L_gas0; if (gl && r.on.gas > 0) { const k = Math.min(1, reach(a, gl.at[0], gl.at[1]) * st.open / 40); r.gasd = 1 - 0.4 * k * (0.5 + 0.5 * Math.sin(t * 17) * Math.sin(t * 6.3)); if (k > 0.02 && !r.timer) r.weights(); }
    }
    const still_ = () => { things.forEach(T => { if (T.kind === 'bird') { T.g.position.copy(T.home); T.g.scale.setScalar(1); T.s = 0; T.down = 0; T.fall = 0; T.wet = 0; } T.g.rotation.set(0, 0, 0); T.beat = null; T.soft.forEach(f => { if (f.leaf) f.m.visible = false; else { f.m.geometry.attributes.position.array.set(f.base); f.m.geometry.attributes.position.needsUpdate = true; } }); }); r.flames.forEach(m => { m.rotation.z = 0; m.scale.set(1, 1, 1); }); r.draught = 1; if (r.gasd != null && r.gasd !== 1) { r.gasd = 1; r.weights(); } };
    things.forEach(T => { T.home = T.g.position.clone(); T.box3 = new THREE.Box3().setFromObject(T.g).expandByScalar(0.3); });
    const st = r.wind = { open: 0, to: 0, raf: 0, t: 0, clock: 0, last: 0, posed: false, wet: 0, snowIn: 0, snowOut: 0, strike, things: things.map(T => [T.k, T.n]), parts: { sash: sash ? sash.length : 0, curtains: curtains.length, tris: curtains.reduce((a, c) => a + c.base.length / 9, 0) } };
    const fr = new THREE.Frustum(), m4 = new THREE.Matrix4(), looked = () => { camera.updateMatrixWorld(); fr.setFromProjectionMatrix(m4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); }, winSeen = () => { looked(); return fr.intersectsBox(winBox); }, seen = () => { looked(); return curtains.some(c => fr.intersectsBox(c.box)); }, seenAny = () => { looked(); return curtains.some(c => fr.intersectsBox(c.box)) || things.some(T => fr.intersectsBox(T.box3)) || (W.fire && fireAt && fr.containsPoint(Y(fireAt.at))); };
    const air = () => { const w = wxNow || {}, mph = Math.max(0, +w.wind_speed_10m || 0), from = w.wind_direction_10m == null ? 270 : +w.wind_direction_10m, a = (from - (W.heading || 0)) * Math.PI / 180, into = Math.max(0, Math.cos(a)), cross = Math.abs(Math.sin(a));
      return { mph, from, into, cross, side: Math.sin(a), amp: (W.cloth || 1) * 1.5 * (1 - Math.exp(-Math.pow(mph / 24, 1.4))) * Math.max(0.14, into, 0.4 * cross) }; };
    st.air = air;
    function pose(t, A, a) {
      const om = 1.1 + a.mph / 9, gust = 0.55 + 0.45 * (0.5 + 0.5 * Math.sin(0.31 * t) * Math.sin(0.73 * t + 1) + 0.25 * Math.sin(1.9 * t + 4)), Ag = A * Math.max(0.2, gust), nx = W.normal[0] || 0, nz = -(W.normal[1] || 0);
      curtains.forEach(c => { const P = c.m.geometry.attributes.position, arr = P.array, B = c.base, span = Math.max(0.1, c.top - c.bot), ph = om * t + c.ph;
        for (let i = 0; i < B.length; i += 3) { const x = B[i], y = B[i + 1], z = B[i + 2], h = Math.min(1, Math.max(0, (c.top - y) / span)), w = h * Math.sqrt(h) * 1.0, u = nx ? z : x;
          let dn = Ag * w * (a.into * (0.6 + 0.4 * Math.sin(ph - 2.5 * h)) + (1 - a.into) * 0.5 * Math.sin(ph * 1.3 - 3 * h + u * 4)) + Ag * 0.12 * w * Math.sin(ph * 2.7 + u * 14 - h * 6); if (dn < -0.05 * w) dn = -0.05 * w;
          if (W.held) { const q = (y - W.held[0]) / (W.held[1] - W.held[0]), f = q > 0 && q < 1 ? Math.pow(Math.sin(Math.PI * Math.pow(q, 0.8)), 1.4) : 0, v = 0.34 * Ag * f * (a.into * (0.62 + 0.38 * Math.sin(ph - 3 * q)) + (1 - a.into) * 0.5 * (1 + Math.sin(ph * 1.3 + u * 4)) * 0.6) + 0.02 * Ag * f * Math.sin(ph * 2.7 + u * 14 - q * 6);   // tied back (`held`: the tie's height, the swag's foot): only the cloth between them bellies out
            arr[i] = x + nx * Math.max(0, v); arr[i + 1] = y; arr[i + 2] = z + nz * Math.max(0, v); continue; }
          const du = Ag * 0.28 * w * Math.sin(ph * 0.8 + h * 2 + c.ph), up = Math.min(0.5 * Math.abs(dn), 0.35 * span * h) * h;
          arr[i] = x + nx * dn + (nx ? 0 : du); arr[i + 1] = y + up; arr[i + 2] = z + nz * dn + (nx ? du : 0); }
        P.needsUpdate = true; }); st.posed = A > 0;
    }
    const rest = () => { curtains.forEach(c => { c.m.geometry.attributes.position.array.set(c.base); c.m.geometry.attributes.position.needsUpdate = true; }); st.posed = false; };
    const slide = () => { const e = st.open * st.open * (3 - 2 * st.open); (sash || []).forEach(m => { m.position.y = (W.travel || 0.6) * e; }); if (glass) glass.lo.position.y = (W.travel || 0.6) * e; if (r.sun && r.sun.slid && r.sun.k > 0.003 && !r.spec.sun.all) sunSet(r); };
    function tick(now) {
      st.raf = 0; if (R !== r || document.hidden) return; const dt = st.t ? Math.min(0.06, (now - st.t) / 1000) : 0.016; st.t = now; let go = false;
      if (st.open !== st.to) { st.open = calm || still ? st.to : Math.max(0, Math.min(1, st.open + Math.sign(st.to - st.open) * dt / 0.9)); slide(); go = st.open !== st.to; draw(); }
      const a = air(), A = a.amp * st.open, live = !calm && !still;
      const cur = A > 0.003 && live && seen(), any = st.open > 0 && live && (cur || seenAny());
      if (any) { st.clock += dt; if (now - st.last > 30) { st.last = now; if (cur) pose(st.clock, A, a); thingsStep(Math.min(0.1, dt * 2), st.clock, a); draw(); } go = true; st.live = true;
        if (cur && a.mph >= 22 && st.clock > au.flap) { au.flap = st.clock + 0.7 + Math.random() * 1.6; flap(Math.min(1, a.mph / 50)); } }
      else if (st.posed && A <= 0.003) { rest(); draw(); }
      const wv = live && winSeen(), wet = wetNow(), snow = seasonNow() === 'snow';
      if (st.open > 0 && live && leavesStep(dt, a, wv)) { draw(); go = go || wv; }
      if (wv && (wet > 0 || snow || busyGlass > 0 || (sheet && sheet.layers[0].m.visible))) { weatherStep(dt, a, wet, snow); draw(); go = go || wet > 0 || snow || busyGlass > 0; }
      if (st.wet > 0 || patch) patchStep(dt, wet > 0 && st.open > 0.3);
      if (wv && (snow || drift || lying() > 0.005 || st.snowIn > 0)) { driftStep(dt, snow); if (st.snowIn > 0 && !(snow && st.open > 0.3)) { draw(); go = true; } }
      if (now - (au.at || 0) > 900) { au.at = now; voices(); }
      if (st.open === 0 && st.to === 0 && st.live) { st.live = false; still_(); draw(); }
      if (go) st.raf = requestAnimationFrame(tick); else st.t = 0;
    }
    st.wake = () => { if (!st.raf && (st.open !== st.to || ((st.open > 0 || wetNow() > 0 || busyGlass > 0 || seasonNow() === 'snow' || (!drift && lying() > 0.005) || st.snowIn > 0) && !calm && !still))) st.raf = requestAnimationFrame(tick); };
    st.hush = () => { clearTimeout(stormT); stormT = 0; clearInterval(au.chk); au.chk = 0; hushAll(); boltGone(); $('pb-sky').classList.remove('pb-storm'); deaf(); };
    const BEAU = a => a.mph < 1 ? 'Not a breath out there.' : a.mph < 8 ? 'A light breeze. The curtains will hardly trouble themselves.' : a.mph < 19 ? 'A fair breeze. It will air the place.' : a.mph < 32 ? 'That is a stiff wind. Hold on to anything you are fond of.' : 'A gale. I shall give it one minute, for the drama.';
    st.set = open => { st.to = open ? 1 : 0; st.wake(); if (calm || still) { st.open = st.to; slide(); if (!st.to) rest(); else pose(0.8, air().amp, air()); draw(); } };
    st.toggle = () => { const open = !st.to; AC(); st.set(open); setTimeout(voices, 150); say(open ? 'Up goes the sash. ' + BEAU(air()) + (wetNow() > 0 ? ' And it is raining, you know.' : '') : 'Down again. The street can stay outside.', r.SAY.window && r.SAY.window[0]); };
    if (r.SAY.window && sash) { const was = r.SAY.window; r.SAY.window = [was[0], st.toggle, was[2], was[3]]; }
    st.state = () => ({ open: +st.open.toFixed(2), moving: st.posed && seen(), seen: seen(), clock: +st.clock.toFixed(2), ...st.parts, things: st.things, leaves: leaves.length, flying: leaves.filter(l => l.fly).length, season: seasonNow(), rain: wetNow(), rainIn: +st.wet.toFixed(2), glass: glass ? glass.drops.length : -1, sheet: sheet ? sheet.kind : '', patch: patch ? +patch.material.opacity.toFixed(2) : -1, struck: st.struck || 0, bolts: st.bolts || 0, sunSash: r.sun && r.sun.slid && r.sun.slid.length ? +r.sun.slid[0][0].matrixWorld.elements[13].toFixed(2) : null, bolt: bolt ? st.boltAt : null, knocks: things.reduce((n, T) => n + (T.knocks || 0), 0), leafs: things.flatMap(T => T.soft.filter(f => f.leaf).map(f => +f.leaf.th.toFixed(2))), storm: stormy(), tops: tops ? (topsJob ? 'reading' : 'read') : '', sound: Object.keys(au.v).filter(k => au.v[k]), meter: st_meter ? st_meter() : null, loud: st.loud || {}, snow: snowNow(), snowIn: +st.snowIn.toFixed(2), dust: kit ? kit.dust.m.count : 0, splats: kit ? kit.splat.m.count : 0, drift: drift ? [+drift.out.scale.y.toFixed(2), +drift.in.scale.y.toFixed(2)] : null, birdWet: +((things.find(T => T.kind === 'bird') || {}).wet || 0).toFixed(2), gas: r.gasd == null ? 1 : +r.gasd.toFixed(2), bird: (things.find(T => T.kind === 'bird') || {}).down, banked: r.banked, draught: r.draught == null ? 1 : +r.draught.toFixed(2), air: air() });
    if (q.get('window') === 'open') st.set(true);
  }
  /* a window that opens keeps what Petunia always said about it: the lower half opens and shuts, the upper half is the view (2 Jan) */
  function windowView(r, was) {
    const o = r.boxes.find(b => b.id === 'window'), mid = r.spec.wind.mid; if (!was || !o || r.SAY.window === was) return; r.SAY.window = [was[0] + '. Tap to open or shut it', ...r.SAY.window.slice(1)];
    const b = [...$('pb-list').children].find(x => x.dataset.k === 'window'); if (b) b.textContent = r.SAY.window[0]; if (o.box.max.y < mid + 0.2) return;
    const up = o.box.clone(); up.min.y = mid + 0.02; o.box.max.y = mid; r.SAY.windowview = ['The view from the window', ...was.slice(1)]; const v = { k: 'windowview', id: 'windowview', box: up }; r.boxes.push(v); listed(r, v);
  }
  /* into the next room by a dissolve: the last picture of this room stays up while the next is fetched, then fades off the new one */
  let ghostEl = null;
  function softTo(d) {
    if (busy && !softTo.mid) return; busy = true; softTo.mid = false;
    if (!ghostEl) { ghostEl = document.createElement('canvas'); ghostEl.id = 'pb-ghost'; ghostEl.setAttribute('aria-hidden', 'true'); ghostEl.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;z-index:5;pointer-events:none;opacity:0'; stage.parentNode.insertBefore(ghostEl, stage.nextSibling); }
    const g = ghostEl, cv = renderer.domElement; place(); renderer.render(scene, camera); g.width = cv.width; g.height = cv.height; g.getContext('2d').drawImage(cv, 0, 0); g.style.transition = 'none'; g.style.opacity = '1';
    const next = house.rooms[d.to]; if (!next || !letIn(d.to)) { location.href = 'index.html?room=' + ((next || {}).page || d.page || 'hall'); return; }
    const going = enter(d.to, d.at); $('pb-wait').hidden = true;
    going.then(r => { busy = false; $('pb-wait').hidden = true; requestAnimationFrame(() => requestAnimationFrame(() => { g.style.transition = calm ? 'none' : 'opacity .9s ease'; g.style.opacity = '0'; })); if (r.climb) r.climb.begin(); },
      e => { busy = false; g.style.opacity = '0'; say('That way wouldn’t open. ' + String(e && e.message || e).slice(0, 120)); });
  }
  const softDoor = d => d && d.to && letIn(d.to) && (house.rooms[d.to].soft || (R && R.spec.soft));
  const viaOf = d => d && d.via && (window.__pbOpen || q.get('stairs') === '1') && letIn(d.via.to) ? { ...d, ...d.via } : d;      // a door that leads by way of the stairs, once they are tried (the test copy, or ?stairs=1)
  /* flat pictures of the rooms next door, hung where their walls are (`cards: true` in house.json; the list is cards.json beside the room, made by tools/house_cards.js) */
  async function cards(r, room, D, V) {
    let list = []; try { list = await fetch(D + 'cards.json' + V).then(x => x.json()); } catch (e) { return; }
    const texs = {}; await Promise.all([...new Set(list.map(c => c.img))].map(f => new THREE.TextureLoader().loadAsync(D + f + V).then(t => { t.colorSpace = THREE.SRGBColorSpace; texs[f] = t; r.disposables.push(t); }, () => {})));
    list.forEach(c => { if (!texs[c.img]) return; const q4 = c.quad.map(Y), [u0, v0, u1, v1] = c.uv || [0, 0, 1, 1], g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(q4.flatMap(p => [p.x, p.y, p.z]), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([u0, v0, u1, v0, u1, v1, u0, v1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
      const m = new THREE.MeshBasicMaterial({ map: texs[c.img], toneMapped: false, side: THREE.DoubleSide }), o = new THREE.Mesh(g, m); o.name = 'card'; room.add(o); r.disposables.push(g, m); });
  }
  function arrival(r, key) {
    const st = key && r.spec.arrive && r.spec.arrive[key]; if (st) return typeof st === 'string' ? r.info.stands[st] : st;
    return r.info.stands[r.spec.first || 'door'] || { at: r.info.stand, look: r.info.look, fov: r.info.fov };
  }
  function unloadRoom() {
    const r = R; if (!r) return; R = null; HOUSEHOLD.hush(); if (r.wind && r.wind.hush) r.wind.hush(); r.walk = r.turn = null; clearInterval(r.timer); clearInterval(r.steamer); (r.timers || []).forEach(clearTimeout);
    scene.remove(r.root); if (r.mirror) { scene.remove(r.mirror); r.mirror.getRenderTarget().dispose(); r.mirror.material.dispose(); r.mirror.geometry.dispose(); }
    r.outside.forEach(o => { scene.remove(o); o.geometry.dispose(); o.material.dispose(); }); (r.grown || []).forEach(o => { scene.remove(o); o.geometry.dispose(); o.material.dispose(); }); r.flames.forEach(m => { scene.remove(m); m.geometry.dispose(); m.material.dispose(); });
    r.props.forEach(p => scene.remove(p.mesh)); r.panels.forEach(p => p.el.remove()); r.disposables.forEach(d => { try { d.dispose(); } catch (e) {} });
    if (r.sun && r.sun.rt) { r.sun.rt.dispose(); r.sun.scene.clear(); } if (r.envRT) r.envRT.dispose(); if (r.cubeRT) r.cubeRT.dispose(); if (r.nearRT) r.nearRT.dispose(); if (r.nzTex) r.nzTex.dispose(); if (r.pm) r.pm.dispose();
    $('pb-list').textContent = ''; $('pb-lamps').textContent = ''; r.disposed = true;
  }

  /* ---------- outside a window: the street, and the real sky behind everything (the parlor's, kept as it was) ---------- */
  function street(r) {
    const info = r.info, rise = r.spec.rise || 0, wt = info.win[0], SG = info.winwall === 'right' ? 1 : -1, WX = info.size[0] / 2, XB = far => SG * (WX + far);   // SG: which side wall the window is in; XB: how far out past it; rise: how far this floor stands above the street's
    const brickTex = (() => {
      const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let rr = 0; rr < 32; rr++) for (let b = 0; b < 9; b++) { const v = 150 + rnd() * 90 | 0; g.fillStyle = `rgb(${v},${v - 8 - rnd() * 14 | 0},${v - 14 - rnd() * 16 | 0})`; g.fillRect(b * 32 - (rr % 2) * 16, rr * 8, 31, 7); }
      g.globalAlpha = 0.5; g.fillStyle = '#8a857c'; for (let rr = 0; rr < 32; rr++) g.fillRect(0, rr * 8 + 7, 256, 1);
      const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; r.disposables.push(t); return t; })();
    const paneTex = (() => {
      const c = document.createElement('canvas'); c.width = 64; c.height = 112; const g = c.getContext('2d'), l = g.createRadialGradient(32, 66, 4, 32, 60, 62); l.addColorStop(0, '#fff'); l.addColorStop(1, '#8a8a8a'); g.fillStyle = l; g.fillRect(0, 0, 64, 112);
      g.fillStyle = 'rgba(60,50,45,.55)'; g.fillRect(0, 0, 64, 26); [0, 1].forEach(rr => { g.beginPath(); g.moveTo(rr * 64, 0); g.lineTo(rr ? 44 : 20, 0); g.quadraticCurveTo(rr ? 48 : 16, 60, rr ? 57 : 7, 112); g.lineTo(rr * 64, 112); g.fill(); });
      g.fillStyle = '#17120f'; g.fillRect(0, 0, 64, 4); g.fillRect(0, 108, 64, 4); g.fillRect(0, 0, 4, 112); g.fillRect(60, 0, 4, 112); g.fillRect(0, 54, 64, 5); g.fillRect(30.5, 0, 3, 112);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; r.disposables.push(t); return t; })();
    let turnBy = 0; const UP = new THREE.Vector3(0, 1, 0);                    // a room with a window in its far wall as well (`front` in room.json: the astrology room's) has the street go round the corner
    const out = (geo, col, k, at, self, brick) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial(brick ? { map: brick === true ? brickTex : brick } : {})); m.userData = { col, k, self }; m.position.copy(Y([at[0], at[1], at[2] - rise])); m.position.applyAxisAngle(UP, turnBy); m.rotation.y = turnBy; r.outside.push(m); scene.add(m); return m; };
    const scenery = () => {
    [[-11, 6.5, 6.6], [-4.2, 6, 5.6], [2.6, 7, 7.0], [10, 7, 6.0]].forEach(([y, w, h], i) => {
      const front = new THREE.BoxGeometry(6, h, w - 0.08), uv = front.attributes.uv; for (let n = 0; n < uv.count; n++) uv.setXY(n, uv.getX(n) * w * 0.55, uv.getY(n) * h * 0.55);
      out(front, [[0.5, 0.26, 0.2], [0.42, 0.3, 0.25], [0.52, 0.3, 0.21], [0.4, 0.26, 0.23]][i], 0.62, [XB(21), y, h / 2 - 1.3], false, true);
      out(new THREE.BoxGeometry(6.4, 0.5, w + 0.1), [0.07, 0.075, 0.09], 0.9, [XB(21), y, h - 1.05]);
      out(new THREE.BoxGeometry(0.7, 1.5, 0.9), [0.3, 0.16, 0.12], 0.5, [XB(21.5), y + (i % 2 ? 1.6 : -1.9), h - 0.2], false, true);
      for (let f = 0; f < 2; f++) for (let c = -1; c <= 1; c++) {
        const litNow = (i * 7 + f * 3 + c + 5) % 4 === 0, win = out(new THREE.PlaneGeometry(0.85, 1.5), litNow ? [0.62, 0.34, 0.12] : [0.05, 0.055, 0.075], 0.5, [XB(17.98), y + c * 1.9, 0.9 + f * 2.5], litNow, paneTex);
        out(new THREE.BoxGeometry(0.12, 0.14, 1.05), [0.5, 0.48, 0.44], 0.6, [XB(17.95), y + c * 1.9, 0.08 + f * 2.5]);
        win.rotation.y = turnBy - SG * Math.PI / 2; if (litNow) r.lits.push(win); }
    });
    const paved = (w, l, sc, col, at) => { const g = new THREE.BoxGeometry(w, 0.3, l), uv = g.attributes.uv; for (let n = 0; n < uv.count; n++) uv.setXY(n, uv.getX(n) * w * sc, uv.getY(n) * l * sc); out(g, col, 0.55, at, false, true); };
    paved(9, 60, 0.5, [0.27, 0.26, 0.27], [XB(9), 0, -1.55]); paved(4.6, 60, 0.28, [0.42, 0.33, 0.28], [XB(2.3), 0, -1.42]); paved(4.6, 60, 0.28, [0.42, 0.33, 0.28], [XB(15.8), 0, -1.42]);
    if (rise > 6) {                                                       // from high up you look over the first roofs at the ones behind
      let sd = 5; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let row = 0; row < 3; row++) for (let y = -20; y < 20;) { const w = 4 + rnd() * 4, h = 5.2 + rnd() * 2.6 + row * 0.5, dim = 0.62 - row * 0.12; out(new THREE.BoxGeometry(5, h, w - 0.15), [[0.36, 0.2, 0.16], [0.3, 0.22, 0.19], [0.4, 0.24, 0.18]][Math.floor(rnd() * 3)], dim, [XB(26.6 + row * 3.8), y + w / 2, h / 2 - 1.3]); out(new THREE.BoxGeometry(5.2, 0.3, w), [0.075, 0.08, 0.095], 0.9, [XB(26.6 + row * 3.8), y + w / 2, h - 1.2]);
        if (rnd() < 0.7) out(new THREE.BoxGeometry(0.6, 1.3, 0.7), [0.26, 0.15, 0.12], 0.5, [XB(25.4 + row * 3.8), y + w * rnd(), h - 0.5]); y += w; }
    }
    const back = out(new THREE.PlaneGeometry(90, 60), [1, 1, 1], 5, [XB(40), 0, 12]); back.rotation.y = turnBy - SG * Math.PI / 2; return back; };
    /* a room with glass on more than one side and a garden round it (`garden` in house.json: the glasshouse, 1 Jan 2027). Its shapes are tools/garden_build.py's: no light
       is baked in them but how much open sky each point sees. The day colours that, the real sun falls on what faces it, and snow lies on what faces up when Boston has snow. */
    const garden = () => {
      const G = { lit: [], u: { day: { value: new THREE.Vector3() }, sun: { value: new THREE.Vector3() }, L: r.sun ? r.sun.L : { value: new THREE.Vector3(0, 1, 0) }, snow: { value: 0 }, turf: { value: new THREE.Vector3(1, 1, 1) } } }; r.garden = G;
      const dir = 'assets/garden/', gv = '?v=' + (r.spec.garden.v || 1), ld = new THREE.TextureLoader(), pic = {}; ['brick', 'grass', 'flags'].forEach(n => { const t = ld.load(dir + n + '.webp' + gv, () => draw()); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; pic[n] = t; r.disposables.push(t); });
      const VS = 'attribute vec4 paint; varying vec4 vC; varying vec3 vN; varying vec2 vUv; varying vec3 vP; void main() { vC = vec4( paint.rgb * paint.rgb, paint.a ); vN = normalize( normal ); vUv = uv; vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }';
      const FS = (tiled, kind) => `varying vec4 vC; varying vec3 vN; varying vec2 vUv; varying vec3 vP; uniform sampler2D map; uniform vec3 day, sun, L, turf; uniform float snow;
        void main() { vec3 n = normalize( vN ), c = vC.rgb; ${tiled ? 'c *= texture2D( map, vUv ).rgb;' : ''} ${kind === 'grass' ? 'c *= turf;' : ''}
          float up = ${kind === 'leaf' ? 'smoothstep( 0.55, 0.95, n.y ) * 0.55' : 'smoothstep( 0.45, 0.8, n.y )'} * snow * smoothstep( 0.1, 0.45, vC.a ); c = mix( c, vec3( 0.78, 0.82, 0.88 ), up );
          float s = ${kind === 'leaf' ? '0.25 + 0.75 * max( dot( n, L ), 0.0 )' : 'max( dot( n, L ), 0.0 )'};
          gl_FragColor = vec4( c * ( day * vC.a + sun * s * smoothstep( 0.15, 0.5, vC.a ) ), 1.0 );
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`;
      const put = async (name, seasonal) => {
        const buf = await new Response((await fetch(dir + name + '.bin' + gv)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); if (r.disposed) return;
        const hl = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))); let o = 4 + hl;
        head.forEach(h => {
          const p16 = new Int16Array(buf, o, h.n * 4), nn = new Int8Array(buf, o + h.n * 8, h.n * 4), cc = new Uint8Array(buf, o + h.n * 12, h.n * 4); o += h.n * 16; let uv = null; if (h.tiled) { uv = new Int16Array(buf, o, h.n * 2); o += h.n * 4; }
          const ix = h.n < 65536 ? new Uint16Array(buf, o, h.i) : new Uint32Array(buf, o, h.i); o += ix.byteLength; o += (4 - o % 4) % 4;
          const P = new Float32Array(h.n * 3), N = new Int8Array(h.n * 4); for (let i = 0; i < h.n; i++) { P[i * 3] = p16[i * 4] / 800; P[i * 3 + 1] = p16[i * 4 + 2] / 800; P[i * 3 + 2] = -p16[i * 4 + 1] / 800; N[i * 4] = nn[i * 4]; N[i * 4 + 1] = nn[i * 4 + 2]; N[i * 4 + 2] = -nn[i * 4 + 1]; }
          const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('paint', new THREE.BufferAttribute(cc, 4, true)); if (uv) { const U = new Float32Array(h.n * 2); for (let i = 0; i < U.length; i++) U[i] = uv[i] / 800; g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); }
          g.setIndex(new THREE.BufferAttribute(ix, 1));
          let m; if (h.name === 'lit') { m = new THREE.MeshBasicMaterial({ color: 0 }); G.lit.push(m); }
          else m = new THREE.ShaderMaterial({ uniforms: { ...G.u, map: { value: pic[h.name] || null } }, vertexShader: VS, fragmentShader: FS(h.tiled, h.name), side: h.name === 'leaf' ? THREE.DoubleSide : THREE.FrontSide });
          const x = new THREE.Mesh(g, m); x.renderOrder = -1; scene.add(x); r.grown.push(x); });
        if (r.weights) shine(r); draw(); };
      r.grown = []; const se = q.get('season') || (window.PecSky && window.PecSky.season ? window.PecSky.season() : 'summer'), name = ['bare', 'spring', 'summer', 'autumn'].includes(se) ? se : 'bare', T_ = { bare: [0.34, 0.33, 0.17], spring: [0.3, 0.56, 0.13], summer: [0.26, 0.5, 0.12], autumn: [0.38, 0.44, 0.14] }[name]; G.u.turf.value.set(...T_);
      const quiet = e => { console.warn('the garden: ' + (e && e.message)); }; G.ready = Promise.all([put('base'), put(name)]).catch(quiet);
      G.weigh = () => { const gnd = q.get('season') || (window.PecSky && window.PecSky.groundNow ? window.PecSky.groundNow() : ''), k = day.level * 3 + 0.006, s = r.sun ? r.sun.k : 0; G.u.snow.value = gnd === 'snow' ? 1 : 0;
        G.u.day.value.set(...day.tint.map(c => c * k)); const C = r.sun ? r.sun.C.value : null; if (C && s > 0.003) G.u.sun.value.set(C.x, C.y, C.z).multiplyScalar(9 / SUNGAIN); else G.u.sun.value.set(0, 0, 0);
        const late = window.PecSky && day.level < 0.1 ? 1 : 0; G.lit.forEach(m => m.color.setRGB(...(late ? [0.62, 0.34, 0.12] : [0.05, 0.055, 0.075].map(c => c * (day.level + 0.02))))); };
      const back = out(new THREE.SphereGeometry(45, 24, 12), [1, 1, 1], 5, [0, 0, 0]); back.material.side = THREE.BackSide; return back; };
    const backdrop = r.spec.garden ? garden() : scenery(); backdrop.visible = false; r.backdrop = backdrop;
    ((r.spec.garden || r.spec.sun || {}).blocks || []).forEach(([x0, x1, y0, y1, z0, z1]) => { const b = out(new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0), [0, 0, 0], 0, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); b.visible = false; b.userData.block = true; });     // never drawn: what stands between the glass and the sun (the library’s: the house's own dining room, kitchen wing and bedrooms, by the plan)
    if (info.front) { turnBy = SG * Math.PI / 2; const had = r.outside.length, b2 = scenery(); r.outside.slice(had).forEach(o => { o.userData.second = true; }); backdrop.updateMatrixWorld();   // the second window's houses: never in the way of the sun at the first (sunSet)
      backdrop.attach(b2); }
    if (r.mirror) { const draw0 = r.mirror.onBeforeRender; r.mirror.onBeforeRender = function () { backdrop.visible = true; draw0.apply(this, arguments); backdrop.visible = false; }; }
    const RAD = Math.PI / 180, PW = 560, PH = 760, HF = 44, ALT = 26, head = r.info.heading || 0;   // heading: the compass bearing straight out of the window (north by default)
    if (window.PecSky) (r.spec.garden ? [-160, -120, -80, -40, 0, 40, 80, 120, 160] : [-80, -40, 0, 40, 80].concat(info.front ? [-120 * SG, -160 * SG] : [])).map(o => [o, ALT, HF]).concat(r.spec.garden ? [[20, 74, 66], [-160, 74, 66]] : []).forEach(([off, ALT, HF]) => {
      const el = document.createElement('div'); el.style.width = PW + 'px'; el.style.height = PH + 'px'; $('pb-sky').appendChild(el);
      window.PecSky.paint(el, { flat: { az: (360 + head + off) % 360, alt: ALT, hfov: HF }, rect: [0, 0, PW, PH], moon: 18, star: 0.13 });
      const vec = (alt, az) => new THREE.Vector3(SG * Math.cos(az * RAD) * Math.cos(alt * RAD), Math.sin(alt * RAD), SG * Math.sin(az * RAD) * Math.cos(alt * RAD));
      const f = vec(ALT, off), rr = vec(0, off + 90), u = new THREE.Vector3().crossVectors(f, rr).negate(), sx = 1 / Math.tan(HF / 2 * RAD), sy = sx * PW / PH;
      if (u.y < 0) u.negate();
      r.panels.push({ el, dirs: [[0, 0], [PW, 0], [PW, PH], [0, PH]].map(([x, y]) => f.clone().addScaledVector(rr, (x / PW * 2 - 1) / sx).addScaledVector(u, (1 - y / PH * 2) / sy).normalize()) });
    });
    function solve(A, b) {
      const n = b.length; for (let i = 0; i < n; i++) { let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(A[k][i]) > Math.abs(A[p][i])) p = k; [A[i], A[p]] = [A[p], A[i]]; [b[i], b[p]] = [b[p], b[i]];
        for (let k = i + 1; k < n; k++) { const m = A[k][i] / A[i][i]; for (let j = i; j < n; j++) A[k][j] -= m * A[i][j]; b[k] -= m * b[i]; } }
      const x = new Array(n); for (let i = n - 1; i >= 0; i--) { let t = b[i]; for (let j = i + 1; j < n; j++) t -= A[i][j] * x[j]; x[i] = t / A[i][i]; } return x; }
    const fwd = new THREE.Vector3(), pt = new THREE.Vector3();
    r.skyPanels = function () {
      camera.updateMatrixWorld(); camera.getWorldDirection(fwd); const W = innerWidth, H = innerHeight;
      r.panels.forEach(p => {
        if (p.dirs.some(d => d.dot(fwd) < 0.015)) { p.el.style.visibility = 'hidden'; return; }
        const dst = p.dirs.map(d => { pt.copy(camera.position).addScaledVector(d, 200).project(camera); return [(pt.x + 1) / 2 * W, (1 - pt.y) / 2 * H]; });
        const src = [[0, 0], [PW, 0], [PW, PH], [0, PH]], A = [], b = [];
        src.forEach(([x, y], i) => { const [X, Yp] = dst[i]; A.push([x, y, 1, 0, 0, 0, -x * X, -y * X]); b.push(X); A.push([0, 0, 0, x, y, 1, -x * Yp, -y * Yp]); b.push(Yp); });
        const h = solve(A, b); if (!h.every(isFinite)) { p.el.style.visibility = 'hidden'; return; }
        p.el.style.visibility = 'visible'; p.el.style.transform = `matrix3d(${h[0]},${h[3]},0,${h[6]},${h[1]},${h[4]},0,${h[7]},0,0,1,0,${h[2]},${h[5]},0,1)`;
      });
    };
  }

  /* ---------- the fire: sheets of flame drawn from moving noise, with painted flames as the spare (the parlor's, kept as it was) ---------- */
  function fire(r) {
    const fp = Y(r.info.lights.L_fire.at), NZ = 256, nz = new Float32Array(NZ * NZ);
    (() => {
      let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let o = 0, cells = 8, amp = 0.5; o < 4; o++, cells *= 2, amp *= 0.5) {
        const g = Float32Array.from({ length: cells * cells }, rnd), st = NZ / cells;
        for (let y = 0; y < NZ; y++) for (let x = 0; x < NZ; x++) {
          const X = x / st, Yy = y / st, i = X | 0, j = Yy | 0, e = t => t * t * (3 - 2 * t), u = e(X - i), v = e(Yy - j), i1 = (i + 1) % cells, j1 = (j + 1) % cells;
          nz[y * NZ + x] += amp * ((g[j * cells + i] * (1 - u) + g[j * cells + i1] * u) * (1 - v) + (g[j1 * cells + i] * (1 - u) + g[j1 * cells + i1] * u) * v);
        }
      }
    })();
    const nzPx = new Uint8Array(NZ * NZ * 4); nz.forEach((v, i) => { nzPx[i * 4] = nzPx[i * 4 + 1] = nzPx[i * 4 + 2] = Math.min(255, v * 255); nzPx[i * 4 + 3] = 255; });
    const nzTex = new THREE.DataTexture(nzPx, NZ, NZ); nzTex.wrapS = nzTex.wrapT = THREE.RepeatWrapping; nzTex.magFilter = nzTex.minFilter = THREE.LinearFilter; nzTex.needsUpdate = true; r.nzTex = nzTex;
    const flameSrc = {
      transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false,
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `precision highp float; varying vec2 vUv; uniform sampler2D nz; uniform float t; uniform float seed; uniform float lit;
        float fbm(vec2 p){ return texture2D(nz, p * 0.125).r; }
        void main(){
          float x = (vUv.x - 0.5) * 2.0, y = clamp(vUv.y, 0.0, 1.0);
          float sway = (fbm(vec2(y * 1.5 + seed, t * 0.7)) - 0.5) * 0.55 * y;
          float q = fbm(vec2((x + sway) * 2.2 + seed * 3.0, y * 2.6 - t * 1.9));
          float q2 = fbm(vec2((x + sway) * 5.0 - seed, y * 5.0 - t * 3.1));
          float shape = 1.0 - abs(x + sway) * 1.25;
          float ht = clamp(shape * (0.5 + 0.8 * q) - y * (1.05 - 0.3 * q2), -1.0, 2.0);
          vec3 c = mix(vec3(0.8, 0.1, 0.02), vec3(1.0, 0.42, 0.05), smoothstep(0.0, 0.35, ht));
          c = mix(c, vec3(1.0, 0.8, 0.32), smoothstep(0.25, 0.7, ht));
          c = mix(c, vec3(1.0, 0.96, 0.78), smoothstep(0.65, 1.0, ht) * (1.0 - y));
          c = mix(c, vec3(0.3, 0.4, 1.0), (1.0 - smoothstep(0.0, 0.1, y)) * 0.3);
          float a = smoothstep(0.0, 0.3, ht) * lit * smoothstep(0.0, 0.05, y) * (0.78 + 0.22 * q2);
          gl_FragColor = vec4(clamp(c * 1.12, 0.0, 1.0), clamp(a, 0.0, 1.0));
        }` };
    // each sheet: how far across, how wide, how high, how turned (`flames` in house.json for a hearth of another size: a pot hangs over Celandine's)
    r.flames = q.get('flames') === '0' ? [] : (r.spec.flames || [[0, 0.66, 0.6, 0], [-0.14, 0.5, 0.5, 0.5], [0.15, 0.48, 0.46, -0.6], [0.02, 0.4, 0.4, 1.3]]).map(([x, w, hgt, ry], i) => {
      const g = new THREE.PlaneGeometry(w, hgt); g.translate(0, hgt / 2, 0);
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ ...flameSrc, uniforms: { nz: { value: nzTex }, t: { value: i * 3.7 }, seed: { value: i * 1.9 + 0.3 }, lit: { value: 1 } } }));
      m.position.set(fp.x + x, 0.19, fp.z - 0.09 + i * 0.014); m.rotation.y = ry; m.renderOrder = 5; scene.add(m); return m; });
    const FC = 6, FR = 4, FW = 64, FH = 80; r.flameWay = 'drawn';
    function paintedFlames() {
      const c = document.createElement('canvas'); c.width = FC * FW; c.height = FR * FH; const g = c.getContext('2d'), im = g.createImageData(c.width, c.height);
      const wrap = v => ((Math.floor(v) % NZ) + NZ) % NZ, N = (x, y) => nz[wrap(y * 32) * NZ + wrap(x * 32)], ss = (a, b, v) => { v = Math.max(0, Math.min(1, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
      for (let f = 0; f < FC * FR; f++) for (let j = 0; j < FH; j++) for (let i = 0; i < FW; i++) {
        const x = (i + 0.5) / FW * 2 - 1, y = 1 - (j + 0.5) / FH, t = f * 0.05, sway = (N(y * 1.5 + 0.3, t * 0.7) - 0.5) * 0.55 * y, n1 = N((x + sway) * 2.2 + 0.9, y * 2.6 - t * 1.9), n2 = N((x + sway) * 5 - 0.3, y * 5 - t * 3.1);
        const ht = (1 - Math.abs(x + sway) * 1.25) * (0.5 + 0.8 * n1) - y * (1.05 - 0.3 * n2), k1 = ss(0, 0.35, ht), k2 = ss(0.25, 0.7, ht), k3 = ss(0.65, 1, ht) * (1 - y);
        const col = [[0.8, 1, 1, 1], [0.1, 0.42, 0.8, 0.96], [0.02, 0.05, 0.32, 0.78]].map(v => { let rr = v[0] + (v[1] - v[0]) * k1; rr += (v[2] - rr) * k2; return rr + (v[3] - rr) * k3; });
        const o = (((f / FC | 0) * FH + j) * c.width + (f % FC) * FW + i) * 4, edge = i < 1 || i > FW - 2 || j < 1 ? 0 : 1;
        col.forEach((v, n) => { im.data[o + n] = Math.min(255, v * 285); }); im.data[o + 3] = edge * 255 * ss(0, 0.3, ht) * ss(0, 0.05, y) * (0.78 + 0.22 * n2);
      }
      g.putImageData(im, 0, 0);
      r.flames.forEach((m, i) => {
        const tx = new THREE.CanvasTexture(c); tx.repeat.set(1 / FC, 1 / FR); tx.generateMipmaps = false; tx.minFilter = THREE.LinearFilter; r.disposables.push(tx);
        m.material.dispose(); m.material = new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }); m.userData.at = i * 7; });
      r.flameWay = 'painted'; flameStep(0);
    }
    function flameStep(d) {
      r.flames.forEach(m => {
        if (r.flameWay === 'drawn') { m.material.uniforms.t.value = (m.material.uniforms.t.value + d) % 80; return; }
        m.userData.at = (m.userData.at + d / 0.05) % (FC * FR); const f = Math.floor(m.userData.at); m.material.map.offset.set((f % FC) / FC, 1 - (1 + (f / FC | 0)) / FR); });
    }
    function flameLook() {
      const rt = new THREE.WebGLRenderTarget(48, 48), e = new THREE.PerspectiveCamera(40, 1, 0.05, 30), px = [new Uint8Array(9216), new Uint8Array(9216)];
      e.position.set(fp.x, 0.75, fp.z + 1.3); e.lookAt(fp.x, 0.42, fp.z); e.updateMatrixWorld(); const was = r.flames.map(m => m.visible), mv = r.mirror && r.mirror.visible; if (r.mirror) r.mirror.visible = false;
      try { [true, false].forEach((v, i) => { r.flames.forEach(m => { m.visible = v; }); renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, e); renderer.readRenderTargetPixels(rt, 0, 0, 48, 48, px[i]); }); }
      finally { renderer.setRenderTarget(null); r.flames.forEach((m, i) => { m.visible = was[i]; }); if (r.mirror) r.mirror.visible = mv; rt.dispose(); }
      let n = 0; for (let i = 0; i < 9216; i += 4) if (Math.max(Math.abs(px[0][i] - px[1][i]), Math.abs(px[0][i + 1] - px[1][i + 1])) > 14) n++; return n / 2304 * 100;
    }
    r.flameCheck = function () {
      if (!r.flames.length) return; const look = () => { let n = 0; try { n = flameLook(); } catch (e) {} r.flameSaw.push(r.flameWay + ' ' + n.toFixed(1) + '%'); return n; };
      if (q.get('flame') === 'painted') { paintedFlames(); look(); return; }
      if (look() < 2 || q.get('failflame')) { paintedFlames(); look(); }
    };
    r.flameStep = flameStep; r.paintedFlames = paintedFlames;
    // the fire's own clock: it flickers while someone is here, and banks itself when nobody is
    r.clock = 0; r.timer = 0;
    function tick() {
      if (document.hidden || !r.on.fire || r.banked || R !== r) return;
      if (performance.now() > idleAt) { bank(r, true); return; }
      r.clock += 0.05; flameStep(0.05);
      r.flick = (0.86 + 0.1 * Math.sin(r.clock * 11.3) * Math.sin(r.clock * 3.1) + 0.06 * Math.sin(r.clock * 23.7)) * (r.draught == null ? 1 : r.draught); r.weights(); draw();
    }
    r.run = function () { clearInterval(r.timer); r.timer = 0; if (!calm && !still && r.on.fire && !r.banked) r.timer = setInterval(tick, 50); };
  }
  function bank(r, b) { r.banked = b; r.flames.forEach(m => { m.visible = r.on.fire > 0 && !r.banked; }); r.flick = 1; shine(r); eye(); if (r.run) r.run(); draw(); }

  /* ---------- the shine: an all-round picture of the room as it is lit now, for polished things to reflect ---------- */
  function shineSetup(r) {
    r.cubeRT = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType }); r.cube = new THREE.CubeCamera(0.1, 20, r.cubeRT);
    const c = r.info.stands[r.spec.first || 'door'] || { at: r.info.stand }; r.cube.position.set(0, 1.35, Y(c.at).z * 0.4); r.pm = r.pm || new THREE.PMREMGenerator(renderer); r.envRT = null;
    if (r.drinks.length) {                                               // a second, small all-round picture from where the drinks stand: it is what you see through them (see drinkBody). Taken when the light changes, never per frame
      const b = new THREE.Box3(); r.drinks.forEach(o => b.expandByObject(o)); const m = b.getCenter(new THREE.Vector3());
      r.nearRT = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); r.near = new THREE.CubeCamera(0.015, 20, r.nearRT); r.near.position.set(m.x, b.max.y + 0.03, m.z); r.nearC.value.set(m.x, b.max.y + 0.03, m.z, 0); r.nearBall = b.getBoundingSphere(new THREE.Sphere());
    }
  }
  const nearSees = new THREE.Frustum(), nearM = new THREE.Matrix4();
  window.__pbDrink = () => R && { pools: R.drinks.length, shots: R.nearShots || 0, due: !!R.nearDue, on: R.nearC.value.w };   // for the tests
  function nearShot(r) {                                                   // called before a frame is drawn: only if the light has changed since the last one, and only if a drink is in view
    camera.updateMatrixWorld(); nearSees.setFromProjectionMatrix(nearM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); if (!nearSees.intersectsSphere(r.nearBall)) return;
    r.nearDue = false; r.nearC.value.w = r.way ? 0 : 1; if (r.way) return;
    const hid = r.drinks.concat(r.painted.filter(p => glassOf(p[1])).map(p => p[0]), r.props.filter(p => p.wet).map(p => p.mesh)).filter(o => o.visible);   // the drinks, and all glass: seen from this close their own bottles and glasses were bright slivers, and showed in the drink as a wedge of light
    if (r.mirror) r.mirror.visible = false; if (r.backdrop) r.backdrop.visible = true; hid.forEach(o => { o.visible = false; });
    r.near.update(renderer, scene); r.nearU.value = r.nearRT.texture; r.nearShots = (r.nearShots || 0) + 1;
    hid.forEach(o => { o.visible = true; }); if (r.backdrop) r.backdrop.visible = false; if (r.mirror) r.mirror.visible = true;
  }
  function shine(r) {
    r.weights(); if (r.mirror) r.mirror.visible = false; if (r.backdrop) r.backdrop.visible = true; const wet = r.props.filter(p => p.wet && p.mesh.visible); wet.forEach(p => { p.mesh.visible = false; });
    r.cube.update(renderer, scene); wet.forEach(p => { p.mesh.visible = true; }); r.nearDue = !!r.near; if (r.backdrop) r.backdrop.visible = false; const next = r.pm.fromCubemap(r.cubeRT.texture);
    Object.values(r.made).forEach(m => { m.envMap = r.way ? null : next.texture; m.envMapIntensity = +q.get('env') || 1; m.needsUpdate = !r.envRT; });
    if (r.envRT) r.envRT.dispose(); r.envRT = next; if (r.mirror) r.mirror.visible = true;
  }

  /* ---------- does it really show? The page looks at its own picture, and if the walls came out black it tries a simpler way ---------- */
  const WAYS = ['full', 'no reflections', 'plain'];
  function lookAt(r) {
    const rt = new THREE.WebGLRenderTarget(32, 32), px = new Uint8Array(32 * 32 * 4), eye2 = new THREE.PerspectiveCamera(60, 1, 0.05, 30), hid = [];
    const hide = o => { if (o && o.visible) { hid.push(o); o.visible = false; } };
    r.flames.forEach(hide); r.outside.forEach(hide); (r.grown || []).forEach(hide); hide(r.mirror); r.root.traverse(o => { if (o.isMesh && r.glowMats.includes(o.material)) hide(o); });
    eye2.position.copy(Y(r.info.stand)); eye2.lookAt(Y(r.info.look)); eye2.updateMatrixWorld();
    const was = { ...r.on }; r.SRC.forEach(s => { r.on[s] = 1; }); r.weights();
    renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, eye2); renderer.readRenderTargetPixels(rt, 0, 0, 32, 32, px); renderer.setRenderTarget(null);
    Object.assign(r.on, was); r.weights(); hid.forEach(o => { o.visible = true; }); rt.dispose();
    if (r.way < +q.get('fail')) return 0; let sum = 0; for (let i = 0; i < px.length; i += 4) sum += Math.max(px[i], px[i + 1], px[i + 2]); return sum / 1024;
  }
  function setWay(r, n) {
    r.way = n; r.painted.forEach(([o, name, g]) => { o.material = n === 2 ? r.plain(name, g) : r.material(name, g); });
    Object.values(r.made).forEach(m => { m.envMap = n ? null : r.envRT && r.envRT.texture; m.needsUpdate = true; });
  }
  function check(r) {
    const from = Math.min(2, +q.get('way') || 0); if (from) setWay(r, from);
    for (let n = from; n < 3; n++) { if (n > r.way) setWay(r, n); let b = 0; try { b = lookAt(r); } catch (e) {} r.seen.push(WAYS[n] + ' ' + b.toFixed(1)); if (b > 2) return; }
  }

  /* ---------- walking: tap the floor to go there, or step with Closer and Farther or the arrow keys; the way goes round the furniture ---------- */
  function walking(r) {
    const info = r.info, RX = info.size[0] / 2, RZ = info.size[1] / 2, GS = 0.1, GI = Math.round(RX * 2 / GS), GJ = Math.round(RZ * 2 / GS), X = i => -RX + (i + 0.5) * GS, Z = j => -RZ + (j + 0.5) * GS;
    const st = r.info.stands[r.spec.first || 'door'] || { at: info.stand }, h0 = Y(st.at);
    const near = (g, x, z) => { let best = 0, bd = 1e9; for (let n = 0; n < g.length; n++) if (g[n]) { const d = Math.hypot(X(n % GI) - x, Z(Math.floor(n / GI)) - z); if (d < bd) { bd = d; best = n; } } return best; };
    const grid = (() => {
      const g = new Uint8Array(GI * GJ), seen = new Uint8Array(GI * GJ);
      for (let j = 0; j < GJ; j++) for (let i = 0; i < GI; i++) { const x = X(i), y = -Z(j);
        g[j * GI + i] = Math.abs(x) < RX - 0.3 && Math.abs(y) < RZ - 0.3 && !info.solid.round.some(c => Math.hypot(x - c[0], y - c[1]) < c[2]) && !info.solid.box.some(b => x > b[0] && x < b[1] && y > b[2] && y < b[3]) ? 1 : 0; }
      const qq = [near(g, h0.x, h0.z)]; seen[qq[0]] = 1;
      while (qq.length) { const c = qq.pop(), i = c % GI, j = (c - i) / GI; [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([a, b]) => { const u = i + a, v = j + b, n = v * GI + u; if (u >= 0 && v >= 0 && u < GI && v < GJ && g[n] && !seen[n]) { seen[n] = 1; qq.push(n); } }); }
      return seen; })();
    r.grid = grid; r.RX = RX; r.RZ = RZ;
    function route(x, z) {
      const a = near(grid, pos.x, pos.z), b = near(grid, x, z), from = new Int32Array(GI * GJ).fill(-1), cost = new Float32Array(GI * GJ).fill(1e9), open = [a]; cost[a] = 0;
      while (open.length) { let k = 0; for (let i = 1; i < open.length; i++) if (cost[open[i]] < cost[open[k]]) k = i; const c = open.splice(k, 1)[0]; if (c === b) break; const i = c % GI, j = (c - i) / GI;
        for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const ii = i + u, jj = j + v, n = jj * GI + ii; if ((!u && !v) || ii < 0 || jj < 0 || ii >= GI || jj >= GJ || !grid[n] || !grid[j * GI + ii] || !grid[jj * GI + i]) continue;
          const d = cost[c] + Math.hypot(u, v); if (d < cost[n] - 1e-4) { cost[n] = d; from[n] = c; open.push(n); } } }
      const p = []; for (let c = b; c !== -1 && c !== a; c = from[c]) p.unshift([X(c % GI), Z(Math.floor(c / GI))]); return p;
    }
    r.goTo = function (x, z, then) {
      const p = route(x, z); if (!p.length) { if (then) then(); return false; } r.turn = null;
      if (calm) { [pos.x, pos.z] = p[p.length - 1]; r.walk = null; if (then) then(); } else r.walk = { p, t: 0, then }; draw(); return true;
    };
    r.go = function (dir) {
      const dx = -Math.sin(yaw) * dir, dz = -Math.cos(yaw) * dir, at = (x, z) => { const i = Math.floor((x + RX) / GS), j = Math.floor((z + RZ) / GS); return i >= 0 && j >= 0 && i < GI && j < GJ && grid[j * GI + i]; };
      for (let d = 0.6; d < 4; d += 0.1) { const x = pos.x + dx * d, z = pos.z + dz * d; if (Math.abs(x) > RX || Math.abs(z) > RZ) break; if (at(x, z)) { r.goTo(x, z); return; } }
      let best = -1, bs = 0.12; for (let n = 0; n < grid.length; n++) if (grid[n]) { const x = X(n % GI) - pos.x, z = Z(Math.floor(n / GI)) - pos.z, v = x * dx + z * dz - 0.6 * Math.abs(x * dz - z * dx); if (v > bs) { bs = v; best = n; } }
      if (best >= 0) r.goTo(X(best % GI), Z(Math.floor(best / GI))); else say('That’s as far as the furniture allows.');
    };
  }
  function stride(t) {
    const r = R, walk = r.walk, dt = walk.t ? Math.min(0.06, (t - walk.t) / 1000) : 0.016; walk.t = t; let left = 1.5 * dt;
    while (walk.p.length && left > 0) { const [x, z] = walk.p[0], d = Math.hypot(x - pos.x, z - pos.z); if (d <= left) { pos.x = x; pos.z = z; left -= d; walk.p.shift(); } else { pos.x += (x - pos.x) / d * left; pos.z += (z - pos.z) / d * left; left = 0; } }
    if (!walk.p.length) { r.walk = null; if (walk.then) walk.then(); } draw();
  }
  function face(p) {
    const d = p.clone().sub(pos), y1 = Math.atan2(-d.x, -d.z), p1 = Math.max(-1.1, Math.min(1.1, Math.atan2(d.y, Math.hypot(d.x, d.z))));
    const dy = Math.atan2(Math.sin(y1 - yaw), Math.cos(y1 - yaw)); if (calm || still) { yaw += dy; pitch = p1; draw(); return; }
    R.turn = { t0: performance.now(), y: yaw, p: pitch, dy, dp: p1 - pitch }; draw();
  }
  function turning(now) { const t = R.turn, k = Math.max(0, Math.min(1, (now - t.t0) / 600)), e = k * k * (3 - 2 * k); yaw = t.y + t.dy * e; pitch = t.p + t.dp * e; if (k >= 1) R.turn = null; draw(); }
  function straighten() { if (!R) return; R.walk = R.turn = null; pos.copy(home); yaw = yaw0; pitch = pitch0; zoom = 1; lens(); draw(); }

  /* ---------- the eye opens up when the room goes dim ---------- */
  let eyeTo = EXPO, eyeRaf = 0;
  function eye(now) {
    const r = R; if (!r) return;
    const budget = r.SRC.reduce((s, src) => s + (r.on[src] || 0) * ({ gas: 1, fire: r.banked ? 0.06 : 0.22, lamp: 0.14, sconce: 0.3, stair: 0.12, candle: 0.05, below: 0.08, geyser: 0.03, far: 0.12, wall: 0.16, stove: 0.05, house: 0.05 + 0.45 * Math.min(1, day.level * 1.6), potion: 0.01 + 0.49 * Math.min(1, day.level * 1.6) }[src] || 0.5), 0) + day.level * (r.info.win ? 2.2 : r.info.sources.includes('sky') ? 0.6 : 0) + (r.sun ? r.sun.k * (r.sun.open || 0) * SUNEYE : 0);
    const day1 = Math.min(1, day.level * 1.6); eyeTo = EXPO * (r.spec.bright || 1) * (r.spec.night ? r.spec.night + (1 - r.spec.night) * day1 : 1) * Math.min(3.4, Math.max(0.62, Math.pow(Math.max(budget, 0.02), -0.62)));
    if (calm || still || now === true) { renderer.toneMappingExposure = eyeTo; return; }
    cancelAnimationFrame(eyeRaf);
    (function ease() { const d = eyeTo - renderer.toneMappingExposure; renderer.toneMappingExposure += d * 0.07; draw();
      if (Math.abs(d) > 0.004) eyeRaf = requestAnimationFrame(ease); else renderer.toneMappingExposure = eyeTo; })();
  }
  let idleAt = performance.now() + IDLE_MS, justWoke = false;
  function touched() { idleAt = performance.now() + IDLE_MS; if (R) { justWoke = R.banked; if (R.banked) bank(R, false); } }

  /* ---------- the lamps' panel: a switch for every source, a slide for gas ---------- */
  const NAMES = { gas: 'Gas', fire: 'Fire', lamp: 'Lamp', sconce: 'Gas brackets', stair: 'Landing light', candle: 'Candles' };
  function set(src, v, quiet) {
    const r = R; r.on[src] = v; keep(r.id, r.on);
    if (src === 'fire') r.flames.forEach(m => { m.visible = v > 0 && !r.banked; });
    const row = $('pb-lamp-' + src); if (row) { row.querySelector('button').setAttribute('aria-pressed', v > 0 ? 'true' : 'false'); const s = row.querySelector('input'); if (s) s.value = Math.round(v * 100); }
    if (r.onset) r.onset(src, v); shine(r); eye(); if (r.run) r.run(); draw(); if (!quiet) darkness(r, true);
  }
  function lampsPanel(r) {
    const box = $('pb-lamps'); box.textContent = '';
    r.SRC.filter(src => !(r.spec.fixed || []).includes(src)).forEach(src => {      // (`fixed`: a light nobody in the room can reach, like the one down the tunnel)
      const row = document.createElement('div'); row.id = 'pb-lamp-' + src; row.className = 'pb-lamp';
      const b = document.createElement('button'); b.type = 'button'; b.textContent = (r.spec.lamps && r.spec.lamps[src]) || NAMES[src] || src; b.setAttribute('aria-pressed', r.on[src] > 0 ? 'true' : 'false');
      b.addEventListener('click', () => { touched(); set(src, r.on[src] > 0 ? 0 : 1); }); row.append(b);
      if (src === 'gas' || src === 'sconce') {                               // gas: a slide from off through low to full
        const s = document.createElement('input'); s.type = 'range'; s.min = 0; s.max = 100; s.value = Math.round(r.on[src] * 100); s.setAttribute('aria-label', 'How high the ' + b.textContent.toLowerCase() + ' burns');
        s.addEventListener('input', () => { touched(); set(src, +s.value / 100, true); }); row.append(s);
      }
      box.append(row);
    });
  }
  /* "It's dark": judged by the light really in the room (daylight through its windows plus the lamps), not by the clock.
     Bright: nothing. Dim: a quiet switch. Dark: the message and the switch. */
  function darkness(r, quiet) {
    const lamps = r.SRC.reduce((s, src) => s + (r.on[src] || 0), 0), sun = day.level * (r.info.win ? 1 : r.info.sources.includes('sky') ? 0.25 : 0), lit = lamps + sun * 3;
    const dark = lit < 0.08, dim = lit < 0.45; $('pb-lampsbtn').classList.toggle('dim', dim && !dark); $('pb-lampsbtn').classList.toggle('dark', dark);
    if (dark && !quiet) say('It’s dark. The lamps are by the door.', null, () => { $('pb-lampsbtn').click(); });
    else if (!dark && !dim) $('pb-lampsbox').classList.remove('on');
  }

  /* ---------- things that come and go: a story's souvenir and its pins from the day it's told, the Works' jars, Petunia's own bottle. They aren't in the baked room, so a new
     episode needs no baking: each is a picture standing on a shelf (it turns with you, as a thing with a round back would look), lit by the lamps as it stands. ---------- */
  function lightAt(r, at, but, air = 0.22) {                                           // the lamps' light on something small at a spot, in the baked light's own units; and what comes back off the walls
    const [W, D, H] = r.info.size, area = 2 * (W * D + W * H + D * H), c = [0, 0, 0];
    Object.entries(r.info.lights).forEach(([n, l]) => { const s = n.slice(2).replace(/\d+$/, ''); if (s === 'sky' || s === but) return; const v = r.level(s); if (!v) return; const d2 = Math.max(0.12, l.at.reduce((t, x, i) => t + (x - at[i]) ** 2, 0)), k = v * l.watts * (0.55 / (4 * Math.PI * Math.PI * d2) + 0.45 / (Math.PI * area)); l.col.forEach((q, i) => { c[i] += q * k; }); });
    if (r.info.sources.includes('sky')) day.tint.forEach((q, i) => { c[i] += q * day.level * air; });
    return c.map(v => v * 1.5 + 0.004);
  }
  const loadImg = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
  /* p: { k, at: [x, y, z] (the room's own metres; z is what it stands on), h (height), pics: [[src, left, top, width, height]] (fractions of the frame; the first gives its shape), label, use } */
  function stand3(r, SAY, p) {
    const c = document.createElement('canvas'); c.width = c.height = 8; const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; r.disposables.push(tx);
    const w = p.h * p.shape, g = new THREE.PlaneGeometry(w, p.h); g.translate(0, p.h / 2, 0); const mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: tx, transparent: true, alphaTest: 0.04, depthWrite: false })); mesh.position.copy(Y(p.at)); mesh.renderOrder = 2; r.disposables.push(g, mesh.material); scene.add(mesh);
    r.props.push({ k: p.k, mesh, at: [p.at[0], p.at[1], p.at[2] + p.h / 2], turn: true }); mesh.visible = false;
    Promise.all(p.pics.map(q => loadImg(q[0]))).then(im => { if (r.disposed) return; c.width = im[0].naturalWidth; c.height = im[0].naturalHeight; const x = c.getContext('2d'); im.forEach((i, n) => { const [, l, t, ww, hh] = p.pics[n], W = ww * c.width, H = hh * c.height, s = Math.min(W / i.naturalWidth, H / i.naturalHeight), a = i.naturalWidth * s, b = i.naturalHeight * s; x.drawImage(i, l * c.width + (W - a) / 2, t * c.height + (H - b) / 2, a, b); });
      const t2 = new THREE.CanvasTexture(c); t2.colorSpace = THREE.SRGBColorSpace; mesh.material.map = t2; r.disposables.push(t2); tx.dispose(); mesh.visible = true; draw(); }).catch(() => {});
    SAY[p.k] = [p.label, p.use]; const m = Math.max(w * 0.84, 0.1) / 2; return { k: p.k, id: p.k, box: new THREE.Box3(Y([p.at[0] - m, p.at[1] + m, p.at[2]]), Y([p.at[0] + m, p.at[1] - m, p.at[2] + p.h])) };
  }
  function pin3(r, SAY, p) {                                               // a round red head, shaded in the model itself; the chart has no other light of its own
    const g = new THREE.SphereGeometry(0.0125, 12, 9), n = g.attributes.normal, col = new Float32Array(n.count * 3), l = new THREE.Vector3(0.35, 0.8, 0.5).normalize();
    for (let i = 0; i < n.count; i++) { const d = n.getX(i) * l.x + n.getY(i) * l.y + n.getZ(i) * l.z, a = 0.3 + 0.7 * Math.max(0, d), hi = Math.pow(Math.max(0, d), 18) * 0.8; col.set([1.5 * a + hi, 0.05 * a + hi, 0.055 * a + hi], i * 3); }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); const mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true })); mesh.position.copy(Y([p.at[0], p.at[1] - 0.012, p.at[2]])); r.disposables.push(g, mesh.material); scene.add(mesh); r.props.push({ k: p.k, mesh, at: p.at });
    SAY[p.k] = [p.label, p.use]; return { k: p.k, id: p.k, box: new THREE.Box3(Y([p.at[0] - 0.019, p.at[1] + 0.004, p.at[2] - 0.019]), Y([p.at[0] + 0.019, p.at[1] - 0.026, p.at[2] + 0.019])) };
  }
  /* the fog in the crystal ball: a little always; asked a question, it thickens and turns for three seconds. Nothing runs otherwise */
  function ballFog(r, at) {
    const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 46; i++) { const a = rnd() * 6.283, d = Math.sqrt(rnd()) * 34, x = 64 + d * Math.cos(a), y = 64 + d * Math.sin(a), s = 8 + rnd() * 20, l = g.createRadialGradient(x, y, 0, x, y, s); l.addColorStop(0, 'rgba(226,232,255,.17)'); l.addColorStop(1, 'rgba(226,232,255,0)'); g.fillStyle = l; g.fillRect(0, 0, 128, 128); }
    { const l = g.createRadialGradient(64, 64, 26, 64, 64, 62); l.addColorStop(0, 'rgba(0,0,0,0)'); l.addColorStop(1, 'rgba(0,0,0,1)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = l; g.fillRect(0, 0, 128, 128); }
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const geo = new THREE.PlaneGeometry(0.165, 0.165), m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, opacity: 0.5 })), hold = new THREE.Group(); hold.position.copy(Y(at)); hold.add(m); hold.material = m.material; m.renderOrder = 1; scene.add(hold); r.disposables.push(tx, geo, m.material); r.props.push({ k: 'fog', mesh: hold, at, turn: true, tint: [1.5, 1.55, 1.8] });
    r.works = { ...(r.works || {}), ball: () => { if (calm || still) { m.material.opacity = 0.9; draw(); return; } const t0 = performance.now(), r0 = m.rotation.z; (function go(t) { if (R !== r) return; const k = Math.min(1, (t - t0) / 3000), e = Math.sin(Math.PI * Math.min(1, k * 1.15)); m.material.opacity = 0.5 + 0.5 * Math.max(0, e); m.rotation.z = r0 + 5 * (1 - (1 - k) ** 2); m.scale.setScalar(1 - 0.12 * Math.max(0, e)); draw(); if (k < 1) requestAnimationFrame(go); })(t0); } };
  }
  function takeAway(r, k) { const p = r.props.find(p => p.k === k); if (p) { scene.remove(p.mesh); r.props = r.props.filter(q => q !== p); } r.boxes = r.boxes.filter(b => b.id !== k); [...$('pb-list').children].forEach(b => { if (b.dataset.k === k) b.remove(); }); draw(); }
  function comings(r, SAY) {
    const today = dayNow(), out = [], spots = r.spec.spots || {}, S = window.PeculiariumSubject, K = window.PeculiariumKeeping;
    if (r.info.pins) PINS.forEach(([from, name, line], i) => { const at = r.info.pins[name]; if (at && today >= from) out.push(pin3(r, SAY, { k: 'pin-' + i, at, label: 'A pin on the map: ' + name, use: () => say(line) })); });
    if (r.info.souvenirs) {                                                 // one shelf, then two, then three as the season goes; the one at eye level first
      const s = r.info.souvenirs, have = SOUVENIRS.map((v, i) => [v, i]).filter(([v]) => today >= v[0]), rows = have.length <= 5 ? 1 : have.length <= 10 ? 2 : 3, per = Math.ceil(have.length / rows), order = [1, 0, 2].map(i => s.tops[i]);
      have.forEach(([v, i], n) => { const u = (n % per + 0.5) / Math.max(4, per); out.push(stand3(r, SAY, { k: 'souv-' + i, at: [s.x, s.from + (s.to - s.from) * u, order[Math.floor(n / per)]], h: Math.min(0.23, 1.5 / Math.max(4, per) / 1.387 * 1.2), shape: 172 / 124, pics: [['assets/rooms/souv-' + i + '.png?v=3d2', 0, 0, 1, 1]], label: v[1], use: () => say(v[2]) })); });
    }
    if (S && S.on && S.on() && S.waiting) S.waiting().forEach(w => {        // the Works: an organ in its jar, from its episode's Sunday, for people who chose the game
      const o = JARS[w.organ], at = spots[w.organ]; if (!o || !at) return; const k = 'jar-' + w.organ;
      out.push(stand3(r, SAY, { k, at, h: 0.2, shape: 160 / 240, pics: [['assets/rooms/lab-jar.png?v=3d1', 0, 0, 1, 1], ['assets/rooms/organ-' + (w.organ === 'eyes' ? 'eyeball' : w.organ) + '.png?v=3d2', 0.14, 0.24, 0.72, 0.5]], label: o[0],
        use: () => { if (!S.collectOrgan(w.organ)) return; say(o[1]); takeAway(r, k); setTimeout(() => { if (R === r) say('Down to the laboratory with it. No. ' + w.n + ' of twenty-three. Your ledger has the chart.'); }, 6500); } })); });
    if (K && K.here && spots.bottle && HOUSEHOLD.keeping() && K.here(houseName(r.id))) out.push(stand3(r, SAY, { k: 'herbottle', at: spots.bottle, h: 0.13, shape: 0.5, pics: [['assets/house/vial-prussian.png?v=3d1', 0, 0, 1, 1]], label: 'Her potion bottle, full, the cork in',
      use: () => { const t = K.coax('potion'); if (t) say(t); if (!K.here(houseName(r.id))) takeAway(r, 'herbottle'); } }));
    if (r.id === 'bath') plumbing(r, SAY, out); if (r.id === 'wing') lodgers(r, SAY, out); if (r.id === 'kitchen') kitchen(r, SAY, out); if (r.id === 'glass') glasshouse(r, SAY, out); if (r.id === 'lab') laboratory(r, SAY, out); if (r.id === 'celkitchen') r.works = Object.assign(r.works || {}, { icecup }); if (r.id === 'tunnels') tunnels(r, SAY, out); if (r.id === 'private') sheeted(r, SAY, out); if (r.id === 'pantry') { daily(r, SAY, out, 'slate', 3); standing(r, 'bin'); } if (spots.ball) ballFog(r, spots.ball); if (spots.story) story(r, spots.story); if (spots.press) out.push(press(r, SAY, spots.press));
    return out;
  }

  /* the way into the Society room for people who wouldn't think to tap a sign over their heads (Marie, 29 Dec: "something decorative that looks like it has a button that makes you wanna press it"):
     a brass lantern with a lancet behind it, on the side of the china cabinet that faces you as you come in, and an amber glass button where its flame would be. It does what the plate does.
     Real shapes, lit by the lamps and by the room's own reflection, so the hall needed no baking. at: the middle, on the wood; it faces the front door */
  function press(r, SAY, p) {
    const S = 0.26, all = new THREE.Group(), knob = new THREE.Group(), keepIt = x => { r.disposables.push(x); return x; };
    const stuff = (col, rough, metal, k, glow) => { const m = keepIt(new THREE.MeshStandardMaterial({ color: new THREE.Color(...col), roughness: rough, metalness: metal })); m.userData.lit = l => m.emissive.setRGB(...l.map((v, i) => v * col[i] * k + (glow ? glow[i] : 0)));
      m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n vec3 pN = inverseTransformDirection( normal, viewMatrix ); vec3 pV = ( vec4( vViewPosition, 0.0 ) * viewMatrix ).xyz; vec3 pW = cameraPosition - pV; pV = normalize( pV ); vec3 pA = normalize( vec3( 1.72, 2.08, -1.5 ) - pW ); vec3 pB = normalize( vec3( 0.0, 2.7, -1.2 ) - pW ); float pHA = max( 0.0, dot( pN, normalize( pA + pV ) ) ); float pHB = max( 0.0, dot( pN, normalize( pB + pV ) ) ); float pT = 0.82 + 0.08 * sin( pW.x * 61.0 + 3.0 * sin( pW.y * 47.0 ) ) + 0.1 * sin( pW.y * 173.0 + 4.0 * sin( pW.x * 131.0 ) ); totalEmissiveRadiance *= pT * ( 0.05 + 0.30 * max( 0.0, dot( pN, pA ) ) + 0.16 * max( 0.0, dot( pN, pB ) ) + 0.5 * pow( pHA, 9.0 ) + 2.4 * pow( pHA, 70.0 ) + 1.6 * pow( pHB, 60.0 ) ); roughnessFactor = clamp( roughnessFactor + ( 0.8 - pT ) * 0.35, 0.05, 1.0 );'); }; m.customProgramCacheKey = () => 'press'; r.made['press|' + rough + '|' + metal + '|' + k] = m; return m; };
    const brass = stuff([0.86, 0.6, 0.26], 0.27, 1, 0.75), dark = stuff([0.3, 0.19, 0.09], 0.5, 1, 0.45), steel = stuff([0.7, 0.71, 0.74], 0.2, 1, 0.7), amber = stuff([0.95, 0.36, 0.04], 0.07, 0, 0.9, [0.17, 0.05, 0.004]), lits = [brass, dark, steel, amber];
    const put = (g, m, x = 0, y = 0, z = 0, to = all) => { keepIt(g); const o = new THREE.Mesh(g, m); o.position.set(x * S, y * S, z * S); to.add(o); return o; };
    const cut = (pts, z, d, m, holes) => { const sh = !Array.isArray(pts) ? pts : new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x * S, y * S))); (holes || []).forEach(h => sh.holes.push(new THREE.Path(h.map(([x, y]) => new THREE.Vector2(x * S, y * S))))); return put(new THREE.ExtrudeGeometry(sh, { depth: d * S, bevelEnabled: true, bevelThickness: 0.008 * S, bevelSize: 0.008 * S, bevelSegments: 3, curveSegments: 40 }), m, 0, 0, z); };
    const oval = (a, b) => { const o = new THREE.Shape(); o.absellipse(0, 0, a * S, b * S, 0, Math.PI * 2); return o; };
    cut(oval(0.35, 0.47), 0, 0.018, brass); cut(oval(0.305, 0.425), 0.022, 0.006, dark);                                                 // the plate, and its darkened field
    for (let i = 0; i < 44; i++) { const a = i / 44 * Math.PI * 2; put(new THREE.SphereGeometry(0.0125 * S, 10, 7), brass, Math.cos(a) * 0.33, Math.sin(a) * 0.45, 0.034); }      // a beaded edge
    { const l = new THREE.Group(), was = all.children.length; cut([[-0.017, -0.36], [0.017, -0.36], [0.024, -0.05], [-0.024, -0.05]], 0.036, 0.014, brass); cut([[-0.026, -0.05], [0.026, -0.05], [0.036, 0.17], [0.018, 0.31], [0, 0.37], [-0.018, 0.31], [-0.036, 0.17]], 0.036, 0.008, steel);
      all.children.slice(was).forEach(o => l.add(o)); l.rotation.z = -0.72; all.add(l); }                                                 // the lancet, slantwise behind
    const L = 0.056; cut([[-0.15, -0.235], [0.15, -0.235], [0.135, -0.195], [-0.135, -0.195]], L, 0.05, brass); cut([[-0.115, -0.27], [0.115, -0.27], [0.115, -0.24], [-0.115, -0.24]], L, 0.035, brass);
    cut([[-0.13, -0.19], [0.13, -0.19], [0.112, 0.13], [-0.112, 0.13]], L, 0.03, brass, [[[-0.1, -0.165], [-0.084, 0.108], [0.084, 0.108], [0.1, -0.165]]]);     // the frame round the glass
    cut([[-0.155, 0.135], [0.155, 0.135], [0.09, 0.2], [0.045, 0.225], [0.045, 0.255], [-0.045, 0.255], [-0.045, 0.225], [-0.09, 0.2]], L, 0.05, brass);
    put(new THREE.TorusGeometry(0.045 * S, 0.0105 * S, 10, 28), brass, 0, 0.305, 0.075);
    put(new THREE.TorusGeometry(0.071 * S, 0.013 * S, 12, 40), brass, 0, -0.03, 0.062);                                                  // the button's collar, and the button
    { const g = new THREE.SphereGeometry(0.064 * S, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2); g.rotateX(Math.PI / 2); g.scale(1, 1, 0.75); put(g, amber, 0, 0, 0, knob); knob.position.set(0, -0.03 * S, 0.06 * S); all.add(knob); }
    { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), q2 = g.createRadialGradient(32, 32, 14, 32, 32, 32); q2.addColorStop(0, 'rgba(0,0,0,.55)'); q2.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q2; g.fillRect(0, 0, 64, 64);      // its shadow on the wood
      const t = keepIt(new THREE.CanvasTexture(c)), m = keepIt(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })), o = put(new THREE.PlaneGeometry(0.98 * S, 1.24 * S), m, 0, -0.05, 0.004); o.renderOrder = 1; }
    all.rotation.y = Math.PI; all.position.copy(Y(p.at)); scene.add(all); r.props.push({ k: 'press', mesh: all, at: [p.at[0], p.at[1] + 0.05, p.at[2]], lit: l => lits.forEach(m => m.userData.lit(l)) });
    SAY.press = ['A brass lantern on the side of the china cabinet, with a glass button for its flame', () => { knob.position.z = 0.032 * S; draw(); HOUSEHOLD.tone(340, 0.05, 'square', 0.025); setTimeout(() => { if (R !== r) return; knob.position.z = 0.06 * S; draw(); r.use('plate'); }, 260); }];
    const w = 0.37 * S, h = 0.5 * S; return { k: 'press', id: 'press', box: new THREE.Box3(Y([p.at[0] - w, p.at[1] + 0.04, p.at[2] - h]), Y([p.at[0] + w, p.at[1] - 0.01, p.at[2] + h])) };
  }

  /* the story Penelope is on this week, pinned in the middle of the case wall (a card on canvas, so a new story needs no baking). at: the middle; w, h: its size in metres */
  function story(r, p) {
    const c = document.createElement('canvas'); c.width = 768; c.height = Math.round(768 * p.h / p.w); const g = c.getContext('2d'), P = window.PecPenelope; if (!P) return; const now = P.now(), W = c.width, H = c.height;
    g.fillStyle = '#e6dabb'; g.fillRect(0, 0, W, H); g.fillStyle = 'rgba(120,90,50,.13)'; g.fillRect(0, 0, W, 7); g.fillRect(0, H - 9, W, 9); g.fillStyle = '#2a1a12'; g.textAlign = 'center'; g.font = 'italic 26px "IM Fell English", Georgia, serif'; g.fillText(now[1], W / 2, 66); g.fillRect(40, 84, W - 80, 3);
    let z = 88, lines; do { z -= 4; g.font = 'bold ' + z + 'px Georgia, serif'; lines = []; let l = ''; now[3].split(' ').forEach(w => { const t = l ? l + ' ' + w : w; if (l && g.measureText(t).width > W - 90) { lines.push(l); l = w; } else l = t; }); lines.push(l); } while ((lines.length * z * 1.12 > H - 220 || lines.some(l => g.measureText(l).width > W - 90)) && z > 24);
    const y0 = 104 + (H - 200 - lines.length * z * 1.12) / 2; lines.forEach((l, i) => g.fillText(l, W / 2, y0 + z * (0.9 + i * 1.12))); g.fillRect(40, H - 88, W - 80, 3); g.font = 'italic 26px "IM Fell English", Georgia, serif'; g.fillText('by P. Pickman', W / 2, H - 42);
    [[W / 2, 24]].forEach(([x, y]) => { g.fillStyle = 'rgba(40,20,10,.35)'; g.beginPath(); g.arc(x + 5, y + 7, 15, 0, 7); g.fill(); g.fillStyle = '#a81416'; g.beginPath(); g.arc(x, y, 15, 0, 7); g.fill(); g.fillStyle = 'rgba(255,210,200,.8)'; g.beginPath(); g.arc(x - 5, y - 5, 4, 0, 7); g.fill(); });
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const geo = new THREE.PlaneGeometry(p.w, p.h), m = new THREE.MeshBasicMaterial({ map: t }), mesh = new THREE.Mesh(geo, m); mesh.position.copy(Y(p.at)); mesh.rotation.z = 0.025; r.disposables.push(t, geo, m); scene.add(mesh);
    r.props.push({ k: 'story', mesh, at: [p.at[0], p.at[1] - 0.25, p.at[2]], air: p.air });   // air: how much of the day falls here (a card flat on a wall facing the window gets far more than a jar on a shelf)
  }

  /* ---------- the bathroom works (Keeping House phase 1, 16 Dec, as in rooms.js): the geyser lights, the tub fills, hot if it is lit, and drains, the jug pours, the chain
     flushes, you can lift the specimen jar out of the tub and write in the steam on the mirror; and now and then something comes up the pipes. Kept in pec-bath, the picture
     bathroom's own place, so the house is as you left it whichever way you came in. Moving things run only while they move. ---------- */
  function plumbing(r, SAY, out) {
    const st = HOUSEHOLD.kept('pec-bath'), save = () => HOUSEHOLD.keep('pec-bath', st), S = r.info.spots, { tone, noise, water } = HOUSEHOLD, W = r.works = {}, later = (f, ms) => setTimeout(() => { if (R === r) f(); }, ms), quiet = calm || still;
    const put = (k, g, at, tint, opacity, o = {}) => { const m = new THREE.MeshBasicMaterial({ transparent: true, opacity, depthWrite: false, ...o }), mesh = new THREE.Mesh(g, m); mesh.position.copy(Y(at)); mesh.visible = false; mesh.renderOrder = 1; r.disposables.push(g, m); scene.add(mesh); r.props.push({ k, mesh, at, tint, wet: !!o.envMap }); return mesh; };
    const over = (ms, f, done) => { if (quiet) { f(1); draw(); if (done) later(done, 60); return; } const t0 = performance.now(); (function go(t) { if (R !== r) return; const k = Math.min(1, Math.max(0, (t - t0) / ms)); f(k); draw(); if (k < 1) requestAnimationFrame(go); else if (done) done(); })(t0); };
    const oval = (a, b) => { const g = new THREE.CircleGeometry(1, 40); g.scale(a, b, 1); g.rotateX(-Math.PI / 2); return g; }, skin = { envMap: r.cubeRT.texture, combine: THREE.MixOperation, reflectivity: 0.3 };
    const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), l = g.createRadialGradient(32, 32, 2, 32, 32, 31); l.addColorStop(0, 'rgba(255,255,255,.9)'); l.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = l; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); r.disposables.push(t); return t; })();
    const [tx, ty, tz, ta, tb] = S.tub, pool = put('pool', oval(ta, tb), [tx, ty, tz], [0.2, 0.55, 0.52], 0.62, skin), low = 0.235, level = k => { pool.position.y = low + (tz - low) * k; pool.scale.set(0.62 + 0.38 * Math.sqrt(k), 1, 0.55 + 0.45 * Math.sqrt(k)); pool.material.opacity = 0.3 + 0.32 * k; };
    const [px, py, pz] = S.spout, jet = put('jet', new THREE.CylinderGeometry(0.009, 0.0115, 1, 10), [px, py, pz], [0.95, 1.05, 1.1], 0.6), fall = to => { const l = pz - to; jet.scale.y = l; jet.position.y = to + l / 2; };
    const [bx, by, bz, ba, bb] = S.basin, bowl = put('bowl', oval(ba * 0.86, bb * 0.86), [bx, by, bz - 0.025], [0.3, 0.6, 0.6], 0.5, skin), pour = put('pour', new THREE.CylinderGeometry(0.006, 0.008, 0.14, 8), [bx + 0.06, by + 0.08, bz + 0.03], [0.95, 1.05, 1.1], 0.6);
    // the steam, and the fog on the glass with whatever is written in it
    const puffs = [0, 1, 2, 3, 4, 5].map(i => { const m = put('puff' + i, new THREE.PlaneGeometry(0.62, 0.62), [tx + (i - 2.5) * 0.24, ty, tz + 0.2], null, 0, { map: soft }); r.props[r.props.length - 1].turn = true; m.renderOrder = 4; m.userData.at = i / 6; return m; });
    const drift = d => puffs.forEach((m, i) => { const t = m.userData.at = (m.userData.at + d) % 1; m.position.y = tz + 0.08 + t * 0.75; m.scale.setScalar(0.6 + t * 0.8); m.material.opacity = 0.17 * Math.sin(Math.PI * t); });
    function steam(on) { clearInterval(r.steamer); puffs.forEach(m => { m.visible = on; }); if (!on) return; drift(0); if (!quiet) r.steamer = setInterval(() => { if (R !== r) { clearInterval(r.steamer); return; } if (document.hidden || performance.now() > idleAt) return; drift(0.008); draw(); }, 80); }
    const M = r.mirrorAt, c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * M.h / M.w); const ftx = new THREE.CanvasTexture(c); ftx.colorSpace = THREE.SRGBColorSpace; r.disposables.push(ftx);
    const fog = put('fog', new THREE.PlaneGeometry(M.w, M.h), [M.at.x - M.sg * 0.002, -M.at.z, M.at.y], null, 0.92, { map: ftx }); fog.rotation.y = -M.sg * Math.PI / 2; fog.renderOrder = 3;
    // a skull comes up through the steam behind the answer (Marie, 29 Dec): always when it's signed C., otherwise about one time in three
    let bones = null; const skull = () => bones ? Promise.resolve(bones) : loadImg('assets/rooms/bone-skull.png').then(i => bones = i);
    function breathe(t, k) {
      const g = c.getContext('2d'), w = c.width, h = c.height; g.clearRect(0, 0, w, h); g.fillStyle = 'rgba(214,226,220,.62)'; g.fillRect(0, 0, w, h); let sd = 5; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(240,248,244,${0.05 + rnd() * 0.07})`; g.beginPath(); g.arc(rnd() * w, rnd() * h, 20 + rnd() * 60, 0, 7); g.fill(); }
      if (k && bones) { const H = h * 0.62, W0 = H * bones.width / bones.height; g.save(); g.globalAlpha = 0.62 * k; g.filter = 'blur(3px) grayscale(.8)'; g.drawImage(bones, (w - W0) / 2, h * (0.2 + 0.05 * (1 - k)), W0, H); g.restore(); }
      g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 9; i++) { const x = rnd() * w, y = rnd() * h * 0.7; g.fillStyle = 'rgba(0,0,0,.55)'; g.fillRect(x, y, 1.5 + rnd() * 2, 60 + rnd() * 180); }
      g.font = '46px "IM Fell English", Georgia, serif'; g.textAlign = 'center'; g.fillStyle = '#000'; const lines = []; let l = ''; String(t).split(' ').forEach(q => { if (g.measureText(l + ' ' + q).width > w * 0.84 && l) { lines.push(l); l = q; } else l = (l + ' ' + q).trim(); }); lines.push(l);
      lines.forEach((q, i) => { g.save(); g.translate(w / 2, h * 0.42 + (i - (lines.length - 1) / 2) * 58); g.rotate(-0.03); g.fillText(q, 0, 0); g.restore(); }); g.globalCompositeOperation = 'source-over'; ftx.needsUpdate = true; draw();
    }
    const hot = () => st.tub === 'full' && !!st.hot, tub = () => { pool.visible = st.tub === 'full'; level(1); steam(hot()); fog.visible = hot(); if (hot()) breathe(pick('fog', ['hello', 'behind you', 'not yet', 'P. P.'])); r.weights(); draw(); };
    W.geyser = () => { st.gey = !st.gey; save(); set('geyser', st.gey ? 1 : 0);
      if (st.gey) { tone(70, 0.3, 'sawtooth', 0.05, 40); setTimeout(() => noise(1.2, 500, 0.14), 200); say(pick('gey', ['Whoomp. Hot water in ten minutes, eyebrows in a fortnight.', 'Turn the gas, count to three, strike the match. Never count to four.', 'Light with caution, it says. The last lodger read it afterwards.'])); }
      else { noise(0.4, 900, 0.05); say(pick('geyo', ['Off. Good. It hums when it’s lit, and I don’t trust a thing that hums.', 'Gas off. The house breathes easier.'])); } };
    let running = false;
    W.tub = () => { if (running) return; running = true;
      if (st.tub === 'full') { water(3.2, 700, 0.16, true); say(pick('drain', ['Out it goes. All the way down to the harbour, eventually.', 'Plug pulled. Mind the jar; it doesn’t like the gurgle.'])); steam(false); fog.visible = false; over(3200, k => level(1 - k), () => { st.tub = ''; st.hot = false; save(); tub(); running = false; }); return; }
      st.hot = !!st.gey; water(5.5, st.hot ? 1500 : 2000, 0.12); pool.visible = jet.visible = true; r.weights(); say(st.hot ? pick('tubh', ['Hot water, thanks to the geyser. It takes an hour, usually. I hurried it.', 'Run it deep. The lion’s feet like it deep.']) : pick('tubc', ['Cold. Light the geyser if you want it hot.', 'Brr. That’s straight from the main. The geyser’s on the wall, if you’re brave.']));
      over(5200, k => { level(k); fall(pool.position.y); }, () => { jet.visible = false; st.tub = 'full'; save(); tub(); running = false; if (st.hot) later(() => say('Look at the mirror.'), 1800); }); };
    let pouring = false;
    W.washstand = () => { if (pouring) return; if (st.basin) { st.basin = 0; save(); bowl.visible = false; draw(); water(1.2, 1100, 0.1, true); say('Into the slop pail. Somebody else carries it down.'); return; }
      pouring = true; pour.visible = bowl.visible = true; r.weights(); water(1.8, 2400, 0.1); over(1800, k => { bowl.scale.set(0.3 + 0.7 * k, 1, 0.3 + 0.7 * k); }, () => { pour.visible = false; st.basin = 1; save(); pouring = false; draw(); }); say(pick('basin', ['Cold water in the jug. Hot water from the geyser, if you’re brave.', 'Wash your hands. You’ve been touching things in this house.'])); };
    W.wc = () => { tone(900, 0.05, 'square', 0.02); setTimeout(() => water(2.6, 1600, 0.22, true), 250);
      if (Math.random() < 0.17) later(() => { [0, 1, 2].forEach(k => setTimeout(() => tone(120 - k * 20, 0.3, 'sine', 0.04, 70), k * 320)); say('…It flushed back. That’s just the pipes. Probably.'); }, 3200); else say(pick('wc', ['Pull the chain firmly. Then step back. It has opinions.', 'Mr. Crapper’s patent. Well, one of his. The man had a lot of patents.', 'The pipes have a lot to say.'])); };
    W.mirror = () => { HOUSEHOLD.card('Write in the mirror', [], { list: 'ul', head: 'Breathe on the glass and write something with your finger. Keep it short; the steam doesn’t last.' });
      const f = document.createElement('form'), i = document.createElement('input'), b = document.createElement('button'); i.maxLength = 28; i.autocomplete = 'off'; i.placeholder = 'hello?'; i.setAttribute('aria-label', 'What you write in the mirror'); i.style.cssText = 'font:inherit;width:100%;box-sizing:border-box;padding:.5rem;margin:0 0 .6rem'; b.type = 'submit'; b.textContent = 'Write it'; b.className = 'go'; f.append(i, b); document.querySelector('.pb-card > div').append(f); i.focus();
      f.addEventListener('submit', e => { e.preventDefault(); const t = i.value.trim().slice(0, 28); if (!t) return; document.querySelector('.pb-card .x').click(); const m = MIRROR.find(m => m[0].test(t)), a = m ? m[1] : MDEF, reply = a[Math.floor(Math.random() * a.length)];
        face(M.at.clone()); fog.visible = true; r.weights(); breathe(t); tone(1800, 0.4, 'sine', 0.01, 1700); later(() => { const u = t + ' … ' + reply; breathe(u); tone(220, 1.2, 'sine', 0.02, 200); if (!calm && (/— C\.$/.test(reply) || q.get('skull') || Math.random() < 0.34)) skull().then(() => { for (let i = 1; i <= 8; i++) later(() => { breathe(u, i / 8); }, i * 180); }).catch(() => {}); }, 3200); later(() => say(pick('mwr', MPET)), 4200); later(() => { fog.visible = hot(); draw(); }, 9000); }); };
    // the specimen jar (Marie, 16 Dec): out of the tub and onto the console, so you can have a proper bath
    const jar = () => stand3(r, SAY, { k: 'specimen', at: st.jar === 'out' ? S.jarout : S.jarin, h: 0.36, shape: 1, pics: [['assets/rooms/bath-jar.png?v=3d2', 0, 0, 1, 1]], label: st.jar === 'out' ? 'The specimen jar, on the console table. Tap to put it back in the tub.' : 'A specimen jar, standing in the bathtub. Tap to lift it out.', use: () => {
      if (st.tub === 'full' && st.jar !== 'out') { say(pick('jarw', ['It’s having a soak. Pull the plug first.', 'Not while it’s in the water. Drain the tub.'])); return; }
      st.jar = st.jar === 'out' ? '' : 'out'; save(); tone(300, 0.2, 'triangle', 0.02); takeAway(r, 'specimen'); bring(r, jar()); say(st.jar === 'out' ? pick('jarout', ['There. The tub is yours. Light the candles, run it hot, and don’t look at the jar.', 'Rule one: no specimens in the bathtub. You’ve restored order.']) : 'Back it goes. It missed the tub. Don’t ask me how I know.'); } });
    out.push(jar()); bowl.visible = !!st.basin; level(1); pool.visible = st.tub === 'full'; if (hot()) { steam(true); fog.visible = true; breathe(pick('fog', ['hello', 'behind you', 'not yet', 'P. P.'])); }
    // one visit in four, something comes up the pipes: a tentacle, a snake, or spiders (moths, for those who asked)
    const settled = what => { const n = HOUSEHOLD.kept('pec-plumbing'); n[what] = (n[what] || 0) + 1; n.n = (n.n || 0) + 1; HOUSEHOLD.keep('pec-plumbing', n); try { window.PeculiariumGames.note('plumbing'); } catch (e) {} };
    const roll = Math.random(), ask = q.get('plumb'), guest = ask || (still ? '' : roll < 0.1 ? 'tentacle' : roll < 0.18 ? 'snake' : roll < 0.26 ? 'spiders' : ''), [wx, wy, wz] = S.bowl;
    if (guest === 'tentacle') {
      out.push(stand3(r, SAY, { k: 'tentacle', at: [wx, wy, wz - 0.12], h: 0.95, shape: 300 / 640, pics: [['assets/rooms/kitchen-tentacle.png?v=1', 0, 0, 1, 1]], label: 'A tentacle, up out of the water closet. Push it back down.', use: () => {
        takeAway(r, 'tentacle'); water(1.4, 260, 0.14, true); tone(60, 0.6, 'sine', 0.05, 40); say('Down it goes, with a noise like a boot leaving mud. Now shut the lid, quickly.');
        SAY.lid = ['The lid of the water closet. Shut it.', () => { r.boxes = r.boxes.filter(b => b.k !== 'lid'); [...$('pb-list').children].forEach(b => { if (b.dataset.k === 'lid') b.remove(); }); tone(220, 0.08, 'square', 0.05); settled('tentacle'); say(pick('lidd', ['Lid down. Atticus calls it the Lodger Below. It pays its rent in lost things. Rule eight: keep the lid down.', 'Shut. It’ll sulk in the pipes for a day or two. Don’t flush the good spoons.'])); }];
        bring(r, { k: 'lid', id: 'lid', box: new THREE.Box3(Y([wx - 0.3, wy + 0.24, wz - 0.05]), Y([wx + 0.26, wy - 0.24, wz + 0.6])) }); } }));
      later(() => { tone(80, 1, 'sawtooth', 0.03, 50); water(1.2, 300, 0.1); say('Something has come up the pipes. It’s fond of the towels. Push it back down before it takes one.'); }, 900);
    } else if (guest === 'snake') {
      out.push(stand3(r, SAY, { k: 'snake', at: S.drain, h: 0.46, shape: 240 / 260, pics: [['assets/rooms/bath-snake.png?v=3d1', 0, 0, 1, 1]], label: 'A snake, coiled up out of the bath drain. Coax it back down, then put the plug in.', use: () => { tone(300, 0.4, 'sine', 0.02, 120); takeAway(r, 'snake'); later(() => { water(0.8, 900, 0.08, true); settled('snake'); say('Back down the drain, and the plug in after it. It wasn’t poisonous. Probably. Petunia says it’s a garter snake. Atticus says it’s Gerald.'); }, 900); } }));
      later(() => say('Hiss. There’s a snake in the bath. Not mine. It came up the drain.'), 900);
    } else if (guest === 'spiders') {
      const moths = HOUSEHOLD.raw('pec-moths') === '1', cc = document.createElement('canvas'); cc.width = 180; cc.height = 600; const g = cc.getContext('2d'); let sd = 9; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 13; i++) { const x = 20 + rnd() * 140, y = 20 + rnd() * 560, z = 0.7 + rnd() * 0.7; g.save(); g.translate(x, y); g.rotate(rnd() * 6.3); g.scale(z, z);
        if (moths) { g.fillStyle = '#8d8069'; [[-1, 0.5], [1, -0.5]].forEach(([s_, a]) => { g.beginPath(); g.ellipse(s_ * 8, 2, 10, 6, a, 0, 7); g.fill(); }); g.fillStyle = '#3d3226'; g.fillRect(-1.5, -6, 3, 13); }
        else { g.strokeStyle = '#120d0b'; g.lineWidth = 1.3; for (let k = 0; k < 8; k++) { const s_ = k < 4 ? -1 : 1, a = (k % 4 - 1.5) * 0.5; g.beginPath(); g.moveTo(0, 0); g.lineTo(s_ * 8, a * 14 - 3); g.lineTo(s_ * 13, a * 22 + 2); g.stroke(); } g.fillStyle = '#120d0b'; g.beginPath(); g.ellipse(0, 3, 4, 5.5, 0, 0, 7); g.fill(); g.beginPath(); g.arc(0, -3, 2.6, 0, 7); g.fill(); } g.restore(); }
      const at = [tx - 0.72, ty - 0.52, 0.72], t2 = new THREE.CanvasTexture(cc); t2.colorSpace = THREE.SRGBColorSpace; r.disposables.push(t2); const m = put('spiders', new THREE.PlaneGeometry(0.42, 1.4), [at[0], at[1], at[2] + 0.7], null, 1, { map: t2 }); m.visible = true; m.renderOrder = 2; r.props[r.props.length - 1].turn = true;
      SAY.spiders = [moths ? 'Moths, fluttering out of the shower head' : 'Spiders, running down the shower curtain from the shower head', () => { water(2.2, 2600, 0.12); takeAway(r, 'spiders'); settled('spiders');
        HOUSEHOLD.card('The shower', [[moths ? 'Spiders again, please' : 'From now on, moths instead of spiders', () => { HOUSEHOLD.keep('pec-moths', moths ? null : '1'); say(moths ? 'Spiders it is. Brave of you.' : 'Moths from now on. Petunia says they’re more decorative anyway.'); }]], { list: 'ul', head: moths ? 'Rinsed away. The moths go up the chimney, offended.' : 'Rinsed off and down the drain. They’ll be back; they like the damp.' }); }];
      out.push({ k: 'spiders', id: 'spiders', box: new THREE.Box3(Y([at[0] - 0.2, at[1] + 0.02, at[2]]), Y([at[0] + 0.2, at[1] - 0.03, at[2] + 1.4])) }); later(() => say(moths ? 'The shower head coughs, and out come moths. Dozens.' : 'The shower head coughs, and out come spiders. Lots. Turn it on to rinse them away.'), 900);
    }
  }

  /* ---------- the kitchen works (as in rooms.js, 16 to 21 Dec, and new things for its taps, heater and floor drain, 31 Dec): the table's spread by the hour and the day, the range stoked or banked with
     Vesalius up on its warm end or put out by it, the kettle, two taps and a plug, the heater, nine bells, the dumbwaiter, the icebox, and the Lodger Below. Kept in pec-kitchen, the picture kitchen's own
     place. What moves is a loose thing swung or swapped (roombake.loose), or drawn here; nothing runs unless something is moving. ---------- */
  const clockNow = () => { const d = new Date(q.get('hourt') ? q.get('hourt') + ':00-05:00' : Date.now()), f = o => new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', ...o }).format(d), ymd = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(d); return { hour: +f({ hour: 'numeric', hourCycle: 'h23' }), wd: f({ weekday: 'short' }), day: Math.floor(Date.parse(ymd + 'T00:00:00Z') / 864e5) }; };
  function spreadNow() { const t = clockNow(), h = t.hour, slot = h >= 5 && h < 11 ? 'morning' : h >= 11 && h < 14 ? 'midday' : h >= 14 && h < 18 ? 'afternoon' : h >= 18 && h < 23 ? 'evening' : 'night'; return t.wd === 'Sat' && slot === 'evening' ? 'saturday' : slot + [2, 0, 2, 1][t.day % 4]; }      // every other day the table is weird and Victorian (Marie, 31 Dec: "I want weird Victorian food to be prominent"); rooms.js, whose pictures have only the first two of each, keeps its own rule
  /* the soft dark where loose things stand: their bakes light them but can't darken the table under them, which was baked bare. Drawn once for each set, from its own shape: everything within
     4 in of what it stands on, blurred wide, and within an inch, blurred narrow */
  function standing(r, key) {
    const n = r.loose[key], b = r.info.loose[key].box; if (!n || n.userData.stood || key === 'cat-up') return; n.userData.stood = true;
    const top0 = Math.max(b[4], { spread: 0.855, hoosier: 0.866, drain: 0.912, tea: 0.863, slate: 0.891, cat: 0, bin: 0 }[key.split('-')[0]] || 0), pad = 0.09, x0 = b[0] - pad, y0 = b[2] - pad, w = b[1] - b[0] + 2 * pad, d = b[3] - b[2] + 2 * pad, s = Math.min(640 / Math.max(w, d), 700), W = Math.ceil(w * s), H = Math.ceil(d * s), mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; }, c = mk(), g = c.getContext('2d'), v = new THREE.Vector3();
    n.updateWorldMatrix(true, true); const T = []; n.traverse(o => { if (!o.isMesh || /glass/.test(o.userData.stuff || '')) return; const p = o.geometry.attributes.position, ix = o.geometry.index, N = ix ? ix.count : p.count, P = []; for (let i = 0; i < N; i++) { v.fromBufferAttribute(p, ix ? ix.getX(i) : i).applyMatrix4(o.matrixWorld); P.push((v.x - x0) * s, (y0 + d + v.z) * s, v.y - top0); if (P.length === 9) T.push(P.splice(0)); } });
    [[0.1, 0.026, 0.5], [0.022, 0.007, 0.5]].forEach(([top, blur, dark]) => { const m = mk(), q2 = m.getContext('2d'); T.forEach(t => { if (Math.min(t[2], t[5], t[8]) > top) return; q2.beginPath(); q2.moveTo(t[0], t[1]); q2.lineTo(t[3], t[4]); q2.lineTo(t[6], t[7]); q2.fill(); }); g.save(); g.shadowColor = `rgba(0,0,0,${dark})`; g.shadowBlur = blur * s * 2; g.shadowOffsetX = W * 2; g.drawImage(m, -W * 2, 0); g.restore(); });
    const t = new THREE.CanvasTexture(c), geo = new THREE.PlaneGeometry(w, d), mat = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), m = new THREE.Mesh(geo, mat); r.disposables.push(t, geo, mat);
    m.position.copy(Y([x0 + w / 2, y0 + d / 2, top0 + 0.0015])); m.rotation.x = -Math.PI / 2; m.renderOrder = -1; scene.add(m); m.updateMatrixWorld(); n.attach(m);
  }
  /* one of several loose things that take each other's place: show it, and make it what a tap there finds */
  function swapIn(r, SAY, out, id, key, label, use) {
    if (!q.get('loose')) r.show(key); else key = r.shown(r.info.loose[key].alt) || key; standing(r, key); SAY[id] = [label, use]; const b = r.info.loose[key].box, o = { k: id, id, box: new THREE.Box3(Y([b[0], b[3], b[4]]), Y([b[1], b[2], b[5]])) };
    if (out) out.push(o); else { r.boxes = r.boxes.filter(x => x.id !== id); [...$('pb-list').children].forEach(x => { if (x.dataset.k === id) x.remove(); }); bring(r, o); } return key;
  }
  /* what stands on a worktop changes by the day (Marie, 31 Dec): set n of `alt` for `every` days, then the next */
  function daily(r, SAY, out, alt, every, shift = 0) { const L = KITCHEN.sets[alt], n = Math.floor((clockNow().day + shift) / every) % L.length; swapIn(r, SAY, out, 'on' + alt, alt + '-' + n, L[n][0], () => say(L[n][1])); }
  function kitchen(r, SAY, out) {
    const st = HOUSEHOLD.kept('pec-kitchen'), save = () => HOUSEHOLD.keep('pec-kitchen', st), S = { ...(r.info.spots || {}), ...(r.spec.spots || {}) }, { tone, noise, water } = HOUSEHOLD, W = r.works = {}, quiet = calm || still, tm = r.timers = [], later = (f, ms) => tm.push(setTimeout(() => { if (R === r) f(); }, ms)), chance = q.get('lodger');
    const put = (k, g, at, tint, opacity, o = {}) => { const m = new THREE.MeshBasicMaterial({ transparent: true, opacity, depthWrite: false, ...o }), mesh = new THREE.Mesh(g, m); mesh.position.copy(Y(at)); mesh.visible = false; mesh.renderOrder = 1; r.disposables.push(g, m); scene.add(mesh); r.props.push({ k, mesh, at, tint, wet: !!o.envMap }); return mesh; };
    const over = (ms, f, done) => { if (quiet) { f(1); draw(); if (done) later(done, 60); return; } const t0 = performance.now(); (function go(t) { if (R !== r) return; const k = Math.min(1, Math.max(0, (t - t0) / ms)); f(k); draw(); if (k < 1) requestAnimationFrame(go); else if (done) done(); })(t0); };
    // the table, and the worktops
    let spread = ''; const lay = first => { const n = spreadNow(); if (n === spread) return; const k = swapIn(r, SAY, first, 'spread', 'spread-' + n, '', () => say(KITCHEN.spread[spread][0])); spread = q.get('loose') ? k.slice(7) : n; SAY.spread[0] = 'On the table: ' + KITCHEN.spread[spread][0].split('.')[0].toLowerCase(); [...$('pb-list').children].forEach(b => { if (b.dataset.k === 'spread') b.textContent = SAY.spread[0]; }); };
    lay(out); r.tick = () => lay(null); daily(r, SAY, out, 'hoosier', 1); daily(r, SAY, out, 'tea', 1, 1); daily(r, SAY, out, 'drain', 1, 2);
    // the range, and Vesalius. Banked, it keeps a red heart and he sleeps on its warm end; stoked, he goes down and sulks
    const BANK = 0.35, stoked = () => r.on.fire > 0.6; let shooed = false, backT = 0; if (st.stoked != null || !saved('kitchen')) r.on.fire = st.stoked ? 1 : BANK;
    const cat = first => { const dn = stoked() || shooed; swapIn(r, SAY, first, 'cat', dn ? 'cat-down' : 'cat-up', dn ? 'Vesalius, the cat, on the floor' : 'Vesalius, the cat, asleep on the warm end of the range. Tap to shoo him off', () => W.cat()); }; cat(out);
    r.onset = (src, v) => { if (src !== 'fire') return; const was = !!st.stoked; st.stoked = v > 0.6; save(); if (was !== st.stoked) cat(null); };
    W.range = () => { const up = !stoked(); set('fire', up ? 1 : BANK);
      if (up) { later(() => { tone(620, 0.12, 'triangle', 0.03, 900); tone(90, 0.15, 'sine', 0.04); }, 250); noise(0.5, 300, 0.12); later(() => noise(1.4, 700, 0.05), 300); say(pick('rngu', ['Coal on, damper open. Hear it roar? It eats more than the lodgers.', 'Stoked. The oven bakes bread. It’s for other things too, at low heat, for a long time.'])); }
      else { noise(0.6, 500, 0.06); say(pick('rngd', ['Banked down for the night. It keeps a little red heart in there, always.', 'Damper shut. The cat will complain.'])); } };
    W.cat = () => {
      if (!stoked() && !shooed) { shooed = true; tone(90, 0.5, 'sawtooth', 0.025, 50); cat(null); say(pick('shoo', ['Off! He goes, but slowly, so you know it was his idea.', 'Down he jumps. He’ll sit by the dresser and stare at you until you feel it.', 'Shooed. He lands without a sound and washes a paw at you.']));
        clearTimeout(backT); tm.push(backT = setTimeout(() => { if (R !== r) return; shooed = false; if (!stoked()) cat(null); }, 30000)); return; }
      tone(70, 0.9, 'sawtooth', 0.02, 60);
      if (stoked()) { say(pick('catd', ['Down on the floor, sulking. He likes the range warm, not on fire.', 'He’ll be back up the moment it’s banked. He keeps an eye on it.'])); return; }
      const h = clockNow().hour; say(h < 6 ? pick('catn', ['He says he hasn’t eaten. It’s after midnight. He has. Rule three.', 'Don’t. He’s had two suppers and a moth.']) : pick('catfl', ['He’s on the floor, sulking. Give him a minute and he’ll be back up.', 'Not speaking to you. He’ll be back on the range when you’re not looking.', 'Vesalius. Named for the anatomist. He has opinions about bones too, mostly that they’re for him.'])); };
    // steam: from the kettle's spout, and off the sink when the water is hot
    const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), l = g.createRadialGradient(32, 32, 2, 32, 32, 31); l.addColorStop(0, 'rgba(255,255,255,.9)'); l.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = l; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); r.disposables.push(t); return t; })();
    const cloud = (k, at, size, n) => { const P = Array.from({ length: n }, (_, i) => { const m = put(k + i, new THREE.PlaneGeometry(size, size), at, null, 0, { map: soft }); r.props[r.props.length - 1].turn = true; m.renderOrder = 4; m.userData.at = i / n; return m; }), base = Y(at); let run = 0;
      const drift = (d, lv) => P.forEach((m, i) => { const t = m.userData.at = (m.userData.at + d) % 1; m.position.set(base.x + (i % 2 ? 1 : -1) * t * size * 0.3, base.y + t * size * 2.4, base.z); m.scale.setScalar(0.35 + t * 0.95); m.material.opacity = 0.42 * lv * Math.sin(Math.PI * t); });
      return ms => { const me = ++run; P.forEach(m => { m.visible = true; }); r.weights(); if (quiet) { drift(0, 1); draw(); later(() => { P.forEach(m => { m.visible = false; }); draw(); }, ms); return; }
        const t0 = performance.now(); let last = t0; (function go(t) { if (R !== r || me !== run) return; const k = (t - t0) / ms; if (k >= 1) { P.forEach(m => { m.visible = false; }); draw(); return; } if (t - last > 45) { drift((t - last) / 1700, Math.min(1, k * 8, (1 - k) * 4)); last = t; draw(); } requestAnimationFrame(go); })(t0); }; };
    const kettleSteam = cloud('ksteam', S.steam, 0.16, 5); let boiling = false;
    W.kettle = () => { if (!stoked()) { tone(300, 0.2, 'triangle', 0.02); say(pick('ktlc', ['Cold. The range is banked down. Stoke it first.', 'Nothing boils on a banked range. Not even tempers.'])); return; } if (boiling) return; boiling = true; water(1.5, 600, 0.03); say('On to boil. Give it a moment.');
      later(() => { kettleSteam(9000); tone(1400, 2.2, 'sine', 0.03, 1900); later(() => tone(1900, 1.2, 'sine', 0.025, 2100), 2000); say(pick('ktl', ['There she blows. Tea’s in the pantry cabinet in your room.', 'Boiled. This kettle is for emergencies, and for the cat.', 'Whistling. Take it off before Atticus complains about the noise. He will.'])); later(() => { boiling = false; }, 9000); }, 3500); };
    // the sink: a hot tap and a cold one, a basin that fills, a plug
    const [bx, by, bz, ba, bb, fl] = S.basin, rr = 0.05, shape = new THREE.Shape(); shape.moveTo(-ba + rr, -bb); shape.lineTo(ba - rr, -bb); shape.quadraticCurveTo(ba, -bb, ba, -bb + rr); shape.lineTo(ba, bb - rr); shape.quadraticCurveTo(ba, bb, ba - rr, bb); shape.lineTo(-ba + rr, bb); shape.quadraticCurveTo(-ba, bb, -ba, bb - rr); shape.lineTo(-ba, -bb + rr); shape.quadraticCurveTo(-ba, -bb, -ba + rr, -bb);
    const flat = new THREE.ShapeGeometry(shape, 6); flat.rotateX(-Math.PI / 2); const top = fl + (bz - fl) * 0.62, pool = put('pool', flat, [bx, by, top], [0.34, 0.62, 0.62], 0.5, { envMap: r.cubeRT.texture, combine: THREE.MixOperation, reflectivity: 0.3 }), level = k => { pool.position.y = fl + 0.006 + (top - fl - 0.006) * k; pool.material.opacity = 0.28 + 0.26 * k; };
    const jets = S.spouts.map(([x, y, z], i) => put('jet' + i, new THREE.CylinderGeometry(0.0062, 0.0078, 1, 9), [x, y, (z + fl) / 2], [0.95, 1.05, 1.1], 0.55)), fall = (i, to) => { const z = S.spouts[i][2] - 0.012, l = z - to; jets[i].scale.y = l; jets[i].position.y = to + l / 2; }, sinkSteam = cloud('ssteam', [bx, by, bz - 0.12], 0.34, 5);
    const pilot = r.solids.find(o => o.userData.stuff === 'glow_fire_pilot'); const heater = () => { if (pilot) pilot.visible = !!st.gey; draw(); }; heater(); level(1); pool.visible = !!st.sink; let busyTap = false;
    const run = i => { if (busyTap) return; if (st.sink) { say(pick('sinkfull', ['It’s full. Pull the plug first.', 'Any more and it’s the floor’s turn.'])); return; } busyTap = true; const hot = i === 0 && !!st.gey; tone(520, 0.12, 'square', 0.012, 380); water(3.4, hot ? 1500 : 1900, 0.12); jets[i].visible = pool.visible = true; level(0); r.weights();
      over(3400, k => { level(k); fall(i, pool.position.y); }, () => { jets[i].visible = false; st.sink = 1; save(); busyTap = false; if (hot) sinkSteam(7000); draw(); }); say(i === 1 ? pick('tapc', KITCHEN.tapcold) : hot ? pick('taph', KITCHEN.taphot) : pick('taphc', KITCHEN.taphotout)); };
    W.taphot = () => run(0); W.tapcold = () => run(1);
    const arm = (k, at, h, o) => { const p = stand3(r, SAY, { k, at: [at[0], at[1], at[2] - (quiet ? 0 : h)], h, shape: 300 / 640, pics: [['assets/rooms/kitchen-tentacle.png?v=1', 0, 0, 1, 1]], label: o.label || '', use: o.use || (() => {}) }), m = r.props.find(q2 => q2.k === k).mesh, y0 = at[2]; let sway = !quiet, jig = 0;       // one great arm: up out of the hole, swaying, and down again. What is below the floor of the sink, or the flags, is hidden by them
      if (!quiet) { over(900, e => { m.position.y = y0 - h * (1 - (1 - (1 - e) ** 3)); }); const t0 = performance.now(); (function wave(t) { if (R !== r || !sway || !r.props.some(q2 => q2.k === k)) return; m.rotation.z = 0.07 * Math.sin((t - t0) / 420) + jig * Math.sin(t / 48); draw(); requestAnimationFrame(wave); })(t0); }
      p.mesh = m; p.shake = v => { jig = v; }; p.dip = (below, done) => over(650, e => { m.position.y = y0 - h * 0.97 * e * e; }, () => { below(); later(() => over(800, e => { m.position.y = y0 - h * 0.97 * (1 - e) ** 3; }, done), 450); });
      p.down = done => { sway = false; const y1 = m.position.y; over(700, e => { m.position.y = y1 - h * e * e; }, () => { takeAway(r, k); if (done) done(); }); }; p.box = new THREE.Box3(Y([at[0] - 0.16, at[1] + 0.12, at[2]]), Y([at[0] + 0.16, at[1] - 0.12, at[2] + h])); return p; };
    const taken = (thing, where) => { let t = HOUSEHOLD.kept('pec-lodger-took'), l = HOUSEHOLD.kept('pec-lodger'); t = Array.isArray(t) ? t : []; l = Array.isArray(l) ? l : []; t.push([thing, Date.now()]); l.push([where, Date.now()]); HOUSEHOLD.keep('pec-lodger-took', t.slice(-12)); HOUSEHOLD.keep('pec-lodger', l.slice(-30)); };
    W.sink = () => { if (busyTap) return; if (!st.sink) { run(1); return; } busyTap = true; water(2.4, 800, 0.14, true); st.sink = 0;
      const done = () => { pool.visible = false; busyTap = false; draw(); };
      if (chance === 'sink' || ((!st.tent || Math.random() < 0.4) && !quiet)) { st.tent = 1; save(); const thing = KITCHEN.spread[spread][1]; taken(thing, 'sink'); tone(70, 1.4, 'sawtooth', 0.03, 45); over(1200, k => level(1 - k), () => { pool.visible = false; draw(); }); const a = arm('sinkarm', [bx, by, fl], 0.72, {}); r.weights(); later(() => a.down(done), 3000); say('Plug out, and the water goes, and something comes up the other way. It takes ' + thing + ' off the table and goes back down with it. The Lodger Below. It always gives things back, eventually. Check the drain in the yard.'); return; }
      save(); over(2400, k => level(1 - k), done); say(pick('sinkd', ['Plug out. It goes to the drain, then the sewer, then the harbour. Everything in Boston ends up in the harbour.', 'Empty. Rinse the jar before you put it back.'])); };
    W.heater = () => { st.gey = !st.gey; save(); if (st.gey) { tone(70, 0.3, 'sawtooth', 0.05, 40); later(() => { noise(0.9, 500, 0.12); heater(); }, 220); say(pick('kgey', KITCHEN.heateron)); } else { noise(0.4, 900, 0.05); heater(); say(pick('kgeyo', KITCHEN.heateroff)); } };
    // the drain in the floor (Marie, 31 Dec: "Tentacles should come out of there sometimes"): about one visit in five, a little after you come in, or if you stand there tapping it
    // and it may be fed (Marie, 1 Jan: "can we offer tidbits of the food to the tentacle when it comes up?"): tap it, and choose something off the table. It holds it in its curl; then it goes down with it, or hands it back. Three things, and it pays
    const TB = KITCHEN.tidbits, D = S.floordrain; let up = null, leave = 0, ate = 0, given = [], busyArm = false, sheet = null, held = null, booked = false;
    const bit = id => { const c = document.createElement('canvas'); c.width = c.height = TB.tile; const t = new THREE.CanvasTexture(c), g = new THREE.PlaneGeometry(0.165, 0.165), m = new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.04, depthWrite: false }), b = new THREE.Mesh(g, m), n = TB.sheet.indexOf(id); t.colorSpace = THREE.SRGBColorSpace; b.renderOrder = 3; r.disposables.push(t, g, m);
      (sheet = sheet || loadImg('assets/rooms/tidbits.webp?v=2')).then(i => { if (r.disposed) return; c.getContext('2d').drawImage(i, n % TB.cols * TB.tile, Math.floor(n / TB.cols) * TB.tile, TB.tile, TB.tile, 0, 0, TB.tile, TB.tile); t.needsUpdate = true; draw(); }).catch(() => {}); return b; };
    const lit = u => u.mesh.material.color.clone().multiplyScalar(1.7);      // held up where it can be seen
    const CURL = new THREE.Vector3(0.016, 0.552, 0.006), fly = (b, from, to, arc, done) => over(900, k => { const e = k * k * (3 - 2 * k); b.position.lerpVectors(from, to, e); b.position.y += arc * Math.sin(Math.PI * k); }, done);
    const goodbye = words => { if (!up) return; const u = up; up = held = null; clearTimeout(leave); u.down(); if (words) say(words); };
    const wait = ms => { clearTimeout(leave); tm.push(leave = setTimeout(() => { if (R !== r || !up) return; if (busyArm || document.querySelector('.pb-card')) { wait(12000); return; } goodbye(ate ? TB.left : KITCHEN.drainleft); }, ms)); };
    // the rent lies by the drain till you pick it up, this visit or another; then it's in the dresser, with the rest of what the Lodger has paid (Marie, 2 Jan: "what happens to the spoon since I can't pick it up?")
    const paid = () => { const l = HOUSEHOLD.kept('pec-rent'); return (Array.isArray(l) ? l : []).filter(n => TB.rent[n]); }, kept = () => { const l = paid(); if (st.lying) { const i = l.lastIndexOf(st.lying); if (i >= 0) l.splice(i, 1); } return l; }, SPOT = [D[0] - 0.24, D[1] - 0.02, 0];
    const pictured = ids => document.querySelectorAll('.pb-card .pick button').forEach((b, i) => { if (!ids[i]) return; const e = document.createElement('span'), n = TB.sheet.indexOf(ids[i]), z = 46; e.setAttribute('aria-hidden', 'true'); e.style.cssText = `flex:none;width:${z}px;height:${z}px;margin-right:.7rem;background:url(assets/rooms/tidbits.webp?v=2) -${n % TB.cols * z}px -${Math.floor(n / TB.cols) * z}px / ${TB.cols * z}px auto`; b.style.display = 'flex'; b.style.alignItems = 'center'; b.prepend(e); });
    const china = SAY.dresser, drawer = () => { const l = kept(); if (!l.length) { say(pick('dresser', china[1])); return; } const ids = [...new Set(l)], cap = x => x[0].toUpperCase() + x.slice(1); tone(190, 0.25, 'sawtooth', 0.012, 130); HOUSEHOLD.card('The rent drawer', ids.map(n => { const c = l.filter(x => x === n).length; return [cap(TB.rent[n][0]) + (c > 1 ? ' (' + c + ' of them now)' : ''), () => say(TB.rent[n][1])]; }), { list: 'ul', head: TB.drawer, foot: pick('dresser', china[1]) }); pictured(ids); };
    const dresser = () => { const L = kept().length ? 'The dresser, with the good china, and a drawer for what the Lodger pays. Tap to open it' : china[0]; SAY.dresser = [L, drawer]; [...$('pb-list').children].forEach(b => { if (b.dataset.k === 'dresser') b.textContent = L; }); }; dresser();
    const lie = (n, b) => { const spot = Y(SPOT), g = new THREE.Group(), [what, words, put_] = TB.rent[n]; takeAway(r, 'rent'); b.position.set(0, 0, 0); b.rotation.x = -0.95; g.position.copy(spot).setY(spot.y + 0.045); g.material = b.material; g.add(b); scene.add(g); r.props.push({ k: 'rent', mesh: g, at: [SPOT[0], SPOT[1], 0.05], turn: true }); let got = false;
      SAY.rent = ['What the tentacle left by the drain: ' + what + '. Tap to pick it up', () => { if (got) return; got = true; st.lying = ''; save(); dresser(); tone(1300, 0.12, 'triangle', 0.02); say(put_); const from = g.position.clone(), to = camera.position.clone().add(new THREE.Vector3(0, -0.22, -0.45).applyQuaternion(camera.quaternion)); over(750, k => { const e = k * k * (3 - 2 * k); g.position.lerpVectors(from, to, e); g.scale.setScalar(1 - 0.55 * e); }, () => { takeAway(r, 'rent'); tone(190, 0.2, 'sawtooth', 0.012, 130); }); }];
      return { k: 'rent', id: 'rent', box: new THREE.Box3(Y([SPOT[0] - 0.07, SPOT[1] + 0.07, 0]), Y([SPOT[0] + 0.07, SPOT[1] - 0.07, 0.12])) }; };
    if (TB.rent[st.lying]) { const b = bit(st.lying); b.material.color.setScalar(0.8); out.push(lie(st.lying, b)); }
    const rent = () => { const L = paid(), ids = Object.keys(TB.rent), n = ids[L.length % ids.length], [what, words] = TB.rent[n]; L.push(n); HOUSEHOLD.keep('pec-rent', L.slice(-60)); st.lying = n; save(); dresser(); const b = bit(n), u = up; say(TB.full);
      u.dip(() => { b.position.copy(CURL); b.material.color = lit(u); u.mesh.add(b); tone(70, 0.8, 'sawtooth', 0.025, 50); }, () => { const spot = Y(SPOT); u.mesh.updateMatrixWorld(); fly(b, CURL.clone(), u.mesh.worldToLocal(spot.clone().setY(spot.y + 0.05)), 0.05, () => {
        u.mesh.remove(b); bring(r, lie(n, b)); tone(1500, 0.18, 'triangle', 0.03, 1100); say(TB.pays.replace('%', what) + ' ' + words + ' ' + TB.pickup); busyArm = false; later(() => goodbye(''), 2200); }); }); };
    // and now and then it chooses for itself: a cookbook off the shelf, held open at a real page (Marie, 2 Jan: "maybe the tentacle can sometimes select a recipe or a cookbook")
    const choose = asked => { if (!up || busyArm || held) return; busyArm = booked = true; clearTimeout(leave); const u = up, b = bit('book'), bk = TB.books[q.get('page')] || pick('lodgerbook', TB.books); b.scale.setScalar(1.55); say(asked ? TB.asked : TB.fetch); tone(110, 0.5, 'sine', 0.04, 60);
      later(() => u.dip(() => { b.position.set(CURL.x, CURL.y + 0.055, -0.004); b.renderOrder = u.mesh.renderOrder - 0.5; b.material.color = lit(u);      // behind the curl, which grips it by the foot
        u.mesh.add(b); water(0.6, 240, 0.06, true); }, () => { held = { b, bk }; busyArm = false; noise(0.12, 2600, 0.03); say(TB.brings); wait(40000); if (asked) later(page, quiet ? 60 : 1500); }), quiet ? 60 : 900); };
    const page = () => { if (!up || !held || document.querySelector('.pb-card')) return; const [book, at, url, words] = held.bk; HOUSEHOLD.card('The Lodger has a request', [[TB.reshelve, () => { if (!up || !held || busyArm) return; busyArm = true; clearTimeout(leave); const u = up, b = held.b; held = null; say(TB.back); u.dip(() => { u.mesh.remove(b); tone(110, 0.5, 'sine', 0.05, 55); }, () => { busyArm = false; wait(26000); }); }]], { list: 'ul', head: at + ', in ' + book + '.', link: ['Read it free at ' + (/gutenberg/.test(url) ? 'Project Gutenberg' : 'the Internet Archive'), url], foot: words });
      const c = document.querySelector('.pb-card > div'), a = c.querySelector('a.go'), f = c.querySelector('.foot'); a.target = '_blank'; a.rel = 'noopener'; c.insertBefore(f, c.querySelector('ul')); c.insertBefore(a, c.querySelector('ul')); };
    const give = id => { if (!up || busyArm) return; busyArm = true; clearTimeout(leave); given.push(id); const u = up, [, how, words] = TB.say[id], b = bit(id), x = r.info.loose['spread-' + spread].box; b.material.color = lit(u); u.mesh.updateMatrixWorld(); const from = u.mesh.worldToLocal(Y([(x[0] + x[1]) / 2, (x[2] + x[3]) / 2, x[4] + 0.08])); b.position.copy(from); u.mesh.add(b); draw(); tone(240, 0.5, 'sine', 0.02, 420);
      fly(b, from, CURL, 0.22, () => { say(words);
        if (!how) { u.shake(0.05); tone(150, 0.35, 'sawtooth', 0.02, 110); later(() => { u.shake(0); u.mesh.updateMatrixWorld(); fly(b, CURL.clone(), from, 0.16, () => { u.mesh.remove(b); busyArm = false; draw(); wait(26000); }); }, 1100); return; }
        ate++; st.fed = (st.fed || 0) + 1; save(); later(() => { if (how === 1) [0, 130, 300].forEach(t => later(() => noise(0.07, 1700, 0.07), t)); u.dip(() => { u.mesh.remove(b); tone(110, 0.5, 'sine', 0.05, 55); water(0.6, 240, 0.06, true); }, () => { if (ate >= 3) later(rent, quiet ? 60 : 2600); else { busyArm = false; wait(26000); } }); }, quiet ? 60 : 900); }); };
    const offer = () => { if (!up || busyArm) return; if (held) { page(); return; } st.offered = 1; save(); const L = TB.of[spread].filter(id => !given.includes(id)); if (!L.length && booked) { say(TB.nomore); return; }
      HOUSEHOLD.card('Something for the Lodger', L.map(id => [TB.say[id][0], () => give(id)]).concat(booked ? [] : [[TB.ask, () => choose(true)]]).concat([['Nothing. Send it back down', () => { if (busyArm) return; tone(60, 0.6, 'sine', 0.05, 40); water(1.1, 260, 0.1, true); goodbye(pick('drdn', KITCHEN.draindown)); }]]), { list: 'ul', head: ate ? TB.more : TB.head });
      pictured(booked ? L : [...L, 'book']); };
    const rise = () => { if (up || busyTap) return; ate = 0; given = []; busyArm = booked = false; held = null; const u = up = arm('drainarm', [D[0], D[1], 0], 0.62, { label: 'A tentacle, up through the drain in the floor. Tap to offer it something to eat', use: offer }); bring(r, up); tone(80, 1, 'sawtooth', 0.03, 50); noise(0.25, 2400, 0.05); say(st.fed ? pick('drag', TB.again) : pick('drup', KITCHEN.drainup)); if (!st.offered) later(() => { if (up === u && !st.offered) say(TB.hint); }, 6500); wait(26000); if (chance === 'book' || (st.fed && !quiet && Math.random() < 0.35)) later(() => { if (up === u && !ate && !document.querySelector('.pb-card')) choose(false); }, quiet ? 300 : 5200); };
    let prod = 0; W.floordrain = () => { if (up) return; tone(900, 0.08, 'square', 0.02); if (++prod >= 3 && !quiet) { prod = 0; rise(); return; } say(pick('drain', KITCHEN.drain)); };
    if (chance === 'drain' || chance === 'book') later(rise, 400); else if (!quiet && Math.random() < (st.fed ? 0.35 : 0.2)) later(rise, 9000 + Math.random() * 14000);
    // the bells: each swings on its own spring; now and then one rings by itself
    const swing = (k, big) => { const n = r.loose['bell-' + k]; if (!n || quiet) return; const t0 = performance.now(), z0 = n.userData.z0 == null ? (n.userData.z0 = n.rotation.z) : n.userData.z0, me = n.userData.run = (n.userData.run || 0) + 1; (function go(t) { if (R !== r || n.userData.run !== me) return; const s = (t - t0) / 1000; n.rotation.z = z0 + (s < 2.6 ? big * Math.exp(-s * 1.5) * Math.sin(s * 15) : 0); draw(); if (s < 2.6) requestAnimationFrame(go); })(t0); };
    const ring = (k, still_) => { swing(k, 0.5); const f = k === 8 ? 1180 : 1500 + k * 70; for (let i = 0; i < (k === 8 ? 5 : 3); i++) later(() => { tone(f, 0.9, 'triangle', 0.022); tone(f * 2.7, 0.35, 'sine', 0.006); }, i * 170); if (!still_) say(pick('bell' + k, KITCHEN.bells[k][1])); };
    KITCHEN.bells.forEach((b, k) => { const id = 'bell' + k, x = r.info.loose['bell-' + k].box; SAY[id] = [k === 8 ? 'The ninth bell on the bell board. Its plaque is painted over' : 'The bell board: the bell for ' + b[0], () => ring(k)]; out.push({ k: id, id, box: new THREE.Box3(Y([x[0], x[3], 2.53]), Y([x[1], x[2] - 0.03, x[5]])) }); });
    if (chance === 'bell' || (!quiet && !chance && Math.random() < 0.45)) later(() => { if (up) return; const k = Math.random() < 0.12 ? 8 : Math.floor(Math.random() * 8); ring(k, true); later(() => say(k === 8 ? 'Did you hear that? Don’t look at the board. Look at me.' : 'There goes ' + KITCHEN.bells[k][0] + '. Nobody here rang it. Nobody here ever does.'), 900); }, 5000 + Math.random() * 7000);
    // the dumbwaiter: a box on ropes behind the half-open hatch
    const [dx, dy, dz, dw, dh] = S.dw, box_ = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 192; const g = c.getContext('2d'); g.fillStyle = '#5d3f24'; g.fillRect(0, 0, 256, 192); for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${i % 2 ? '30,17,8' : '150,108,66'},${0.05 + (i * 37 % 10) / 130})`; g.fillRect((i * 83) % 256 - 30, (i * 53) % 192, 40 + (i * 29) % 90, 1); } for (let y = 48; y < 192; y += 48) { g.fillStyle = '#1c1009'; g.fillRect(0, y - 1, 256, 3); } g.fillStyle = '#6d4b2c'; [[0, 0, 22, 192], [234, 0, 22, 192]].forEach(b => { g.fillRect(...b); }); g.fillStyle = '#22140b'; [[22, 0, 3, 192], [231, 0, 3, 192]].forEach(b => g.fillRect(...b)); [[11, 22], [11, 168], [245, 22], [245, 168]].forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 3.4, 0, 7); g.fill(); }); const s = g.createLinearGradient(0, 0, 0, 192); s.addColorStop(0, 'rgba(8,4,2,.92)'); s.addColorStop(0.45, 'rgba(8,4,2,.5)'); s.addColorStop(1, 'rgba(8,4,2,.25)'); g.fillStyle = s; g.fillRect(0, 0, 256, 192); const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; r.disposables.push(x); return x; })(),
      crate = put('crate', new THREE.PlaneGeometry(dw * 0.92, dh * 0.8), [dx, dy, dz], null, 1, { map: box_, transparent: false, depthWrite: true }); crate.rotation.y = Math.PI; crate.visible = true; let tug = false; const ride = k => { crate.position.y = dz - dh * 0.06 + dh * 1.9 * k; crate.visible = k < 0.55; }; ride(0);
    const send = i => { if (tug) return; tug = true; say('Creak… creak… creak…'); if (i === 'ring') { tone(1500, 0.5, 'sine', 0.04); later(() => tone(1500, 0.5, 'sine', 0.04), 400); } [0, 1, 2, 3].forEach(n => later(() => tone(150 + n * 10, 0.3, 'sawtooth', 0.012, 110), 300 + n * 450)); over(1000, ride, () => later(() => over(900, k => ride(1 - k)), 200));
      later(() => { tug = false; tone(120, 0.2, 'square', 0.03); const one = l => l[Math.floor(Math.random() * l.length)]; say(i === 'ring' || Math.random() < 0.12 ? (i === 'ring' ? '' : 'Before it comes back, something else comes down instead. ') + one(KITCHEN.dwdown) : one(KITCHEN.dw[i][1])); }, 2300); };
    W.dumbwaiter = () => { tone(160, 0.7, 'sawtooth', 0.015, 120); HOUSEHOLD.card('The dumbwaiter', KITCHEN.dw.map((d, i) => ['Send up: ' + d[0], () => send(i)]).concat([['Ring the bell', () => send('ring')]]), { list: 'ul', head: 'A box on ropes that goes up to the rooms. Put something in, give it a tug, and see what comes down. Or ring the bell.' }); };
    W.icebox = () => { creak(); fridge(); };
    // Keeping House: Vesalius's dish by the range
    const K = window.PeculiariumKeeping; if (K && K.dish && HOUSEHOLD.keeping()) { let filled = false; const [px, py] = S.dish, c = document.createElement('canvas'); c.width = 128; c.height = 96; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; r.disposables.push(t); const g = c.getContext('2d'), paint = () => { g.clearRect(0, 0, 128, 96); const e = (x, y, a, b, col) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, a, b, 0, 0, 7); g.fill(); }; e(64, 74, 60, 18, 'rgba(0,0,0,.35)'); g.fillStyle = '#c9b48a'; g.beginPath(); g.moveTo(8, 42); g.lineTo(22, 78); g.lineTo(106, 78); g.lineTo(120, 42); g.fill(); e(64, 78, 42, 9, '#b8a27a'); e(64, 42, 56, 19, '#e4d5ae'); e(64, 44, 48, 14, '#8d7a55'); if (filled) { e(58, 42, 30, 8, '#9a5a3a'); e(76, 40, 16, 6, '#b87a52'); } t.needsUpdate = true; }; paint();
      const m = put('dish', new THREE.PlaneGeometry(0.2, 0.15), [px, py, 0.065], null, 1, { map: t }); m.visible = true; r.props[r.props.length - 1].turn = true; SAY.dish = ['Vesalius’s dish, by the range', () => { const x = K.dish(filled); if (!x) { say(pick('dish', ['His dish. Empty, which is the natural state of a cat’s dish.', 'Vesalius eats at six and at ten, and at any other time he can arrange.'])); return; } say(x); filled = true; paint(); draw(); }]; out.push({ k: 'dish', id: 'dish', box: new THREE.Box3(Y([px - 0.11, py + 0.11, 0]), Y([px + 0.11, py - 0.11, 0.14])) }); }
  }
  /* the icebox, standing open: a picture with a button over each thing in it, and the thing itself to turn in your hand. What is in it changes on Mondays and Thursdays (Marie, 31 Dec: "a couple of times a week") */
  /* ---------- the glasshouse's working things (1 Jan 2027): watering, feeding and misting, the seeds in the tray, the lantern for the tunnels, and the great arm. Kept in `pec-glass`, as the
     picture glasshouse kept them: { w: day watered, f: day fed, sown: [[seed, day sown], ...] }. Nothing dies; plants only sulk. ---------- */
  function glasshouse(r, SAY, out) {
    const gs = HOUSEHOLD.kept('pec-glass'), save = () => HOUSEHOLD.keep('pec-glass', gs), S = r.info.spots, { tone, noise, water } = HOUSEHOLD, W = r.works = {}, quiet = calm || still, tm = r.timers = [], later = (f, ms) => tm.push(setTimeout(() => { if (R === r) f(); }, ms)), today = Math.floor(Date.now() / 864e5), thirsty = () => !gs.w || today - gs.w >= 2;
    // the arm: it sways a little when you come in and now and then after; touched, it makes a grab
    const arm = r.loose.tentacle, x = r.info.loose.tentacle.box; let busy = 0;
    const move = (ms, f) => { if (!arm || quiet) return; const me = ++busy, t0 = performance.now(); (function go(t) { if (R !== r || me !== busy) return; const k = Math.min(1, Math.max(0, (t - t0) / ms)); f(k, (t - t0) / 1000); draw(); if (k < 1) requestAnimationFrame(go); else arm.rotation.set(0, 0, 0); })(t0); };
    const sway = () => move(7000, (k, t) => { const e = Math.sin(Math.PI * k); arm.rotation.set(0.035 * e * Math.sin(t * 1.3), 0.06 * e * Math.sin(t * 0.7), 0.055 * e * Math.sin(t * 1.05 + 0.6)); });
    const grab = () => move(1500, k => { const e = k < 0.16 ? k / 0.16 : Math.pow(1 - (k - 0.16) / 0.84, 1.6), j = e * (1 + 0.12 * Math.sin(k * 40)); const dx = pos.x - S.tent[0], dz = pos.z + S.tent[1], l = Math.hypot(dx, dz) || 1; arm.rotation.set(0.42 * j * dz / l, 0, -0.42 * j * dx / l); });
    if (!quiet) { later(sway, 1800); tm.push(setInterval(() => { if (R === r && !document.hidden) sway(); }, 24000)); }
    W.arm = () => { grab(); tone(80, 0.8, 'sawtooth', 0.025, 50); say(pick('tent', TENT)); };
    if (x) { SAY.arm = ['A great tentacle, standing up out of its urn: do not feed', W.arm]; out.push({ k: 'arm', id: 'arm', box: new THREE.Box3(Y([x[0], x[3], x[4]]), Y([x[1], x[2], x[5]])) }); }
    // tending
    W.can = () => { water(2.4, 2600, 0.1); if (!thirsty()) { say('They’ve had plenty. Drown a belladonna and it sulks for a week.'); return; } gs.w = today; save(); say(pick('wat', ['Rainwater, from the butt by the door. The foxgloves perk up; the mandrake pretends it didn’t need it.', 'Watered. The tentacled one gets something else. Don’t ask what.'])); };
    W.bonemeal = () => { if (gs.f && today - gs.f < 3) { say('Fed already. Too much bone meal and the roses start asking for more.'); return; } gs.f = today; save(); noise(0.6, 600, 0.05); say('Bone meal, from downstairs. Ground fine. I don’t tell the roses where it came from, and they don’t ask.'); };
    if (thirsty()) later(() => { if (thirsty()) say('The foxgloves are drooping. The watering can is by the bench.'); }, 4000);
    const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), l = g.createRadialGradient(32, 32, 2, 32, 32, 31); l.addColorStop(0, 'rgba(255,255,255,.9)'); l.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = l; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); r.disposables.push(t); return t; })(), fb = r.info.taps.ferns;
    const puffs = [0, 1, 2, 3, 4].map(i => { const at = [(fb[0] + fb[1]) / 2 - 0.1, fb[2] + (fb[3] - fb[2]) * (0.2 + 0.15 * i), fb[4] + (fb[5] - fb[4]) * 0.68], g = new THREE.PlaneGeometry(0.34, 0.34), m = new THREE.MeshBasicMaterial({ map: soft, transparent: true, opacity: 0, depthWrite: false }), mesh = new THREE.Mesh(g, m); mesh.position.copy(Y(at)); mesh.visible = false; mesh.renderOrder = 4; r.disposables.push(g, m); scene.add(mesh); r.props.push({ k: 'mist' + i, mesh, at, turn: true }); return mesh; });
    W.ferns = () => { noise(0.8, 4000, 0.03); if (!quiet) { const t0 = performance.now(), y0 = Y([0, 0, fb[4] + (fb[5] - fb[4]) * 0.68]).y; puffs.forEach(m => { m.visible = true; }); r.weights(); (function go(t) { if (R !== r) return; const k = (t - t0) / 2600; puffs.forEach((m, i) => { const q = Math.min(1, Math.max(0, k * 1.5 - i * 0.1)); m.material.opacity = 0.34 * Math.sin(Math.PI * q); m.position.y = y0 - q * 0.16; m.scale.setScalar(0.5 + q * 0.7); m.visible = q > 0 && q < 1; }); draw(); if (k < 1) requestAnimationFrame(go); })(t0); }
      say(pick('mist', ['Misted. Fern madness, they called it in the 1850s: every parlor in Boston had a case like this.', 'They like it damp and dim. So do I.'])); };
    W.mandrake = () => { tone(900, 0.6, 'sawtooth', 0.02, 1400); say(MANDRAKE); };
    // what has been sown, coming up in the tray: a pinch of turned soil, a pair of leaves after a day, a young plant after three
    const [tx0, tx1, ty0, ty1, tz] = S.tray, rowed = []; const sprout = (age, seed) => {
      const P = [], leaf = (x0, y0, z0, a, up, l, w) => { const dx = Math.cos(a), dz = Math.sin(a), ex = x0 + dx * l, ez = z0 + dz * l, mx = x0 + dx * l * 0.5, mz = z0 + dz * l * 0.5, my = y0 + up * l * 0.6, ey = y0 + up * l * 0.75, A = [x0, y0, z0], B = [mx - dz * w, my, mz + dx * w], C = [ex, ey, ez], D = [mx + dz * w, my, mz - dx * w]; P.push(...A, ...B, ...C, ...A, ...C, ...D); };
      if (age < 1) for (let i = 0; i < 7; i++) leaf(0, 0, 0, i * 0.9 + seed, 0.35, 0.016, 0.009);
      else { const h = age < 3 ? 0.03 : 0.085, n = age < 3 ? 2 : 9; for (let i = 0; i < 3; i++) { const a = i * 2.1; P.push(Math.cos(a) * 0.0018, 0, Math.sin(a) * 0.0018, Math.cos(a + 2.1) * 0.0018, 0, Math.sin(a + 2.1) * 0.0018, 0, h, 0); } for (let i = 0; i < n; i++) leaf(0, age < 3 ? h : h * (0.25 + 0.75 * i / n), 0, i * 2.4 + seed, 0.5, age < 3 ? 0.016 : 0.045 * (1.15 - 0.6 * i / n), age < 3 ? 0.006 : 0.012); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); return g; };
    const trayDraw = () => { rowed.splice(0).forEach(k => takeAway(r, k)); (gs.sown || []).slice(-6).forEach(([seed, d], i) => { const age = today - d, k = 'sown' + i, g = sprout(age, seed), m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), mesh = new THREE.Mesh(g, m), at = [tx0 + (tx1 - tx0) * (0.12 + 0.152 * i), (ty0 + ty1) / 2 + (i % 2 ? 0.05 : -0.05), tz]; mesh.position.copy(Y(at)); r.disposables.push(g, m); scene.add(mesh); r.props.push({ k, mesh, at, tint: age < 1 ? [0.07, 0.05, 0.035] : [[0.16, 0.34, 0.07], [0.1, 0.28, 0.08], [0.2, 0.36, 0.12]][seed % 3] }); rowed.push(k); }); if (r.weights) r.weights(); draw(); };
    trayDraw();
    W.cabinet = () => { tone(160, 0.4, 'sawtooth', 0.012, 120); const sown = (gs.sown || []).slice(-6), state = d => { const a = today - d; return a < 1 ? ' (just sown)' : a < 3 ? ' (a seedling)' : ' (up and growing)'; };
      HOUSEHOLD.card('The seed cabinet', SEEDS.map((sd, i) => [sd[1] + ' (' + sd[0] + ')', () => HOUSEHOLD.card(sd[1], [['Sow a few in the tray', () => { gs.sown = (gs.sown || []).concat([[i, today]]).slice(-6); save(); trayDraw(); tone(600, 0.2, 'triangle', 0.02); say('Sown. Water them, and give them a day or two. ' + (i === 0 ? 'Don’t be here when the mandrake comes up.' : 'They’ll come up when they’re ready, not when you are.')); }], ['Back to the cabinet', W.cabinet]], { list: 'ul', head: sd[0] + '. ' + sd[2] })]),
        { list: 'ul', head: 'Rare, medicinal and poisonous, a drawer for each. Pick one and sow it in the tray; come back over the next few days to see what comes up.' + (sown.length ? ' In the tray: ' + sown.map(([k, d]) => SEEDS[k][1] + state(d)).join(', ') + '.' : '') }); };
    W.tray = () => { const sown = (gs.sown || []).slice(-6); say(sown.length ? 'Yours: ' + sown.map(([k]) => SEEDS[k][1].toLowerCase()).join(', ') + '. Don’t breathe on them.' : pick('trayl', ['Bare soil, and plenty of patience. The seeds are in the cabinet.', 'Nothing in it yet. That’s what they always say about a fresh bed of earth.'])); };
    // the lantern for the tunnel walk (pec-lantern)
    let asked = false; W.lantern = () => { if (HOUSEHOLD.raw('pec-lantern') === '1') { say(pick('glantern', ['You have it already. Mind the wick, and mind what you point it at.', 'Paraffin. It keeps the frost off the belladonna on the bad nights. The tentacled one leans toward it.'])); return; }
      if (!asked) { asked = true; say('Paraffin. It keeps the frost off the belladonna on the bad nights. The tentacled one leans toward it. Tap it again if you mean to borrow it.'); return; } HOUSEHOLD.keep('pec-lantern', '1'); HOUSEHOLD.chime(); say('Take it, then. It wants to go below; lanterns do. Have it back before the frost.'); };
    W.vent = () => { creak(); say(pick('vent', ['It winds the roof lights open. Three turns for the ferns. Four and the crows come in.', 'Wind it back before the frost. I lost a whole shelf of henbane in 1934.'])); };
  }
  /* ---------- the laboratory's working things (1 Jan 2027): the Subject put together from what you have found, the jars of the works, the chalk tally, the coil's spark, the great lever ---------- */
  function laboratory(r, SAY, out) {
    const S = r.info.spots, { tone, noise, water } = HOUSEHOLD, W = r.works = {}, quiet = calm || still, tm = r.timers = [], later = (f, ms) => tm.push(setTimeout(() => { if (R === r) f(); }, ms)), f = HOUSEHOLD.kept('pec-specimens'), og = HOUSEHOLD.kept('pec-organs'), have = FRAME.filter(b => f[b[0]]), works = WORKS.filter(w => og[w[0]]);
    FRAME.forEach(([k]) => { const n = r.loose['bone-' + k]; if (n) n.visible = !!f[k]; }); WORKS.forEach(([k]) => { const n = r.loose['organ-' + k]; if (n) n.visible = !!og[k]; });
    // the tally, in chalk
    { const [x0, x1, z0, z1, y] = S.chalk, c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * (z1 - z0) / (x1 - x0)); const g = c.getContext('2d'), t = (w, px, yy, a = 0.86) => { g.font = px + 'px "IM Fell English", "Iowan Old Style", Georgia, serif'; g.fillStyle = `rgba(236,234,224,${a})`; g.textAlign = 'center'; g.fillText(w, 256, yy, 470); }, H = c.height;
      t('SUBJECT', 78, H * 0.16); g.strokeStyle = 'rgba(236,234,224,.6)'; g.lineWidth = 4; g.beginPath(); g.moveTo(92, H * 0.2); g.lineTo(420, H * 0.195); g.stroke(); t('Frame  ' + have.length + '/10', 60, H * 0.38); t('Works  ' + works.length + '/12', 60, H * 0.53); t('Coat  –', 60, H * 0.68); t(have.length === 10 ? 'Frame done.' : 'Bones upstairs.', 44, H * 0.88, 0.62);
      g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${0.1 + (i * 37 % 10) / 22})`; g.fillRect((i * 83.7) % 512, (i * 51.3) % H, 3, 1.4); }
      const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const q = new THREE.PlaneGeometry(x1 - x0, z1 - z0), m = new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false }), mesh = new THREE.Mesh(q, m), at = [(x0 + x1) / 2, y - 0.0015, (z0 + z1) / 2]; mesh.position.copy(Y(at)); mesh.renderOrder = 1; r.disposables.push(tx, q, m); scene.add(mesh); r.props.push({ k: 'tally', mesh, at, tint: [0.8, 0.8, 0.77] }); }
    // the twelve jars
    WORKS.forEach(([k, name], i) => { const id = 'jar-' + k; SAY[id] = ['A specimen jar labelled ' + (k === 'pineal' ? 'Seat of the s, crossed out' : name), () => { const Sb = window.PeculiariumSubject, ww = Sb && Sb.works ? Sb.works.find(x => x.organ === k) : null, outNow = ww && Sb.waiting().includes(ww), n = name.toLowerCase();
      say(og[k] ? 'The ' + n + '. Yours, safe in spirits.' : k === 'pineal' ? 'Misfiled. Somebody wrote “seat of the s…” on the label and I crossed it out. It arrives last.' : outNow ? 'Empty. The ' + n + ' came with ' + ww.ep + ' and it’s somewhere upstairs still. ' + ww.hint : ww ? 'Empty. The ' + n + ' arrives with ' + ww.ep + '.' : 'Empty. The ' + n + ' arrives with the season, with one of the episodes.'); }]; });
    W.subject = () => { const miss = FRAME.filter(b => !f[b[0]]); say(!have.length ? 'Nothing on the slab yet. The frame comes from the specimens: find the keyholes, and the bones come down here.' : miss.length ? 'The frame so far: ' + have.length + ' of 10. Still wanted: ' + miss.map(b => b[1]).join(', ') + '.' : pick('whole', ['The whole frame. Every bone accounted for. Now he needs the works.', 'A fine skeleton. You found every piece of him.'])); };
    // the spark: three crooked lines between the coil's balls, drawn again every few hundredths of a second; the lamp dips once while it jumps
    const [sx, sy, sz, gap] = S.spark, P = new Float32Array(3 * 2 * 9 * 3), pg = new THREE.BufferGeometry(), pa = new THREE.BufferAttribute(P, 3); pg.setAttribute('position', pa); const arc = new THREE.LineSegments(pg, new THREE.LineBasicMaterial({ color: new THREE.Color(2.2, 2.5, 4), toneMapped: false })), gg = new THREE.SphereGeometry(0.05, 12, 8), gm = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.6, 1.4), transparent: true, opacity: 0.25, depthWrite: false, blending: THREE.AdditiveBlending }), halo = new THREE.Mesh(gg, gm); arc.visible = halo.visible = false; arc.frustumCulled = false; halo.position.copy(Y([sx, sy, sz])); scene.add(arc, halo); r.disposables.push(pg, arc.material, gg, gm); r.props.push({ k: 'arc', mesh: arc, at: [sx, sy, sz], lit() {} }, { k: 'halo', mesh: halo, at: [sx, sy, sz], lit() {} });
    const crackle = () => { let n = 0; for (let a = 0; a < 3; a++) { let q = [0, 0]; for (let i = 0; i < 9; i++) { const nx = i === 8 ? [0, 0] : [(Math.random() - 0.5) * 0.022, (Math.random() - 0.35) * 0.026]; const u = Y([sx + q[0], sy - gap + 2 * gap * i / 9, sz + q[1]]), v = Y([sx + nx[0], sy - gap + 2 * gap * (i + 1) / 9, sz + nx[1]]); P.set([u.x, u.y, u.z, v.x, v.y, v.z], n); n += 6; q = nx; } } pa.needsUpdate = true; };
    const zap = (ms = 700) => { noise(0.5, 3200, 0.07); tone(60, 0.5, 'sawtooth', 0.04, 48); crackle(); arc.visible = halo.visible = true; draw(); if (quiet) { later(() => { arc.visible = halo.visible = false; draw(); }, ms); return; } const t0 = performance.now(), was = r.on.lamp; let last = 0; if (was > 0) { r.on.lamp = was * 0.45; r.weights(); } (function go(t) { if (R !== r) return; if (t - t0 > 320 && was > 0 && r.on.lamp < was) { r.on.lamp = was; r.weights(); } if (t - t0 > ms) { arc.visible = halo.visible = false; draw(); return; } if (t - last > 55) { crackle(); last = t; draw(); } requestAnimationFrame(go); })(t0); };
    W.coil = () => { zap(); say(pick('coil', ['Don’t. Well. You did. Now your hair’s standing up.', 'Forty thousand volts, give or take. Mostly give.', 'It’s for the lever. And for keeping Atticus out of the cellar.'])); };
    const arm = r.loose.lever, reanimate = () => { if (window.PeculiariumReanimate) { window.PeculiariumReanimate.play(); return; } const t = document.createElement('script'); t.src = 'assets/reanimate.js?v=7'; t.onload = () => { if (window.PeculiariumReanimate) window.PeculiariumReanimate.play(); }; document.head.appendChild(t); }; let pulling = false;
    W.panel = () => { if (pulling) return; pulling = true; tone(90, 0.2, 'square', 0.05, 60);
      const t0 = performance.now(), to = 1.75; if (arm && !quiet) (function go(t) { if (R !== r) return; const k = (t - t0) / 1000, e = k < 0.22 ? k / 0.22 : k < 0.75 ? 1 : Math.max(0, 1 - (k - 0.75) / 0.6); arm.rotation.x = to * e * e * (3 - 2 * e); draw(); if (k < 1.35) requestAnimationFrame(go); else { arm.rotation.x = 0; pulling = false; } })(t0); else later(() => { pulling = false; }, 500); later(() => zap(600), quiet ? 0 : 230);
      if (have.length === 10 && works.length === 12) { later(reanimate, 900); return; } if (curator) { say('Curator’s privilege: a rehearsal. Nobody else gets one.'); later(reanimate, 1600); return; }
      say(have.length < 10 ? pick('lev1', ['Not with half a frame. Find the rest of his bones first.', 'Sparks, and nothing for them to land in. Bones first.']) : pick('lev2', ['A frame, but no works. The organs arrive with the season, a jar at a time.', 'Not yet. He needs a heart, at the very least.'])); };
    SAY.lever = ['A great lever on the electrical panel', W.panel]; { const b = r.info.loose.lever.box; out.push({ k: 'lever', id: 'lever', box: new THREE.Box3(Y([b[0], b[3], b[4]]), Y([b[1], b[2], b[5]])) }); }
    // ether: the room goes soft for a moment
    const veil = () => { if (quiet) return; const v = document.createElement('div'); v.style.cssText = 'position:fixed;inset:0;z-index:5;pointer-events:none;background:radial-gradient(circle at 50% 45%,rgba(236,232,220,.25),rgba(236,232,220,.85));opacity:0;transition:opacity 1s ease'; document.body.appendChild(v); requestAnimationFrame(() => requestAnimationFrame(() => { v.style.opacity = 1; })); setTimeout(() => { v.style.opacity = 0; }, 1900); setTimeout(() => v.remove(), 3200); };
    W.ether = () => { veil(); say(pick('ether', ['Don’t sniff it! … Well. Sit down a moment.', 'Ether. They first used it for surgery across the river, at the Mass General, in 1846. Before that, they just held you down.'])); };
    W.mask = () => { veil(); say(pick('mask', ['The mask goes over the nose and mouth, the gauze takes the drops, and you count backwards from ten. Nobody gets past six.', 'Morton used a glass globe with a sponge in it. This is kinder. Lie down first.'])); };
    W.alembic = () => { tone(140, 1, 'sine', 0.02, 120); [0, 1, 2].forEach(i => later(() => tone(900 - i * 60, 0.08, 'sine', 0.03, 500), 300 + i * 420)); say(pick('alem', ['The alembic. Heat in the pot, vapour in the head, drops down the beak. The Pickmans have distilled everything in this house at least once.', 'Rosewater, spirits, and once, something from a chemist’s widow that she said was her husband. It wasn’t. Probably.'])); };
    W.tunneldoor = () => { const info = HOUSEHOLD.kept('pec-member-info'); if (curator || info.tester || dayNow() >= TUNNELS) { through('tunneldoor', { to: 'tunnels', at: 'steps', label: 'Atticus’s door' }); return; } noise(0.3, 900, 0.08); say(pick('chain', ['Chained. Atticus keeps his own hours. After the tenth of January, he says.', 'His door, his chain, his padlock. January, he says. He’s very firm about January.'])); };
    if (have.length && !HOUSEHOLD.raw('pec-rm-bonesnote')) { HOUSEHOLD.keep('pec-rm-bonesnote', '1'); later(() => say('Look at that. Every specimen you found upstairs is a bone down here. ' + have.length + ' of 10, on the slab.'), 4200); }
  }
  /* ---------- Atticus's tunnels: the drip, his notes one after another, and the walk into the dark ---------- */
  function tunnels(r, SAY, out) {
    const S = r.info.spots, { tone, noise } = HOUSEHOLD, W = r.works = {}, quiet = calm || still, tm = r.timers = [], later = (f, ms) => tm.push(setTimeout(() => { if (R === r) f(); }, ms)), lamp = HOUSEHOLD.raw('pec-lantern') === '1';
    const plink = n => { for (let i = 0; i < n; i++) later(() => tone(1200 - i * 150, 0.12, 'sine', 0.03, 600), i * 900); };
    // one drop at a time, from the stone in the vault to the puddle, when you tap it and now and then by itself
    const [dx, dy, dz, d0] = S.drip, g = new THREE.SphereGeometry(0.0085, 8, 6), m = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.7 }), drop = new THREE.Mesh(g, m), rg = new THREE.RingGeometry(0.8, 1, 28), rm = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false }), ripple = new THREE.Mesh(rg, rm); g.scale(1, 1.5, 1); rg.rotateX(-Math.PI / 2); drop.visible = ripple.visible = false; drop.position.copy(Y([dx, dy, dz])); ripple.position.copy(Y([dx, dy, d0 + 0.002])); scene.add(drop, ripple); r.disposables.push(g, m, rg, rm); r.props.push({ k: 'drop', mesh: drop, at: [dx, dy, 1.2], tint: [1.6, 1.7, 1.8] }, { k: 'ripple', mesh: ripple, at: [dx, dy, 0.05], tint: [1.3, 1.4, 1.5] }); let falling = false;
    const fall = loud => { if (falling || quiet) return; falling = true; const t0 = performance.now(), y0 = Y([0, 0, dz]).y, y1 = Y([0, 0, d0]).y, T = Math.sqrt(2 * (y0 - y1) / 9.8) * 1000; drop.visible = true; let hit = false; (function go(t) { if (R !== r) return; const k = t - t0; if (k < T) drop.position.y = y0 - 4.9 * (k / 1000) ** 2; else { if (!hit) { hit = true; drop.visible = false; ripple.visible = true; if (loud) tone(1100, 0.1, 'sine', 0.03, 560); } const q = (k - T) / 700; if (q >= 1) { ripple.visible = false; falling = false; draw(); return; } ripple.scale.setScalar(0.02 + q * 0.13); rm.opacity = 0.4 * (1 - q); } draw(); requestAnimationFrame(go); })(t0); };
    if (!quiet) { later(() => fall(false), 1500); tm.push(setInterval(() => { if (R === r && !document.hidden) fall(false); }, 11000)); }
    W.drip = () => { if (quiet) plink(3); else { fall(true); later(() => fall(true), 1700); } say('The Charles comes through the brick at high tide. You can see the line on the walls. Keep your books off the floor.'); };
    let n = -1; W.notes = () => { n = (n + 1) % ANOTES.length; say('“' + ANOTES[n] + '”'); };
    W.furnace = () => { tone(70, 1.2, 'sawtooth', 0.03, 50); say(pick('furn', ['His furnace. It hasn’t gone out in sixty years. He has, several times.', 'Warm your hands. Not too close; it remembers who it’s burned.', 'He keeps it fed day and night. Something down here needs the heat.'])); };
    W.vault = () => { noise(0.25, 500, 0.06); say('The receiving vault. In winter the ground was too hard to dig, so the dead waited here for spring. Some of them are still waiting.'); };
    // the walk: words in the dark, one step at a time; with the lantern it ends at the culvert, and something much bigger than you throws its shadow beside yours
    W.tunnel = () => { const ST = lamp ? LIT : DARK, was = document.activeElement; let step = 0; const v = document.createElement('div'); v.className = 'pb-walk'; v.setAttribute('role', 'dialog'); v.setAttribute('aria-modal', 'true'); v.setAttribute('aria-label', 'The tunnel');
      v.style.cssText = 'position:fixed;inset:0;z-index:60;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.6rem;padding:1.5rem;text-align:center;opacity:0;transition:opacity .7s ease;background:' + (lamp ? 'radial-gradient(circle at 50% 62%,#3a2510 0,#120b05 34%,#030202 70%)' : '#030303');
      const p = document.createElement('p'), sh = document.createElement('i'), row = document.createElement('div'), go = document.createElement('button'), back = document.createElement('button'); p.style.cssText = 'max-width:30rem;margin:0;font:italic 1.25rem/1.6 var(--serif,Georgia,serif);color:#e6dcc4;transition:opacity .6s ease'; p.setAttribute('aria-live', 'polite'); row.style.cssText = 'display:flex;gap:.8rem;flex-wrap:wrap;justify-content:center';
      sh.style.cssText = 'position:absolute;left:54%;bottom:0;width:min(60vw,26rem);height:88vh;background:radial-gradient(ellipse at 50% 20%,rgba(0,0,0,.95) 0,rgba(0,0,0,.9) 26%,rgba(0,0,0,0) 62%);opacity:0;transition:opacity 2.4s ease,transform 3.5s ease;pointer-events:none;transform:translateY(12%)';
      [go, back].forEach(b => { b.type = 'button'; b.style.cssText = 'min-height:44px;padding:.6rem 1.2rem;border:1px solid #8a6a3a;border-radius:8px;background:#1a120b;color:#f0e2c0;font:inherit;cursor:pointer'; }); go.textContent = 'Keep going'; back.textContent = 'Turn back'; row.append(go, back); v.append(sh, p, row); document.body.appendChild(v);
      const esc = e => { if (e.key === 'Escape') { e.stopPropagation(); done(); } }, done = () => { removeEventListener('keydown', esc, true); v.style.opacity = 0; setTimeout(() => v.remove(), quiet ? 0 : 700); if (was && was.focus) was.focus(); say(lamp ? 'Not tonight. But it goes somewhere.' : pick('dark', ['It doesn’t go anywhere, says Atticus. Not without a light, it doesn’t.', 'Bring a lantern next time. The tunnel likes to be looked at.', 'You were gone four minutes. It felt like one. It always does, in there.'])); };
      const show = () => { p.textContent = ST[step]; plink(1 + step % 4); if (step === 2) tone(55, 2.4, 'sine', 0.04, 48); const shade = /second shadow/.test(ST[step]); sh.style.opacity = shade ? 1 : 0; if (shade) { if (!quiet) sh.style.transform = 'none'; tone(38, 3.5, 'sawtooth', 0.05, 30); noise(2.5, 120, 0.08); let l = HOUSEHOLD.kept('pec-lodger'); l = Array.isArray(l) ? l : []; l.push(['culvert', Date.now()]); HOUSEHOLD.keep('pec-lodger', l.slice(-30)); } go.textContent = shade ? 'Back away' : step === ST.length - 1 ? 'Step out' : 'Keep going'; back.hidden = step === ST.length - 1; if (back.hidden) back.style.display = 'none'; };
      addEventListener('keydown', esc, true); go.addEventListener('click', () => { if (step >= ST.length - 1) { done(); return; } step++; show(); }); back.addEventListener('click', done); requestAnimationFrame(() => requestAnimationFrame(() => { v.style.opacity = 1; })); show(); go.focus(); };
  }
  /* ---------- Petunia's own room: Petunia, under a dust sheet until her gown fits (Marie, 27 Dec: "She's a mannequin... just let it be weird"). Thirty-six pictures of her from all round
     (tools/parlor_petunia.py), one for every ten degrees; the card shows the side you are standing on, and a tap turns her a little. Each picture is fetched the first time it is wanted ---------- */
  function sheeted(r, SAY, out) {
    const [x, y, z, h] = r.info.spots.petunia, H = h * 1080 / 986, W = H * 600 / 1080, c = document.createElement('canvas'); c.width = 600; c.height = 1080; const g = c.getContext('2d'), tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
    const q = new THREE.PlaneGeometry(W, H); q.translate(0, H / 2 - 8 / 1080 * H, 0); const m = new THREE.MeshBasicMaterial({ map: tx, transparent: true, alphaTest: 0.3 }), mesh = new THREE.Mesh(q, m); mesh.position.copy(Y([x, y, z])); mesh.visible = false; mesh.renderOrder = 2; r.disposables.push(tx, q, m); scene.add(mesh);
    const face = Math.atan2(Y([0.5, 0.6, 0]).x - mesh.position.x, Y([0.5, 0.6, 0]).z - mesh.position.z), got = {}; let turned = 0, shown = -1;      // she faces the middle of the room
    const side = () => { const a = Math.atan2(pos.x - mesh.position.x, pos.z - mesh.position.z) - face; return ((Math.round(a / (Math.PI / 18)) + turned) % 36 + 36) % 36; };
    const show = i => { if (i === shown || R !== r && shown >= 0) return; if (got[i] === undefined) { got[i] = null; loadImg('assets/rooms/petunia-turn/' + ('0' + i).slice(-2) + '.webp?v=2').then(im => { if (r.disposed) return; got[i] = im; if (side() === i || shown < 0) show(i); }, () => { delete got[i]; }); return; }
      if (!got[i]) return; shown = i; g.clearRect(0, 0, 600, 1080); g.drawImage(got[i], 0, 0); tx.needsUpdate = true; mesh.visible = true; draw(); };
    r.props.push({ k: 'sheeted', mesh, at: [x, y + 0.3, 1.25], turn: true, air: 0.3, tint: [0.66, 0.63, 0.62], look: () => show(side()) }); let busy_ = false;
    SAY.sheeted = ['Petunia, under a dust sheet', () => { say(pick('sheet', ['Don’t stare. I’m between gowns. The burgundy is at the dressmaker’s, being argued with.', 'A dust sheet. It’s what one wears when one is being altered.', 'Go on, walk round. Everyone does. The back is just as finished as the front.', 'If one more person says “boo” to me, I shall say it back, and I’ve had more practice.', 'I am not a ghost. The ghosts have complained about it.', 'I’m told I look like a covered birdcage. Caruso agrees. Caruso can mind his own business.']));
      if (busy_) return; if (calm || still) { turned += 6; show(side()); return; } busy_ = true; let n = 6; (function step() { if (R !== r) return; if (!n--) { busy_ = false; return; } turned++; show(side()); setTimeout(step, 110); })(); }];
    out.push({ k: 'sheeted', id: 'sheeted', box: new THREE.Box3().setFromPoints([Y([x - 0.28, y - 0.28, z]), Y([x + 0.28, y + 0.28, z + h])]) }); show(side());
  }
  /* an icebox's card: its picture, a button over each thing in it, and the thing to turn in the hand. `extra`: pictures stood in front of the first, each [src, its place] */
  function coldCard(title, head, src, alt, rows, things, extra = []) {
    HOUSEHOLD.card(title, [], { list: 'ul', head }); const c = document.querySelector('.pb-card > div'), box = document.createElement('div'), line = document.createElement('p'), hand = document.createElement('div'); box.className = 'pb-ice'; hand.className = 'pb-ice-hand'; line.setAttribute('aria-live', 'polite');
    const im = document.createElement('img'); im.src = src; im.alt = alt; box.append(im); extra.forEach(([u, at]) => { const i = document.createElement('img'); i.src = u; i.alt = ''; i.className = 'left'; i.style.cssText = `left:${at[0] / 9}%;top:${at[1] / 13}%;width:${(at[2] - at[0]) / 9}%`; box.append(i); });
    rows.forEach(([k, b]) => { const [name, words] = things[k], e = document.createElement('button'); e.type = 'button'; e.setAttribute('aria-label', name); e.style.cssText = `left:${b[0] / 9}%;top:${b[1] / 13}%;width:${(b[2] - b[0]) / 9}%;height:${(b[3] - b[1]) / 13}%`;
      e.addEventListener('click', () => { line.textContent = ''; const h = document.createElement('b'); h.textContent = name + '. '; line.append(h, words); HOUSEHOLD.tone(900, 0.06, 'sine', 0.02, 500); import(new URL('../turntable.js?v=2', import.meta.url).href).then(T => { if (!c.isConnected) return; T.spin(hand, 'assets/3d/ice-' + k + '.glb?v=5', { dim: 0.5 }); hand.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' }); }).catch(() => {}); }); box.append(e); });
    c.append(box, line, hand); new MutationObserver((m, o) => { if (!c.isConnected) { o.disconnect(); import(new URL('../turntable.js?v=2', import.meta.url).href).then(T => T.stop()).catch(() => {}); } }).observe(document.body, { childList: true, subtree: true });
  }
  const iceDay = (n, of) => q.get('ice') ? +q.get('ice') % of : (Math.floor(n / 7) * 2 + (n % 7 >= 3 ? 1 : 0)) % of;      // changed on Mondays and Thursdays
  function icecup() { const n = iceDay(clockNow().day + 3, CUP.sets.length), set_ = CUP.sets[n]; HOUSEHOLD.tone(300, 0.1, 'square', 0.02); coldCard('The ice cupboard', CUP.head, 'assets/rooms/icecup-' + n + '.webp?v=1', 'The ice cupboard standing open: ' + set_.map(k => CUP.things[k[0]][0].toLowerCase()).join('; '), set_, CUP.things); }
  function fridge() {
    const d = clockNow().day + 3, n = iceDay(d, KITCHEN.ice.length), set_ = KITCHEN.ice[n], dish = KITCHEN.left[q.get('left')] ? q.get('left') : Object.keys(KITCHEN.left)[(Math.floor(d / 7) * 2 + (d % 7 >= 3 ? 1 : 0)) % Object.keys(KITCHEN.left).length], [dw, dh, dm] = KITCHEN.left[dish];      // day 0 was a Thursday: +3 starts the count on a Monday. Nineteen dishes of leftovers against three sets
    const at = [270 - dm, 460 - dh, 270 - dm + dw, 460], bk = q.get('basket') ? +q.get('basket') : (Math.floor(d / 7) * 2 + (d % 7 >= 3 ? 1 : 0)) % KITCHEN.baskets.length, [bw, bh, bm] = KITCHEN.baskets[bk], bat = [450 - bm, 815, 450 - bm + bw, 815 + bh];      // the leftovers, stood on the left of the top shelf; the vegetables, in a wire basket hung under the second shelf; four fillings, so nineteen dishes, three sets and four baskets take more than two years to come round
    coldCard('The icebox', KITCHEN.icehead, 'assets/rooms/icebox-electric-' + n + '.webp?v=3', 'The icebox standing open: ' + [[dish], ...set_].map(k => KITCHEN.things[k[0]][0].toLowerCase()).join('; '), [[dish, at], ['basket' + bk, bat], ...set_], KITCHEN.things, [['assets/rooms/icebox-left-' + dish + '.webp?v=3', at], ['assets/rooms/icebox-left-basket' + bk + '.webp?v=1', bat]]);
  }

  /* ---------- the lodgers' doors (as in rooms.js): whose name is on each card, and what happens when you try the door ---------- */
  function lodgers(r, SAY) {
    const doors = ['left-0', 'left-1', 'right-1', 'right-0'], me = HOUSEHOLD.me(), names = me ? [me.name || 'You'] : [], cards = doors.map(d => {
      const b = r.info.taps['card-' + d]; if (!b) return null; const right = b[0] > 0, c = document.createElement('canvas'); c.width = 384; c.height = 96; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const g = new THREE.PlaneGeometry(0.29, 0.0725), m = new THREE.MeshBasicMaterial({ map: t }), mesh = new THREE.Mesh(g, m), at = [right ? b[0] + 0.0165 : b[1] - 0.0165, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2];
      mesh.position.copy(Y(at)); mesh.rotation.y = right ? -Math.PI / 2 : Math.PI / 2; r.disposables.push(t, g, m); scene.add(mesh); r.props.push({ k: 'name-' + d, mesh, at: [at[0] + (right ? -0.25 : 0.25), at[1], at[2]] }); return [c, t]; });
    const write = (i, name) => { if (!cards[i]) return; const [c, t] = cards[i], g = c.getContext('2d'); g.fillStyle = '#e9dfc4'; g.fillRect(0, 0, 384, 96); g.strokeStyle = '#8c7a58'; g.lineWidth = 3; g.strokeRect(6, 6, 372, 84); g.fillStyle = '#2a1a12'; g.textAlign = 'center'; g.textBaseline = 'middle'; let z = 50; do { g.font = z + 'px "IM Fell English", Georgia, serif'; z -= 2; } while (g.measureText(name).width > 340 && z > 18); g.fillText(name, 192, 50); t.needsUpdate = true; };
    const LODGERS = { max: 'Max', cassidy: 'Cassidy' };
    // whose name is on a card: your own on your door; a lodger's who said yes to it (or chose it for their cup); every name on Marie's devices, she's the landlady. Anyone else's
    // room that is taken says Occupied, never Vacant (Marie, 29 Dec). The Society's shelf gives initials for those who didn't choose their name: those are Occupied too.
    const TAKEN = 'Occupied', first = x => String(x).trim().toLowerCase().split(/\s+/)[0], bare = x => /^(\p{L}\.\s*)+$/u.test(String(x).trim());
    function fill(list) {
      if (r.disposed) return; const own = me ? list.slice(0, 1) : [], rest = (me ? list.slice(1) : list.slice()).map(x => !curator && bare(x) ? TAKEN : x);
      Object.values(LODGERS).forEach(v => { if (!own.concat(rest).some(x => first(x) === first(v))) rest.push(curator ? v : TAKEN); });
      const n = own.concat(rest.filter(x => x !== TAKEN), rest.filter(x => x === TAKEN)).slice(0, 4);
      doors.forEach((d, i) => { const nm = n[i] || '', own = i === 0 && me; write(i, nm || (own ? '' : 'Vacant'));
        SAY['door-' + d] = [own ? 'Your door' : nm === TAKEN ? 'A lodger’s door, occupied' : nm ? 'A lodger’s door: ' + nm : 'An empty room, being aired', () => {
          if (own) { HOUSEHOLD.leave('mine', 'Your room…'); return; } const hers = curator && Object.keys(LODGERS).find(k => first(LODGERS[k]) === first(nm)); if (hers) { HOUSEHOLD.leave('peek-' + hers, nm + '’s room…'); return; }
          if (nm) { HOUSEHOLD.tone(140, 0.12, 'square', 0.04); setTimeout(() => HOUSEHOLD.tone(140, 0.12, 'square', 0.04), 220); say(nm === TAKEN ? pick('taken', ['Occupied. You knock. Somewhere inside, something stops moving.', 'Somebody lives there. I don’t give out names.']) : pick('knock', [nm + '’s room. You knock. Somewhere inside, something stops moving.', 'Their cup is on the shelf, so they’re about. Not answering, though.', 'A note on the door: back after the next episode.'])); return; }
          say(pick('vac', ['Aired and waiting. Whoever’s next gets fresh sheets and the good candle.', 'Empty. The bed’s made. The house is patient.'])); }];
        [...$('pb-list').children].forEach(b => { if (b.dataset.k === 'door-' + d) b.textContent = SAY['door-' + d][0]; }); }); draw(); }
    fill(names); (curator ? HOUSEHOLD.lodgers() : Promise.reject()).catch(() => HOUSEHOLD.members()).then(c => { if (r.disposed) return; fill(names.concat(c.filter(x => !me || x.id !== me.id).map(x => x.label))); });
  }

  /* ---------- the things you can tap, and what Petunia says about them; doors lead on ---------- */
  let sayT = 0; const said = {};
  function say(t, title, onTap) {
    const el = $('pb-say'); el.textContent = ''; if (title) { const b = document.createElement('b'); b.textContent = title; el.append(b, document.createElement('br')); }
    el.append(t); el.classList.add('on'); el.onclick = onTap || null; el.style.pointerEvents = onTap ? 'auto' : 'none'; clearTimeout(sayT); sayT = setTimeout(() => el.classList.remove('on'), 3200 + 45 * t.length); }
  function pick(k, list) { let i; do { i = Math.floor(Math.random() * list.length); } while (list.length > 1 && i === said[k]); said[k] = i; return list[i]; }
  let ac = null, woke = false;
  function chord() {
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const t = ac.currentTime;
      pick('chord', [[174.6, 220, 261.6], [146.8, 174.6, 220], [130.8, 196, 246.9], [164.8, 196, 246.9]]).forEach((f, i) => [-3, 4].forEach(ct => {
        const o = ac.createOscillator(), l = ac.createBiquadFilter(), g = ac.createGain(); o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = ct; l.type = 'lowpass'; l.frequency.value = 900;
        g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.022, t + 0.25 + i * 0.04); g.gain.setValueAtTime(0.022, t + 1.3); g.gain.linearRampToValueAtTime(0.0001, t + 2.1);
        o.connect(l); l.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + 2.2); })); } catch (e) {}
  }
  function creak() { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const t = ac.currentTime, o = ac.createOscillator(), g = ac.createGain(); o.type = 'sawtooth'; o.frequency.setValueAtTime(90, t); o.frequency.linearRampToValueAtTime(140, t + 0.5); g.gain.setValueAtTime(0.012, t); g.gain.linearRampToValueAtTime(0.0001, t + 0.7); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + 0.7); } catch (e) {} }
  function chirp() {                                                       // the canary, made on the spot (the old parlor's)
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const t0 = ac.currentTime;
      [0, 0.12, 0.24].forEach((d, i) => { const t = t0 + d, o = ac.createOscillator(), g = ac.createGain(); o.type = 'sine'; o.frequency.setValueAtTime(3200 + i * 300, t); o.frequency.exponentialRampToValueAtTime(4800, t + 0.07);
        g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.05, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.09); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + 0.1); }); } catch (e) {}
  }
  const rattle = () => { creak(); };
  const lampLine = (s, lit, out) => () => { const K = window.PeculiariumKeeping, t = K && K.here && HOUSEHOLD.keeping() && K.here(houseName(R.id)) ? K.coax('lamp') : null; if (t) { say(t); return; } set(s, R.on[s] > 0 ? 0 : 1); say(R.on[s] > 0 ? lit : out); };
  const LINES = linesFor({ R: () => R, works: k => { const f = R && R.works && R.works[k]; if (f) f(); return !!f; }, set, say, pick, chord, chirp, lampLine, woke: () => woke, ...HOUSEHOLD, step: k => through(k, R.spec.doors[k]) });
  if (!window.PeculiariumSay) window.PeculiariumSay = t => say(t);          // the bar cart's bottles speak through it
  const DOORWORDS = { refuge: 'Under Archway Street…', refuge1871: 'The winter of 1871…', beyond: 'Back into the snow…', street1871: 'Up into the snow…', seance: 'The bookcase swings back on its hinge…', astro: 'Up the tower stair…', occult: 'The chain falls loose for you. The case swings back…', society: 'The cupboard swings out from the wall…', attic: 'Up the ladder…', penelope: 'Penelope’s room…', bath: 'Into the bathroom…', wing: 'Into the Lodger Wing…', library: 'Into the library…', map: 'Into the map room…', music: 'Into the music room…',  hall: 'Through the door…', parlor: 'Into the parlor…', land: 'Up the stairs…', out: 'Out to the street…', lab: 'Down to the cellar…' };
  function taps(r) {
    const lines = LINES[r.id] || {}, doors = r.spec.doors || {};
    const SAY = { ...lines }; if (r.id === 'dining' && !r.info.taps.placecard) delete SAY.placecard;
    Object.entries(doors).forEach(([k, d]) => { if (lines[k]) return; SAY[k] = d.locked ? [d.label, d.locked, rattle] : [d.label || 'The door', () => through(k, d)]; });   // locked: her lines about a door that doesn't open yet
    r.SAY = SAY;
    const extra = comings(r, SAY);                                                              // first: it may bring lines of its own (the lodgers' names)
    r.boxes = Object.entries(r.info.taps).map(([k, b]) => ({ k, id: SAY[k] ? k : k.replace(/\d+$/, ''), box: new THREE.Box3(new THREE.Vector3(b[0], b[4], -b[3]), new THREE.Vector3(b[1], b[5], -b[2])) })).filter(o => SAY[o.id]).concat(extra);
    r.use = function (id) { woke = false; if (!SAY[id]) return; const [, what, also, title] = SAY[id]; if (typeof what === 'function') what(); else { if (also) also(); say(pick(id, what), title); } };
    const list = $('pb-list'); list.textContent = '';
    { const seen = {}; r.boxes.forEach(o => { if (seen[o.id]) return; seen[o.id] = 1; listed(r, o); }); }
  }
  function listed(r, o) { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = o.id; b.textContent = r.SAY[o.id][0];
    b.addEventListener('focus', () => { touched(); face(o.box.getCenter(new THREE.Vector3())); }); b.addEventListener('click', () => { touched(); r.use(o.id); }); $('pb-list').append(b); }
  function bring(r, o) { r.boxes.push(o); listed(r, o); r.weights(); draw(); }                       // a thing that turns up after you have come in
  const ray = new THREE.Raycaster(), nd = new THREE.Vector2(), hit = new THREE.Vector3(), FLOOR = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  /* what is under the finger: the thing you can see there. The ray is stopped by the first real surface it meets; of the tap boxes that hold that spot the smallest wins.
     (28 Dec, Marie: every instrument made the harp's noise, because the harp's box, mostly empty air, stood between her and the wall.) A small thing you can see through
     (the birdcage, a glass) counts if the ray crosses it first; and where no box holds the spot (the open window) the nearest box on the way does. */
  function under(x, y) {
    place(); camera.updateMatrixWorld(); nd.set(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2); ray.setFromCamera(nd, camera);
    const seen = ray.intersectObjects(R.solids, false).find(h => !/glass/.test(h.object.userData.stuff || '') && !(h.object.userData.loose && !h.object.userData.loose.visible)), far = seen ? seen.distance : 1e9, crossed = [];
    R.boxes.forEach(o => { if (o.box.containsPoint(camera.position)) return; const h = ray.ray.intersectBox(o.box, hit); if (h) { const d = h.distanceTo(camera.position); if (d < far + 0.03) crossed.push([o, d]); } });
    const size = o => { const v = o.box.getSize(new THREE.Vector3()); return v.x * v.y * v.z; }, small = crossed.filter(([o]) => size(o) < 0.07).sort((a, b) => a[1] - b[1])[0]; if (small) return small[0];
    if (seen) { const on = crossed.filter(([o]) => o.box.distanceToPoint(seen.point) < 0.03).sort((a, b) => size(a[0]) - size(b[0]))[0]; if (on) return on[0]; }
    const near = crossed.sort((a, b) => a[1] - b[1])[0]; return near ? near[0] : null;
  }
  function tap(x, y) {
    const r = R; if (!r || busy) return; const o = under(x, y); if (o) { if (o.id === 'fire' && justWoke) { woke = true; r.SAY.fire[1](); woke = false; } else r.use(o.id); return; }
    if (r.climb) { r.go(1); return; }
    if (ray.ray.intersectPlane(FLOOR, hit) && Math.abs(hit.x) < r.RX && Math.abs(hit.z) < r.RZ) r.goTo(hit.x, hit.z);
  }
  /* through a door: walk up to it, the room goes dark for a moment, the next room is fetched and the last let go; a room without a
     3D version yet goes to its picture page */
  let busy = false;
  function through(k, d) {
    const r = R; if (busy) return; if (r.climb) { r.climb.toEnd(k); return; } d = viaOf(d); const b = r.info.taps[k], at = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2]; busy = true;
    const inward = r.info.size[0] / 2 - Math.abs(at[0]) < r.info.size[1] / 2 - Math.abs(at[1]) ? [-Math.sign(at[0]) * 0.8, 0] : [0, -Math.sign(at[1]) * 0.8];   // a step in from the wall the door is on
    const stand = [at[0] + inward[0], at[1] + inward[1]];
    const go = () => {
      if (softDoor(d)) { softTo.mid = true; setTimeout(() => softTo(d), 0); return; }
      creak(); $('pb-dark').classList.add('on');
      const after = () => {
        const next = d.to && house.rooms[d.to];
        if (d.page && window.__pbOpen) { busy = false; $('pb-dark').classList.remove('on'); say('(Test copy) In the real house this leads on: ' + (d.label || k).toLowerCase() + '. That room isn’t in the test copy.'); return; }
        if (d.page || (next && !letIn(d.to))) { location.href = 'index.html?room=' + (d.page || next.page || 'hall'); return; }
        if (!d.to) { busy = false; $('pb-dark').classList.remove('on'); say('The door is stuck. In the finished house it opens.'); return; }
        say(DOORWORDS[d.to] || 'Through the door…');
        enter(d.to, d.at).then(() => { busy = false; }, e => { busy = false; $('pb-dark').classList.remove('on'); say('That room wouldn’t open. ' + String(e && e.message || e).slice(0, 120)); });
      };
      setTimeout(after, calm ? 0 : 380);
    };
    face(Y([at[0], at[1], 1.4]));
    if (!r.goTo(stand[0], -stand[1], go)) go();
  }
  async function enter(id, arriveKey) {
    const was = R; unloadRoom(); $('pb-wait').hidden = false; $('pb-wait').textContent = (house.rooms[id] && house.rooms[id].wait) || 'Through the door…';
    const r = await loadRoom(id, arriveKey); $('pb-title').textContent = r.spec.name || r.info.name || id; document.title = $('pb-title').textContent + ' | Petunia’s Peculiarium'; window.dispatchEvent(new CustomEvent('pec-room', { detail: $('pb-title').textContent }));
    r.flames.forEach(m => { m.visible = r.on.fire > 0; }); daylight(); sunSet(r); shine(r); check(r); if (r.way) shine(r); if (r.flameCheck) r.flameCheck(); eye(true); if (r.run) r.run(); draw();
    $('pb-wait').hidden = true; $('pb-dark').classList.remove('on'); darkness(r); if (window.PirateRadio && PirateRadio.isOn()) PirateRadio.setVolume(id === 'penelope' ? 0.8 : id === 'land' || id === 'wing' ? 0.32 : 0.16);      // her wireless plays on through the house, softer the further you are
    if (r.spec.early && !mine && HOUSEHOLD.raw('pec-beta-told-' + id) !== '1') { HOUSEHOLD.keep('pec-beta-told-' + id, '1'); HOUSEHOLD.card('Not released yet', [], { list: 'ul', head: r.spec.name + ' isn’t open to the public. You can come in because you’re one of our beta testers. There’s no opening day yet; until then things may change, or be missing, or not work.', foot: 'Please keep it to yourself for now, and tell Marie about anything broken, confusing or fun.' }); }
    try { history.replaceState(null, '', '?room=' + id + (q.get('skyt') ? '&skyt=' + q.get('skyt') : '')); } catch (e) {}
    return r;
  }

  /* ---------- the bar, the keys, looking round ---------- */
  $('pb-fwd').addEventListener('click', () => { touched(); if (R) R.go(1); }); $('pb-back').addEventListener('click', () => { touched(); if (R) R.go(-1); }); $('pb-straight').addEventListener('click', () => { touched(); straighten(); });
  $('pb-lampsbtn').addEventListener('click', () => { touched(); const b = $('pb-lampsbox'), on = !b.classList.contains('on'); b.classList.toggle('on', on); $('pb-lampsbtn').setAttribute('aria-expanded', on ? 'true' : 'false'); });
  addEventListener('keydown', e => { if (e.target.closest && e.target.closest('input,select,textarea,[role=slider]')) return; if (/^Arrow/.test(e.key)) e.preventDefault(); if (!R) return; if (e.key === 'ArrowUp') { touched(); R.go(1); } else if (e.key === 'ArrowDown') { touched(); R.go(-1); }
    else if (e.key === 'ArrowLeft') { touched(); yaw += 0.12; draw(); } else if (e.key === 'ArrowRight') { touched(); yaw -= 0.12; draw(); } });
  const pts = new Map(); let pinch = 0, tapAt = null;
  stage.addEventListener('pointerdown', e => { touched(); stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); pinch = 0; if (R) R.turn = null; tapAt = pts.size === 1 ? [e.clientX, e.clientY, performance.now()] : null; stage.style.cursor = 'grabbing'; });
  stage.addEventListener('pointermove', e => {
    const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; pts.set(e.pointerId, [e.clientX, e.clientY]); if (tapAt && Math.hypot(e.clientX - tapAt[0], e.clientY - tapAt[1]) > 9) tapAt = null;
    if (pts.size === 1) { const k = THREE.MathUtils.degToRad(camera.fov) / innerHeight; yaw += dx * k; pitch = Math.max(-1.1, Math.min(1.1, pitch + dy * k)); draw(); }
    else if (pts.size === 2) { const [a, b] = [...pts.values()], dist = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) { zoom = Math.max(1, Math.min(3, zoom * dist / pinch)); lens(); draw(); } pinch = dist; }
  });
  const up = e => { pts.delete(e.pointerId); pinch = 0; stage.style.cursor = 'grab'; };
  stage.addEventListener('pointerup', e => { up(e); if (tapAt && performance.now() - tapAt[2] < 600) tap(e.clientX, e.clientY); tapAt = null; }); stage.addEventListener('pointercancel', up);
  stage.addEventListener('wheel', e => { e.preventDefault(); touched(); zoom = Math.max(1, Math.min(3, zoom * Math.exp(-e.deltaY * 0.0012))); lens(); draw(); }, { passive: false });
  addEventListener('resize', () => { renderer.setSize(innerWidth, innerHeight); lens(); draw(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { touched(); draw(); } });

  /* ---------- numbers: what the room weighs, and how fast this device draws it ---------- */
  let testing = false;
  function chip() { try { const g = renderer.getContext(), x = g.getExtension('WEBGL_debug_renderer_info'); return String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER)).slice(0, 60) + ', ' + g.getParameter(g.MAX_TEXTURE_IMAGE_UNITS) + ' pictures at once'; } catch (e) { return ''; } }
  $('pb-nb').addEventListener('click', () => {
    const el = $('pb-num'), show = !el.classList.contains('on'); el.classList.toggle('on', show); $('pb-nb').setAttribute('aria-pressed', show ? 'true' : 'false');
    if (!show || testing || !R) return; testing = true; touched(); el.textContent = 'measuring…';
    let n = 0; const t0 = performance.now(); const y0 = yaw, r = R;
    (function spin(now) {
      yaw = y0 + 0.25 * Math.sin((now - t0) / 320); place(); renderer.render(scene, camera); n++;
      if (now - t0 < 2000) requestAnimationFrame(spin);
      else { yaw = y0; testing = false; const i = renderer.info, mem = performance.memory ? ', ' + Math.round(performance.memory.usedJSHeapSize / 1048576) + ' MB script' : '';
        el.style.bottom = document.querySelector('.pb-bot').offsetHeight + 6 + 'px'; el.textContent = r.id + ': ' + Math.round(n / ((now - t0) / 1000)) + ' frames a second\n' + Math.round(r.tris / 1000) + ' thousand triangles, ' + i.render.calls + ' draws, ' + i.memory.geometries + ' shapes, ' + i.memory.textures + ' pictures held' + mem + '\n' +
          renderer.domElement.width + ' × ' + renderer.domElement.height + ' pixels\nlight: ' + r.seen.join(', ') + '\nflames: ' + (r.flameSaw.join(', then ') || 'none') + '\nhours: ' + (hoursNow() ? hoursNow().phase : 'unknown') + (r.sun ? '\nsun: ' + (r.sun.k > 0.003 ? (r.sun.open ? 'in' : 'behind the houses') + ', ' + Math.round(r.sun.alt) + '° up, strength ' + r.sun.k.toFixed(2) : 'not in') : '') + '\n' + chip(); draw(); }
    })(t0);
  });

  // the hour and the weather: looked at once a minute while the page is in view, and whenever the weather report comes in
  function hour(first) { if (R && R.tick) R.tick(); const was = day.level, sunWas = R && R.sun ? R.sun.k : 0; daylight(); if (R) sunSet(R);
    if (R && (first || Math.abs(day.level - was) > 0.004 || (R.sun && Math.abs(R.sun.k - sunWas) > 0.02))) { shine(R); eye(first === true ? true : undefined); draw(); }
    else if (R && R.sun && (R.sun.k > 0.003 || sunWas > 0.003)) { R.weights(); draw(); } }                        // the patch creeps along: one new picture a minute, and only while the sun is in
  if (window.PecSky) window.PecSky.wx(c => { wxNow = c; hour(true); });
  setInterval(() => { if (!document.hidden) hour(); }, 60000);
  lens();
  const r0 = await enter(firstRoom, q.get('from'));
  // for the tests: is a spot (in the room's own metres) in the sun? 1 lit, 0 shadowed or outside the beam, null if there is no sun to ask
  function sunAt(x, y, z) { const S = R && R.sun; if (!S || !S.rt || S.k <= 0.003) return null; const v = Y([x, y, z]).applyMatrix4(S.M.value); if (v.x <= 0 || v.x >= 1 || v.y <= 0 || v.y >= 1 || v.z <= 0) return 0;
    const b = new Uint8Array(4); renderer.readRenderTargetPixels(S.rt, Math.floor(v.x * S.rt.width), Math.floor(v.y * S.rt.height), 1, 1, b); const d = b[0] / 256 + b[1] / 65536 + b[2] / 16777216; return v.z - S.P.value.z * 2 <= d ? 1 : 0; }
  // the bar's Out: through this room's own way out (`out` in house.json), walking there as if you'd tapped it
  const leave = () => { const k = R && R.spec.out; if (k && R.spec.doors[k]) through(k, R.spec.doors[k]); };
  const keys = () => keyRing(R && R.id, id => { if (busy) return; busy = true; $('pb-dark').classList.add('on'); enter(id).then(() => { busy = false; }, () => { busy = false; location.href = 'lab/house.html?room=' + id; }); });
  window.__pb = { leave, garden: () => (R && R.grown || []).length, shown: a => R.shown(a), keys: mine ? keys : null, sunAt, enter, through, rooms: () => Object.keys(house.rooms), current: () => R && R.id, seen: () => R.seen, flameSaw: () => R.flameSaw, way: () => R && R.way, look: () => lookAt(R), on: () => R.on, set, go: d => R.go(d), bank: b => bank(R, b), shine: () => shine(R), draw, tap, under, boxes: () => R.boxes, SAY: () => R.SAY, prop: k => R.props.find(p => p.k === k), size: () => R.info.size, use: id => R.use(id), straighten, grid: () => R.grid, goTo: (x, z) => R.goTo(x, z), walking: () => !!(R && R.walk), busy: () => busy, climb: () => R && R.climb && R.climb.state(), softTo, wind: () => R && R.wind && R.wind.state(), windSet: o => R && R.wind && R.wind.set(o), strike: n => R && R.wind && R.wind.strike(n),
    state: () => ({ room: R && R.id, on: { ...R.on }, banked: R.banked, at: [+pos.x.toFixed(2), +pos.z.toFixed(2)], yaw, frames, running: !!R.timer, tris: R.tris, day: { level: +day.level.toFixed(3), alt: +day.alt.toFixed(1), cloud: day.cloud }, sun: R.sun ? { k: +R.sun.k.toFixed(3), alt: +(R.sun.alt || 0).toFixed(1), facing: +(R.sun.c || 0).toFixed(2), open: R.sun.open, bounce: +R.sun.bounce.toFixed(2) } : null, panels: R.panels.map(p => p.el.style.visibility), held: { geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures } }),
    stand: (x, y, z, yw, p) => { pos.set(x, z, -y); yaw = yw; pitch = p; draw(); }, view: (y, p) => { yaw = y; pitch = p; draw(); }, hours: hoursNow, renderer, scene, camera };
  void r0;
}

/* ---------- the calendar's things, and what's on the cart. The same words as in rooms.js (PINS, SOUV, ORGANS, BAR, MAPS): change both, a test compares them. A new episode needs its line in
   PINS and SOUVENIRS here, its pin's place in tools/room3d-art/chart-pins.json (then only `export` the map room, no baking), and its picture assets/rooms/souv-N.png ---------- */
const PINS = [
  ['2026-11-01', 'Boston', 'Boston. Every story so far happened here; the inset shows where.'],
  ['2026-11-01', 'the Pickwick Club', 'The Pickwick Club, Hanover Street. July 1925: the floor went, and the dancers with it.'],
  ['2026-11-01', 'Fort Warren, Georges Island', 'Fort Warren, on Georges Island. The Lady in Black walks the ramparts. Wear a coat.'],
  ['2026-11-01', 'the Ether Dome', 'The Ether Dome, Mass General. October 1846: the first public operation under ether. Padihershef the mummy lives upstairs.'],
  ['2026-11-26', 'the Medical College', 'The Medical College, North Grove Street. Dr. Parkman went in. Most of him didn’t come out.'],
  ['2026-12-06', 'the Dime Museum', 'Scollay Square, and the dime museums. Ten cents to see a wonder, and the wonder got nothing.'],
  ['2026-12-13', 'Boon Island', 'Boon Island, off York, Maine. December 1710. Fourteen men on a rock. You know the rest, or you will.'],
  ['2026-12-20', 'Chicopee Falls', 'Chicopee Falls, Christmas Eve, 1919. Good French whiskey had come upriver. It wasn’t French, and it wasn’t whiskey.'],
  ['2026-12-27', 'Mount Auburn', 'Mount Auburn Cemetery, Cambridge. December 1910. It’s off the edge of my chart, so the pin’s in the frame. Nobody buried there has complained.'],
  ['2027-01-03', 'the Charles', 'The Charles, 6 November 1872. Two barrels came ashore by the gas-works, and somebody had to open them.']];
const SOUVENIRS = [
  ['2026-11-01', 'A dance card, Pickwick Club, 1925', 'A dance card from the Pickwick Club, the night of the collapse. Three dances pencilled in. The fourth never happened.'],
  ['2026-11-01', 'A spider in a matchbox', 'From John Quincy Adams’s spider diary. He watched them for hours. This one watches back.'],
  ['2026-11-01', 'A scrap of black veil', 'Caught on a bramble on Georges Island. Nobody on the island owns a veil. Nobody living.'],
  ['2026-11-01', 'Morton’s ether inhaler', 'Morton’s inhaler, from the Ether Dome, October 1846. A glass globe, a sponge soaked in ether, a brass mouthpiece. Don’t sniff it. Don’t look at me like that.'],
  ['2026-11-29', 'A strip of very old linen', 'Padihershef’s. Mummy linen. He gave it freely, by which I mean he didn’t object.'],
  ['2026-11-26', 'A turkey wishbone', 'Professor Webster gave the janitor a Thanksgiving turkey. The janitor still went through the wall. Make a wish.'],
  ['2026-12-06', 'A ticket: admit one, ten cents', 'Austin & Stone’s, Scollay Square. Ten cents. The exhibits paid a good deal more.'],
  ['2026-12-13', 'A wedge of cheese, under a cloth', 'From Boon Island. Don’t eat it. Really, don’t.'],
  ['2026-12-20', 'A little brown whiskey bottle, corked', 'From the American House in Chicopee Falls, Christmas Eve, 1919. There’s still a finger of it in the bottom. The cork went in hard, and it stays in.'],
  ['2026-12-27', 'A telephone receiver, its cord cut', 'The receiver off a telephone, its cord cut. December 1910, when they put one in a tomb. Hold it to your ear if you like. Nobody’s on the line. That’s the good news.'],
  ['2027-01-03', 'A scrap of brown paper in wood shavings', 'Out of the barrels in the Charles, November 1872. The shavings told them nothing. The scrap of paper led them to the stable. Always check your packing.']];
/* ---------- Atticus's tunnels: his notes, and the walk into the dark, without a lantern and with one: rooms.js's words (ANOTES and darkWalk's STEPS; a test compares the notes) ---------- */
const ANOTES = ['You are Atticus Nobody. You live here.', 'Petunia is upstairs. She will want to know you are back. Tell her before she finds out.', 'Mind the third stair.', 'Your coat is on the nail. Your hat is on the coat.', 'Do not open the vault before the thaw.', 'If you have forgotten the snuffbox: you sold it. On a Wednesday.', 'Eat something. She will ask.', 'The furnace must not go out.', 'Whatever you found last time, write it down this time.', 'The tide comes in at the hour on the card by the bench. Move the books.', 'Whatever you are looking for, write it down before you go looking.'];
const DARK = ['Ten steps in, the furnace light gives up. You put a hand on the wall. It’s wet, and colder than the air.', 'Your feet find the floor sloping down. Water somewhere, dripping in no rhythm at all.', 'The tunnel bends left. Then left again. Something breathes out, slowly, a long way ahead. Or behind.', 'Left again. A warm glow ahead: the furnace. You’re back where you started, and you never turned round.'];
const LIT = ['Your lantern makes a small room of light, and the tunnel walks along inside it.', 'Old brick, then older stone. Chalk marks at shoulder height: arrows, and a name you nearly read.', 'The way splits. One side smells of the river. The other smells of lilies. Not tonight.', 'The tunnel ends at a brick culvert: a black mouth running off under the street. The water in it moves, and there is no current.',
  'Your lantern throws your shadow on the far wall. Then a second shadow rises beside it, much larger, and it moves when you don’t.', 'You turn back, and the workshop is right there, closer than it should be.'];
/* ---------- the laboratory: the Subject's frame (what you found upstairs, and which bones it is) and the works; rooms.js's FRAME and WORKS, without their pictures (a test compares them) ---------- */
const FRAME = [['teeth', 'the skull'], ['broom', 'the spine'], ['cabinet-key', 'the pelvis'], ['lantern', 'the ribcage'], ['spiders', 'the upper arms'], ['notebook', 'the forearms'], ['splinter', 'the hands'], ['orange-oil', 'the thighs'], ['spectacles', 'the shins'], ['dime', 'the feet']];
const WORKS = [['brain', 'Brain'], ['eyes', 'Eyes'], ['tongue', 'Tongue'], ['larynx', 'Larynx'], ['lungs', 'Lungs'], ['heart', 'Heart'], ['liver', 'Liver'], ['spleen', 'Spleen'], ['stomach', 'Stomach'], ['kidneys', 'Kidneys'], ['guts', 'Guts'], ['pineal', 'Pineal gland']];
const TUNNELS = '2027-01-10';                                          // the day Atticus takes his chain off (UNRELEASED in rooms.js)
/* ---------- the glasshouse: rooms.js's words (SEEDS; a test compares them) ---------- */
const SEEDS = [['Mandragora officinarum', 'Mandrake', 'Plant it at night. When it’s pulled, it screams. Use cotton wool in your ears, or a dog. I prefer cotton wool.'],
  ['Aconitum napellus', 'Wolfsbane', 'Monkshood. A purple helmet of a flower, and every part of it will stop your heart.'],
  ['Atropa belladonna', 'Deadly nightshade', 'Beautiful lady. Three berries for a child, ten for a grown man.'],
  ['Digitalis purpurea', 'Foxglove', 'Dr. Withering found the heart medicine in it in 1785, from a Shropshire herb woman’s recipe.'],
  ['Papaver somniferum', 'Opium poppy', 'Sleep-bringing. Laudanum starts here, and so do a great many sad stories.'],
  ['Hyoscyamus niger', 'Henbane', 'Hag’s herb. Witches’ flying ointment, if you believe the trials. I believe the trials believed it.'],
  ['Datura stramonium', 'Thorn apple', 'Jimsonweed. Jamestown soldiers ate it in 1676 and spent eleven days being very silly.'],
  ['Conium maculatum', 'Hemlock', 'Socrates. Purple spots on the stem. Smells of mice.'],
  ['Artemisia absinthium', 'Wormwood', 'For the absinthe. The green fairy starts as a grey-green leaf.'],
  ['Valeriana officinalis', 'Valerian', 'For sleep. Smells of old socks. Vesalius rolls in it.'],
  ['Ricinus communis', 'Castor bean', 'Castor oil from the seed. Something much worse from the seed as well.'],
  ['Tanacetum parthenium', 'Feverfew', 'For headaches. One of the few things in here that only helps.']];
const MANDRAKE = 'Don’t pull it up. The old herbals say its scream kills whoever hears it. I’ve never tested it. I’ve been tempted.', TENT = ['Atticus brought it back from somewhere he won’t name. It isn’t in any book. Don’t feed it.', 'It likes you. That’s not good news.', 'It ate a sparrow on Tuesday. And a glove. The glove was still on someone.'];
/* ---------- Petunia's kitchen and pantry: what changes there, and what is said about it. `spread`, `bells`, `dw` and `dwdown` are rooms.js's own words (SPREAD, TAKE, BELLS, DW, DW_DOWN; a test compares them). Everything
   from `sets` down is new for the 3D kitchen, drafts for Marie (31 Dec 2026): the taps, the heater, the floor drain, the worktops, the electric icebox ---------- */
/* Celandine's ice cupboard, 1871 (Marie, 2 Jan: "with dishes appropriate to the era"): two sets, changed on Mondays and Thursdays. The pictures, the places and the models are tools/props_icecup.py's */
const CUP = {
  head: 'The latch is stiff and the cold comes out along the floor. Ice on top, wrapped in flannel; the cold falls through the slats to what’s below.',
  things: {
    ice: ['A block of ice, in red flannel', 'Fresh Pond ice, cut last January and packed in sawdust. A hundred pounds of winter, and by Sunday it’s a pan of water.'],
    fowl: ['A cold fowl, one leg gone', 'Roasted Sunday. It’s been supper, and it’ll be soup. She says a bird isn’t finished till it’s finished.'],
    saltpork: ['Salt pork, in brine', 'It goes in the beans, the chowder and the greens. If she could get it in the tea, she would.'],
    milkpan: ['A pan of milk, the cream risen', 'You leave it a night and the cream comes up by itself. So does most of what you need to know about people.'],
    bundle: ['Something in a cloth', 'She says it’s cheese. She’s said so since the spring.'],
    plumpudding: ['A plum pudding, cold', 'There isn’t a plum in it, and there never was. It’s raisins. Nobody’s ever been able to tell me why.'],
    cranberries: ['A bowl of cranberries', 'From the Cape, by the barrel. They keep till March. They bounce, if they’re good. I’ve tested it.'],
    creamjug: ['A redware jug of cream', 'For the porridge, and the cat, and anyone who’s had a fright.'],
    cod: ['A cod’s head, on a plate', 'The cheeks are the best of it. The eyes are for people who didn’t get the cheeks.'],
    foot: ['A calf’s foot, in muslin', 'For jelly. She gives it to the sick. They get better, and I think it’s so they won’t be given more.'],
    pigeonpie: ['A pigeon pie, its feet up', 'The feet are so you’ll know. She doesn’t hold with a pie you have to ask about.']
  },
  sets: [
    [['fowl', [145, 691, 398, 806]], ['creamjug', [422, 676, 550, 801]], ['cranberries', [564, 718, 719, 804]], ['milkpan', [158, 1089, 415, 1197]], ['bundle', [394, 1056, 524, 1195]], ['saltpork', [552, 1014, 750, 1195]], ['ice', [242, 181, 606, 379]]],
    [['pigeonpie', [163, 691, 362, 805]], ['plumpudding', [382, 681, 590, 804]], ['creamjug', [618, 676, 746, 801]], ['cod', [141, 1086, 376, 1197]], ['foot', [381, 1070, 604, 1203]], ['saltpork', [565, 1013, 763, 1195]], ['ice', [242, 181, 606, 379]]]]
};
const KITCHEN = {
  spread: {
    morning0: ['Bread dough rising under a cloth, the coffee pot, eggs in a bowl. Don’t poke the dough. It pokes back.', 'an egg'],
    morning1: ['Pickled beets, a loaf and the butter. Beets for breakfast. I won’t hear a word against it.', 'a pickled beet'],
    morning2: ['A toast sandwich, with more toast, and sheep’s trotters. Toast between two slices of bread: it’s in Mrs. Beeton, for invalids. The trotters are for people who are getting better.', 'a trotter'],
    midday0: ['A goose, half plucked, onions and the cleaver. Feathers everywhere. Vesalius has been helping.', 'a goose wing'],
    midday1: ['Tripe, onions and a jug of milk. Honeycomb tripe, stewed slow. You’ll love it or you’ll leave. Both are fine.', 'a strip of tripe'],
    midday2: ['A calf’s head on the board, and its brains in a bowl. It’s for mock turtle soup. No turtle is involved. Nobody has told the calf.', 'the calf’s tongue'],
    afternoon0: ['A meat pie cooling, and a tray of scones. The scones are for anyone. The pie is for people who are perfectly comfortable not knowing what kind of meat it is.', 'a slice of the pie'],
    afternoon1: ['A jelly setting in its mould, and beets roasting. The jelly is calf’s foot. The beets are beets. Both wobble.', 'a roasted beet'],
    afternoon2: ['A tipsy hedgehog, celery in a vase, and three jellies. The hedgehog is cake, and it’s had more brandy than you have. The celery was the expensive part. That’s why it gets the good glass.', 'an almond off the hedgehog'],
    evening0: ['The soup pot and the roast. Supper, if you’re here for it. Sit anywhere except the end; that’s the cat’s.', 'a kidney'],
    evening1: ['Liver and onions in the pan, and a calf’s heart on the board. Heart is a muscle like any other. It just works harder.', 'a chop'],
    evening2: ['A pigeon pie with its feet up, jellied eels, and mock turtle soup. The feet are there so you know what kind of pie it is. I don’t do that with all my pies.', 'a pigeon’s foot'],
    night0: ['A jar of leeches and the brining crock. The leeches are hungry and so is the crock. Don’t lean on either.', 'a leech'],
    night1: ['A tray of very small bones laid out to dry, marrow bones, and a pie with a tag on it. The tag says DO NOT. Read it again.', 'a very small bone'],
    night2: ['A pot of live eels, and a soused pig’s face. One of the eels is leaving. Let it. I’d like to see how far it gets.', 'an eel'],
    saturday: ['Saturday night: Boston brown bread and a pot of beans, the way the city has had it since before anyone can remember. Even I keep Saturday.', 'a ladle of beans']
  },
  bells: [
    ['the front door', ['The front door. Whoever it is, they pulled the handle and then stepped back. People do, here.', 'The front door. If it’s carol singers, there’s a tin of humbugs on the hall table. If it isn’t, don’t open it.']],
    ['the parlor', ['The parlor. Nobody’s in the parlor. The table’s been tapping again; the bell wire runs right under it.', 'The parlor. They’ll want tea. They always want tea, and they never drink it.']],
    ['the study', ['The study. My study. I’m standing here in the kitchen. Do you see the difficulty.', 'The study. Probably Vesalius, on the desk, on the bell pull. Probably.']],
    ['the library', ['The library. Someone wants a book fetched down from the top shelf. Nobody here is tall enough.', 'The library. It rings when a book falls. Two books, two rings. I count them.']],
    ['the laboratory', ['The laboratory. If that bell rings twice, stay in the kitchen.', 'The laboratory. The wire runs past the galvanic battery. It rings in thunderstorms all by itself.']],
    ['Madam’s room', ['Madam: that’s me. I’m down here. I don’t ring for myself.', 'My own bell. I keep a hatpin on the pull so nobody else touches it. Somebody has.']],
    ['Miss Penelope', ['Penelope. She rings for cocoa and then goes back to her typewriter and forgets she rang.', 'Penelope’s bell. Three short rings means she has a story. One long ring means she has a story and it’s about you.']],
    ['the Lodger Wing', ['The Lodger Wing. Mr. Nobody, probably, wanting his supper sent up in the dumbwaiter.', 'The Lodger Wing. Every lodger rings that bell once, their first night. Never again after.']],
    ['the ninth bell', ['The ninth. Somebody painted over its plaque before I came, very thickly. I followed the wire once. It goes into the wall and down.', 'That one. It rang the night I signed for the house, and on the night the old cook left. I don’t answer it.', 'The ninth bell. I’ve had the wire cut. Twice.']]
  ],
  dw: [
    ['A cup of tea', ['It comes back down empty. And washed. Nobody here washes cups.', 'It comes back down still full, and stone cold, with a note: “Wrong floor.”', 'It does not come back. Somewhere upstairs, someone says “ah.”']],
    ['The cat', ['Vesalius comes back down looking pleased with himself, and with a moth in his mouth.', 'He comes back down. He goes back up on his own. He does this for an hour.', 'He comes back down three minutes later, with the ham.']],
    ['The ham', ['The ham does not come back. The rope is very slightly lighter.', 'It comes back with one bite out of it. A neat bite. Small teeth. Very small teeth.', 'The ham comes back down. It is wearing a hat.']],
    ['The jar from the bathtub', ['It comes back with a label written on it: “NOT IN THE TUB.” That’s my handwriting. I don’t remember writing it.', 'It comes back down. The thing in the jar has turned round to face the other way.', 'It comes back with a second, smaller jar. Nobody sent that one.']],
    ['A note for Atticus', ['The note comes back. Under your words, in brown ink: “No.”', 'The note comes back folded into a very small bird. It flies out of the window.', 'The note comes back blank. All of it. Even your part.']],
    ['Yourself', ['You do not fit. You knew you wouldn’t fit. You tried anyway, and so did everyone who ever lived here.', 'You fold yourself in. The rope creaks, the box lurches, and you get as far as the second floor before you think better of it.']]
  ],
  dwdown: ['A single glove comes down. Left hand. Still warm.', 'A cup marked with somebody’s name comes down. It’s full of buttons.', 'A tray comes down with a boiled egg on it, still in its cup, and a spoon bent double.', 'A bone comes down. A small one. Not one of yours. Probably.', 'A letter comes down, sealed in black wax, addressed to “Whoever rang.”', 'Nothing comes down. Then the rope moves on its own, up, and up, and up.', 'Vesalius comes down. He wasn’t sent up. Nobody ever sends him up.'],
  sets: {
    hoosier: [['A rolling pin and a yellow bowl', 'The rolling pin. For pastry, mostly.'], ['Biscuits, cut and waiting for the oven', 'Biscuits. The first one out goes to Atticus. He doesn’t eat it. He likes to hold it while it’s warm.'], ['Apples, for a pie', 'Apples, for a pie. One of them has been polished. Not by me.']],
    tea: [['The tea things', 'The pot holds six cups. There are never six of us. It’s always empty anyway.'], ['A chocolate cake under glass, one slice gone', 'Chocolate cake. That slice was gone when I came down. Nobody has confessed. Nobody ever does.'], ['Dried flowers in a jug', 'Yarrow, rose and lavender. My aunt’s jug, and my aunt’s way of drying them. I only do the dusting.']],
    drain: [['A big white jug', 'It leaks at the lip. So will you, at its age.'], ['Last night’s plates, draining', 'Last night’s plates. I counted them twice. There’s one we didn’t use.'], ['Carrots, scrubbed', 'They’re supposed to help you see in the dark. I’ve never needed the help.']],
    slate: [['A cheese under glass', 'Cheddar, on the cold slate. The glass is to keep the smell in. The cheese doesn’t mind.'], ['A pie, keeping cool', 'That’s tomorrow’s. I know how many slices it has. So does it.'], ['A brawn on a plate, and two onions', 'Brawn. Some people say head cheese. There’s no cheese in it. There is a head in it.'],
      ['A pigeon pie with its feet up, and a bowl of sheep’s trotters', 'The trotters want four hours on a low fire. They’ve walked further than most of my guests. The pie’s for tomorrow, and as you see, it’s pigeon.'], ['A tipsy hedgehog on a stand, and a crock with a flat iron on its lid', 'The hedgehog’s cake. The crock is eels. That’s what the iron is for, and it isn’t heavy enough.']]
  },
  tapcold: ['Cold. It comes all the way from the Quabbin, which is a great deal of trouble for a glass of water.', 'There are four towns at the bottom of the reservoir this came from. You can hardly taste them.'],
  taphot: ['Hot. It takes a count of twenty. I count to nineteen and put my hand in anyway.', 'Hot water in the kitchen, at a turn of the wrist. My aunt would have called it showing off.'],
  taphotout: ['The hot tap, running cold. The heater’s out. Light it first.', 'That says hot. It’s being hopeful. Light the heater.'],
  heateron: ['Whoomp. That’s the little one lit. Its big brother is up in the bathroom, and has worse manners.', 'Lit. Blue flame, small window. If it goes yellow, open the back door and don’t strike anything.'],
  heateroff: ['Out. Cold hands, cold plates.', 'Off. It ticks for a while as it cools. That’s only the copper.'],
  drain: ['A drain, for washing down the floor. That’s what it was put in for. That isn’t all that uses it.', 'Don’t stand on it. It doesn’t care for the weight, and it can reach.'],
  drainup: ['The grate lifts by itself, very politely, and something comes up through the floor to see what’s for supper.', 'Mind your feet. It’s come up the short way.'],
  draindown: ['Down it goes, and the grate drops after it. It has lovely manners, for something with no face.', 'Back you go. It pats the floor twice first. I’ve never found out why twice.'],
  drainleft: 'It’s gone back down. It had a look, and nobody offered it anything.',
  /* what it can be offered off each table: [what it's called on the card, what it does with it (1 eats it, 2 keeps it, 0 hands it back), what Petunia says]. Drafts for Marie, 1 Jan 2027. The sheet's order is NAMES in tools/props_tidbits.py */
  tidbits: {
    sheet: ['egg', 'butter', 'bread', 'beet', 'trotter', 'toast', 'parsley', 'feather', 'onion', 'liver', 'tripe', 'brain', 'tongue', 'scone', 'pie', 'jelly', 'hedgehog', 'celery', 'roast', 'kidney', 'potato', 'heart', 'pigeonfoot', 'eelround', 'meatball', 'lemon', 'leech', 'brined', 'smallbone', 'marrow', 'donot', 'eel', 'pigear', 'beans', 'brownbread', 'spoon', 'button', 'key', 'thimble', 'eye', 'tooth', 'dough', 'book'], tile: 144, cols: 7,
    of: { morning0: ['egg', 'bread', 'butter', 'dough'], morning1: ['beet', 'bread', 'butter'], morning2: ['trotter', 'toast', 'butter', 'bread', 'parsley'], midday0: ['liver', 'onion', 'feather'], midday1: ['tripe', 'onion', 'butter'], midday2: ['brain', 'tongue', 'parsley', 'egg'], afternoon0: ['scone', 'pie', 'butter'], afternoon1: ['jelly', 'beet', 'bread'], afternoon2: ['hedgehog', 'jelly', 'scone', 'celery'],
      evening0: ['roast', 'kidney', 'bread', 'potato'], evening1: ['liver', 'heart', 'onion'], evening2: ['pigeonfoot', 'meatball', 'pie', 'eelround', 'lemon'], night0: ['brined', 'bread', 'liver', 'leech'], night1: ['marrow', 'smallbone', 'bread', 'donot'], night2: ['pigear', 'eel', 'bread', 'lemon'], saturday: ['beans', 'brownbread', 'butter'] },
    say: {
      egg: ['An egg', 1, 'It took the egg down whole. In a minute it’ll send the shell back up, and there won’t be a crack in it.'],
      dough: ['A pinch of raw dough', 0, 'It’s had raw dough before. It rose. It won’t make that mistake twice.'],
      butter: ['A pat of butter', 1, 'Now it can’t get a grip on anything. Give it a minute.'],
      bread: ['The heel of the loaf', 1, 'It likes the heel. So do I. We’ve had words about it.'],
      beet: ['A slice of beet', 1, 'It’s fond of beets. I knew there was something I liked about it.'],
      trotter: ['A sheep’s trotter', 1, 'Bone and all. You’ll hear it cracking down there for a while.'],
      toast: ['A corner of the toast sandwich', 0, 'It felt all round the edges and gave it back. I don’t blame it.'],
      parsley: ['A sprig of parsley', 0, 'It wore the parsley for a moment. Then it gave it back.'],
      feather: ['A goose feather', 2, 'It doesn’t eat the feathers. It saves them. I don’t know what it’s making.'],
      onion: ['A ring of raw onion', 1, 'It tried the ring on first. Then it ate it.'],
      liver: ['A bit of liver', 1, 'It has never once said no to liver.'],
      tripe: ['A strip of tripe', 1, 'It held on to that one for a while. I think it thought it was a relation.'],
      brain: ['A bit of brain', 1, 'It took its time over that. You could almost see it thinking.'],
      tongue: ['A slice of tongue', 1, 'A tongue, and no mouth that I’ve ever found. It managed.'],
      scone: ['A scone', 1, 'It took the whole scone apart to get at the currants. I do that.'],
      pie: ['A forkful of the pie', 1, 'It didn’t ask what was in it. That’s what I call manners.'],
      jelly: ['A spoonful of jelly', 1, 'The jelly wobbled. It wobbled back. They got on very well.'],
      hedgehog: ['A slice of the hedgehog', 1, 'That slice was mostly brandy. Expect singing in the pipes.'],
      celery: ['A stick of celery', 0, 'It snapped the celery in two and gave me back both halves.'],
      roast: ['A slice off the roast', 1, 'It’ll want gravy next time. It remembers who forgot the gravy.'],
      kidney: ['A kidney', 1, 'It’ll be back for the other one. It knows they come in pairs.'],
      potato: ['A potato', 0, 'It threw the potato back. I don’t know what the potato did.'],
      heart: ['A piece of the heart', 1, 'It held that up close for a while before it ate it. I think it was listening.'],
      pigeonfoot: ['A pigeon’s foot', 1, 'It shook hands with the foot first. Then it ate it.'],
      eelround: ['A round of jellied eel', 0, 'It won’t eat eel. It put the piece back in the dish, very gently.'],
      meatball: ['A forcemeat ball', 1, 'It rolled that three times round the drain before it ate it.'],
      lemon: ['A slice of lemon', 0, 'Have you ever seen one of those pucker, from top to bottom? Now you have.'],
      leech: ['A leech', 0, 'They took hold of each other. The leech let go first.'],
      brined: ['Something out of the brining crock', 1, 'I didn’t see what you fished out of there. It did, and it’s delighted.'],
      smallbone: ['A very small bone', 2, 'It didn’t eat that one. It’s gone to put it somewhere safe.'],
      marrow: ['A marrow bone', 1, 'It had the marrow out in one go, and no spoon. I’m a little envious.'],
      donot: ['A bit of the pie marked DO NOT', 0, 'It read the tag and gave it back. So it can read.'],
      eel: ['One small eel', 2, 'It didn’t eat the eel. It’s seeing it home.'],
      pigear: ['The pig’s ear', 1, 'Nice and crisp. You could hear that from the hall.'],
      beans: ['A spoonful of beans', 1, 'Beans on a Saturday. It’s been in Boston longer than I have.'],
      brownbread: ['A slice of brown bread', 1, 'It gave the brown bread a squeeze first, to see if it was fresh. It was.'] },
    head: 'It’s come up hungry. Here’s what we’ve got. What will you give it?', more: 'It’s still here, so I suppose it’s still hungry. What else?', nomore: 'You’ve offered it everything we’ve got. It can have its supper when I have mine.',
    hint: 'It keeps leaning toward the table. Tap it, and give it a bite of something.', again: ['Back again. You fed it, so now it knows you.', 'Up it comes. It went straight past me. It’s looking for you.'], left: 'It waited a while, and then it went home. It’s not greedy.',
    full: 'That’s three. It’s had enough. Wait there, it’s gone down to get something.', pays: 'It’s left you %, by the drain. That’s the rent.', pickup: 'Pick it up for me, would you?', drawer: 'What the Lodger’s paid so far. I keep it in the dresser, under the good china.',
    ask: 'Ask what it would like instead', asked: 'I asked. It’s gone to look it up.', fetch: 'It’s gone back down. It’s thought of something.', brings: 'It’s brought up one of my cookbooks. It’s holding the place. Have a look.', reshelve: 'Not tonight. Put the book back', back: 'It’s putting it back on the shelf. It’ll dry.',
    // the pages it holds open: [the book, as on the shelf, the page, where to read it, what Petunia says]. Every one is really in the book (checked 2 Jan 2027)
    books: [
      ['Hannah Glasse, The Art of Cookery Made Plain and Easy (1747)', '“To make an Egg as big as Twenty”', 'https://archive.org/details/artofcookerymade00glas', 'I asked if one ordinary egg would do. It tapped the page again.'],
      ['Hannah Woolley, The Queen-like Closet (1670)', '“The Snail water excellent for Consumptions”', 'https://www.gutenberg.org/ebooks/14377', 'Snails and earthworms, in wine and ale. I think it’s been reading that book as a drinks list.'],
      ['Amelia Simmons, American Cookery (Hartford, 1796)', '“To make a fine Syllabub from the Cow”', 'https://www.gutenberg.org/ebooks/12815', 'You milk the cow straight into the cider. It wants a cow in the kitchen. I’ve said no before.'],
      ['Mary Randolph, The Virginia House-Wife (1824)', '“Oyster cream,” in with the ice creams', 'https://www.gutenberg.org/ebooks/12519', 'Oyster ice cream. That’s the first thing we’ve ever agreed on.'],
      ['Dr. Kitchiner, The Cook’s Oracle (1817)', '“To make Forty Peristaltic Persuaders”', 'https://www.gutenberg.org/ebooks/28681', 'Those are pills, to hurry things along. I don’t know how much of it there is down there, and I’m not going to be the one who finds out.'],
      ['Mrs. Beeton, The Book of Household Management (1861)', '“Collared Eel”', 'https://www.gutenberg.org/ebooks/10136', 'It doesn’t want that made. It’s showing me the page so I’ll tear it out.'],
      ['Lydia Maria Child, The Frugal Housewife (Boston, 1829)', 'A spoonful of ashes in cider, for a sick stomach', 'https://www.gutenberg.org/ebooks/13493', 'I told it not to eat so fast.'],
      ['Gray, Anatomy (1858), the kitchen copy', 'No page in particular', 'https://archive.org/details/anatomydescripti1858gray', 'I’ve explained that it isn’t a cookbook. It’s marked eleven pages.'] ],
    rent: { spoon: ['a teaspoon', 'One of mine. I’ve been eating my egg with a fork since October.', 'Straight into the drawer. Tomorrow I’ll eat my egg like a lady.'], button: ['a brass button', 'Off a sailor’s coat. Somebody’s been polishing it.', 'In the drawer. If he comes back for it, he’ll have to describe the coat.'], key: ['a key', 'It doesn’t fit anything in this house. I’ve been round twice.', 'In the drawer. Tomorrow I’ll try it on next door.'], thimble: ['a thimble', 'That’s my thimble. I lost it upstairs.', 'In the drawer, until I’ve got somebody to sew.'], eye: ['a glass eye', 'A brown one. Have a look at the lodgers, would you, and see who’s squinting.', 'In the drawer, face down. I don’t want it watching the spoons.'], tooth: ['a gold tooth', 'Nobody’s come asking for it. I don’t think he will.', 'In the drawer. I’m saving up for a set.'] }
  },
  icehead: 'White enamel outside, and electric since 1930. I still call it the icebox. The old one dripped; this one hums. Tap anything.',
  things: {
    milk: ['A bottle of milk', 'From the dairy on Charles Street. Atticus can’t drink it. He likes to watch me drink it, which is worse.'],
    butter: ['Butter in a crock', 'Butter. Salted, because I am not a monster.'],
    heart: ['A heart on a china plate', 'Home is where the heart is. Second shelf, exactly as the sampler says. It isn’t for supper.'],
    cheese: ['A wedge of cheese', 'Cheddar. Hard as a boot. Shipwrecked men would have killed for it. One or two did.'],
    eggs: ['A bowl of eggs', 'Eggs. One of them is not a hen’s. I’m keeping it warm on the off chance. Well, cold. On the off chance.'],
    oysters: ['A jar of oysters in brine', 'Oysters, a penny apiece at the market. Boston eats them by the barrel. So, now and then, do the barrels.'],
    brain: ['A brain in a pudding basin', 'Labelled NOT PUDDING, in my hand, underlined. There was an incident.'],
    eyes: ['A jar of eyes', 'They do follow you. It’s the brine. Mostly.'],
    hand: ['A hand wrapped in muslin, labelled MONDAY', 'Monday’s hand. There is no Tuesday’s hand. Don’t ask about Tuesday.'],
    lemon: ['A single lemon', 'A lemon. Perfectly ordinary. It is the most suspicious thing in here.'],
    trays: ['Two trays of ice, in the little freezing box', 'Ice, out of a tray, in cubes. The iceman used to carry it in on his shoulder and stay for coffee. Progress.'],
    cod: ['A cod’s head on a plate', 'For chowder. It was looking at me when I bought it, and it hasn’t stopped.'],
    beets: ['A jar of pickled beets', 'Beets, from the table. Atticus says they look like something else. He would know.'],
    foot: ['A foot wrapped in muslin, labelled THURSDAY', 'Thursday’s foot. Monday’s hand has been asking after it.'],
    jelly: ['A red jelly on a plate', 'Calf’s foot, with claret. It wobbles when you open the door. It wobbles a little before you open the door.'],
    tongue: ['A cold tongue', 'Ox. It keeps its own counsel, which is more than I can say for most tongues in this house.'],
    kidneys: ['A bowl of kidneys', 'For the pie. An even number, always. If you count an odd number, shut the door and tell me.'],
    soup: ['A covered pot of soup', 'Yesterday’s soup. It’s better the second day. By the fourth day it has opinions.'],
    bottle: ['A green bottle, corked and tied down', 'Ginger beer. I tied the cork. It has been working at the string.'],
    wellington: ['Leftovers: beef Wellington', 'Beef Wellington. It’s supposed to be that color in the middle. I checked it against something I know better.'],
    lomein: ['Leftovers: a carton of lo mein', 'Lo mein, from Beach Street. It’s better cold, at four in the morning, standing up. Most things are.'],
    stargazy: ['Leftovers: a stargazy pie, with the fish looking out', 'Stargazy pie. It’s Cornish. The fish look up so the oil runs back into the crust. That’s the reason they give you.'],
    duck: ['Leftovers: duck with orange', 'Duck à l’orange, one leg. There were two. Atticus says he had neither, and he said it with his mouth full.'],
    bananas: ['Leftovers: bananas wrapped in ham, under hollandaise', 'Bananas in ham, with hollandaise. It was in a magazine, with a photograph. And people call me unnatural.'],
    pierogi: ['Leftovers: pierogi with fried onions', 'Pierogi, from the church ladies in Dorchester. They said I looked thin. Nobody has said that to me in a century.'],
    aspic: ['Leftovers: shrimp, eggs and peas in aspic', 'Shrimp, eggs and peas, in aspic. I’ve kept worse things in jelly. I labelled those.'],
    maki: ['Leftovers: rolls of rice, seaweed and raw fish', 'Raw fish and cold rice. They told me it was an acquired taste. I’d acquired it before I got my coat off.'],
    sandwich: ['Leftovers: half a peanut butter and pickle sandwich', 'Peanut butter and pickle. Atticus made it, and ate half. I’ve known him all this time and I still have questions.'],
    tamales: ['Leftovers: tamales', 'Tamales, from a lady in East Boston. There were a dozen. I’m not going to discuss it.'],
    harvardbeets: ['Leftovers: Harvard beets', 'Harvard beets. They’re only beets in sugar and vinegar, but they went to a good school.'],
    borscht: ['Leftovers: a bowl of borscht', 'Borscht, with sour cream. Atticus took one look, went white, and thanked me. I haven’t told him it’s beets.'],
    peppers: ['Leftovers: stuffed peppers', 'Stuffed peppers. You take the lid off, scoop out the insides, put in something better, and sew it up. I skipped the last part.'],
    pigeonpie: ['Leftovers: a pigeon pie, with three of the feet', 'Pigeon pie. You stand the feet in the middle of the crust, so everyone can see what’s in it. Mrs. Beeton says so. I’d like it done with more things.'],
    eels: ['Leftovers: jellied eels', 'Jellied eels. You boil them, and they set by themselves. Nobody has to add anything. I find that considerate.'],
    hedgehog: ['Leftovers: a tipsy hedgehog', 'A tipsy hedgehog. It’s sponge cake, soaked in wine and brandy, with almonds for the spines. Vesalius won’t go near it.'],
    trotters: ['Leftovers: sheep’s trotters in parsley sauce', 'Sheep’s trotters. There are six feet. That’s a sheep and a half, and nobody will tell me about the half.'],
    pigface: ['Leftovers: a soused pig’s face, with a lemon', 'Soused pig’s face. Boil it, press it, keep it in brine. He looks better than some of the lodgers do at breakfast.'],
    toastsandwich: ['Leftovers: a toast sandwich', 'A toast sandwich. Toast, between two slices of bread. It’s for invalids. If you can finish it, you were never that ill.'],
    basket0: ['A basket of beets, with their tops', 'Beets. Red, gold, and one with rings like a target. If you find a stain in this house, it’s beets. That’s what I say, and I’m sticking to it.'],
    basket1: ['A basket of carrots, parsnips and radishes', 'Carrots, parsnips, radishes. Everything in that basket was buried and dug up again. I feel we understand each other.'],
    basket2: ['A basket of leeks, a cauliflower and half a red cabbage', 'Leeks, a cauliflower, and a red cabbage I cut in half to see. It’s very like the thing in the pudding basin. So is the cauliflower.'],
    basket3: ['A basket of artichokes, eggplants and beets', 'Artichokes. You peel off the outside, leaf by leaf, until you get to the heart. I find it restful.']
  },
  left: { wellington: [237, 91, 118], harvardbeets: [209, 68, 104], pigeonpie: [200, 114, 100], lomein: [153, 174, 75], hedgehog: [232, 104, 116], stargazy: [210, 101, 105], pigface: [232, 163, 116], duck: [237, 86, 118], borscht: [214, 104, 107], eels: [206, 99, 103], bananas: [209, 66, 104], pierogi: [205, 67, 102], trotters: [199, 86, 99], aspic: [228, 100, 114], peppers: [228, 98, 114], toastsandwich: [214, 94, 107], maki: [201, 90, 100], sandwich: [224, 68, 112], tamales: [242, 89, 121] },      // the leftovers, in the order they come (a weird Victorian dish every two or three changes): each picture's size, and where its middle is (tools/props_icefood.py sprite prints them)
  baskets: [[549, 211, 282], [516, 202, 258], [516, 204, 258], [537, 220, 258]],      // and the four baskets of vegetables
  ice: [
    [['trays', [173, 157, 412, 272]], ['milk', [460, 206, 548, 456]], ['butter', [604, 333, 746, 460]], ['heart', [127, 685, 369, 820]], ['cheese', [332, 731, 472, 812]], ['eggs', [448, 696, 613, 816]], ['oysters', [637, 630, 748, 817]], ['brain', [136, 1026, 341, 1200]], ['eyes', [345, 1017, 465, 1205]], ['hand', [488, 1124, 710, 1201]], ['lemon', [653, 1126, 751, 1207]]],
    [['trays', [173, 157, 412, 272]], ['beets', [474, 281, 588, 460]], ['milk', [640, 207, 728, 457]], ['heart', [127, 685, 369, 820]], ['cod', [395, 705, 631, 817]], ['lemon', [644, 739, 742, 820]], ['soup', [118, 1014, 378, 1201]], ['tongue', [336, 1103, 609, 1203]], ['foot', [544, 1068, 769, 1202]]],
    [['trays', [173, 157, 412, 272]], ['bottle', [455, 181, 535, 461]], ['milk', [649, 206, 737, 456]], ['heart', [127, 685, 369, 820]], ['jelly', [368, 702, 586, 817]], ['kidneys', [580, 735, 779, 817]], ['eyes', [138, 1017, 259, 1205]], ['brain', [262, 1026, 467, 1200]], ['hand', [497, 1127, 719, 1204]]]]
};
const JARS = {
  spleen: ['A jar on the bench: a spleen', 'The spleen. The man who gave it dug eleven years on a ghost’s say-so and found clay. Vent it, the doctors said. He did, at length, and look where it got him.'],
  kidneys: ['A jar by the potions: a pair of kidneys', 'The kidneys. Poison leaves by way of them, which is how the nurse was caught, and how I know these two were in good order. Until they weren’t.'],
  stomach: ['A jar on the dresser, by the cups: a stomach', 'The stomach. Found full. It has sat on the dresser all these years with a spoon of molasses for company, and the molasses has not let go.'],
  tongue: ['A jar on the whatnot: a tongue', 'The tongue. It belonged to a lady who lent it to the dead at a dollar a sitting. Hold it to the light and you’ll see it still wants to say something.'],
  eyes: ['A jar on the bar cart: a pair of eyes', 'A pair of eyes. Wood alcohol goes for the eyes first; these two never saw the new year. Mind the bottle beside them. It isn’t labelled either.'],
  heart: ['A jar on the piano: a heart', 'The heart, on a day for hearts. Dr. Hunt kept hers thirty years in practice and the medical men never once let her sit beside them. It’s a good strong one.'],
  guts: ['A jar on the plan chest: the guts', 'The guts. Not a sea serpent’s. Something that saw a sea serpent and never got over it. The longest thing I own, and I am obliged to coil it.'],
  lungs: ['A jar on the console table: a pair of lungs', 'The lungs, from a lodger who went the way of the Browns of Exeter. Her people dug her up to be sure. I’d have told them what they’d find for a shilling and saved them the shovel.'],
  larynx: ['A jar by the jewel box: a larynx', 'The larynx. She hung all night from an oak and walked home in the morning, hoarse. The rope’s mark is still on it. The oak was less lucky.'],
  brain: ['A jar on top of the chained case: a brain', 'The brain. An iron bar once went clean through one very like it, and the man got up and asked after his dinner. This one hasn’t asked for anything.']};
/* what the bathroom mirror writes back, word for word from rooms.js (a test compares them) */
const MIRROR = [
    [/\b(who|what) are you\b/i, ['a lodger, like you', 'older than the glass', 'Celandine. Tell Petunia to sit up straight. — C.']],
    [/\b(hello|hi|hey|good (evening|morning|night))\b/i, ['hello', 'hello yourself', 'I see you', 'Finally, a caller. — C.']],
    [/\b(help|scared|afraid)\b/i, ['you are safe here', 'light a candle', 'not in this house', 'Nothing here will hurt you. Not tonight. — C.']],
    [/\b(petunia|pickman)\b/i, ['she knows', 'upstairs', 'behind you', 'My niece. She never visits. — C.']],
    [/\b(atticus)\b/i, ['downstairs', 'he hears you', 'tell him nothing', 'That boy owes me a waltz. — C.']],
    [/\b(celandine|aunt)\b/i, ['Present. — C.', 'You rang? — C.', 'Don’t touch my hat in the attic. — C.']],
    [/\b(love)\b/i, ['so did I', 'once', 'black ribbon', 'The letters behind the book. Ask her. — C.']],
    [/\b(planet|portal|linen|astrology|stars)\b/i, ['not yet', 'the planets in a row', 'Count the days in my ephemeris. — C.']],
    [/\?$/, ['yes', 'no', 'ask the ball', 'after the thaw', 'not in this house', 'Yes, dear. — C.', 'Certainly not. — C.']]];
const MDEF = ['I see you', 'behind you', 'stay', 'not yet', 'we were here first', 'who let you in', 'Lovely handwriting. — C.', 'wipe it before she sees'];
const MPET = ['There’s no one in the mirror. It’s condensation. I’m a woman of science.', 'If that was Aunt Celandine, she can stop it. She’s been dead since 1871 and she still interrupts.', 'Don’t encourage it.', 'The steam writes back sometimes. I don’t. Mostly.'];
const BAR = [
  ['port', 'Port, in the crystal decanter'],
  ['amontillado', 'Amontillado'],
  ['madeira', 'Madeira'],
  ['absinthe', 'Absinthe, with the slotted spoon'],
  ['gin', 'Old Tom gin'],
  ['cherry', 'Cherry brandy'],
  ['chartreuse', 'Chartreuse'],
  ['resurrect', 'The Resurrectionist (hers)'],
  ['dust', 'Graveyard Dust (hers)'],
  ['ethanol', 'Spirits of wine, 190 proof']];
const dayNow = () => { const q = new URLSearchParams(location.search); try { return q.get('today') || window.PecHours.at(new Date(q.get('hourt') ? q.get('hourt') + ':00-05:00' : Date.now())).day; } catch (e) { return new Date().toISOString().slice(0, 10); } };   // Boston's day, or the one asked for
const MAPS = [
  ['ep01', 'Beach Street', 'Episode 1: Forty Feet Down', 'episodes/ep01-forty-feet-down.html'],
  ['ep02', 'Boston Harbor', 'Episode 2: The Lady in Black', 'episodes/ep02-lady-in-black.html'],
  ['ep03', 'The Ether Dome', 'Episode 3', 'episodes/ep03-ether-dome.html'],
  ['ep04', 'The Medical College', 'Episode 4: A Turkey for Mr. Littlefield', 'episodes/ep04-turkey-for-mr-littlefield.html'],
  ['ep05', 'Scollay Square', 'Episode 5: Worth His Weight in Dimes', 'episodes/ep05-worth-his-weight-in-dimes.html'],
  ['ep06', 'Boon Island', 'Episode 6: Boon Appétit', 'episodes/ep06-boon-appetit.html'],
  ['ep07', 'The Whiskey’s Road', 'Episode 7: A Long Winter’s Nap', 'episodes/ep07-a-long-winters-nap.html'],
  ['ep08', 'Mount Auburn', 'Episode 8: The Telephone in the Tomb', 'episodes/ep08-the-telephone-in-the-tomb.html'],
  ['ep09', 'The Barrels’ River', 'Episode 9: The Barrels in the Charles', 'episodes/ep09-the-barrels-in-the-charles.html', '2027-01-03'],
  ['padihershef', 'Padihershef’s Journey', 'Bonus episode', 'episodes/bonus-padihershef.html']];

/* ---------- what Petunia says about each thing: [what it is, her lines or what it does, a sound with it, a title over it]. Used by the 3D room and by its
   pictures. h: { R, set, say, pick, chord, chirp, lampLine, woke } ---------- */
// the house rules, word for word the ones in rooms.js (a test keeps the two the same)
const RULES = ['Rent is due Fridays, in coin or in curiosities.', 'No specimens in the bathtub.', 'Do not feed Vesalius, the cat, after midnight. He will tell you he hasn’t eaten. He has.',
  'Come in as late as you please. If something else comes in with you, it pays rent too.',
  'The cellar opens to lodgers who have found five specimens, or have a hand in The Works, or belong to the Society. The cellar knows which.',
  'Gentlemen callers leave their hats in the hall. Ladies may keep theirs, and their hatpins.', 'Anything left on the slab overnight is considered donated.',
  'Keep the lid down. Whatever comes up the pipes, do not feed it.'];
const FAMILY = { celandine: ['Great-Aunt Celandine', 'The medium. She signs everything “C.”, including, lately, the bathroom mirror.'], ambrose: ['Uncle Ambrose', 'He looked exactly like Lévi’s drawing of Baphomet. The family took it as a compliment.'],
  delphine: ['Delphine, my mother', 'Mother. She cut that silhouette herself, from a mirror, with nail scissors. She was proud of the nose.'], obadiah: ['Captain Obadiah Pickman', 'He sailed out of Salem in 1798 and came back with a crate he never opened. It’s in the attic. Still shut.'],
  hieronymus: ['Cousin Hieronymus', 'He went to one of Mr. Crowley’s parties in 1910 and came back with a tattoo and opinions.'], prudence: ['Great-Grandmother Prudence', 'She married at sixteen, buried three husbands, and kept the rings in a jar on the mantel. Labelled.'],
  lucretia: ['Aunt Lucretia', 'Poisoner. Allegedly. Acquitted, definitely. She made wonderful jam.'], josiah: ['Josiah Pickman, 1692', 'He sat on a jury in Salem in 1692. We don’t talk about which way he voted. We don’t talk about him at all, so I’ve put him in the corridor.'] };
// the pictures hung in crowds on New Year's Eve (tools/dress.py taps puts a hung-<kind> box in room.json for each): drafts for Marie, 1 Jan
const HUNG = {
  concert: ['A concert bill: Grand Concert of Vocal and Instrumental Musick', ['Doors at eight. Nobody who went could tell me afterwards what time they left.']],
  waltz: ['Sheet music, framed: The Midnight Waltz', ['Three beats to the bar. In this house you’ll sometimes hear a fourth.']],
  nocturne: ['Sheet music, framed: Nocturne for an Empty House', ['It’s written for an empty house. It’s never been played in one. I’ve checked, and there was always somebody.']],
  dirge: ['Sheet music, framed: A Dirge, in four sharps', ['Four sharps can be a cheerful key or a miserable one. It depends who’s been left what.']],
  polka: ['Sheet music, framed: The Bone Polka', ['As danced by Persons of Taste. You want loose hips for it. Mr. Bones does it beautifully.']],
  clefs: ['A treble clef, framed', ['A treble clef. Look at it long enough and it’s an ear.']],
  lyre: ['A picture of a lyre', ['They say the first lyre was a tortoise shell, strung with gut. Somebody looked at a tortoise and thought of music. I think of soup.']],
  petunia: ['A botanical plate: Petunia violacea', ['Petunia violacea. She’s sticky. Small flies land on her and never leave, and she doesn’t eat them. That’s where we differ.']],
  fern: ['A botanical plate: the royal fern', ['Osmunda. It has no flowers, so people decided the seed must be invisible, and that carrying it would make you invisible too. I’ve never met anyone who managed it. I suppose I wouldn’t know.']],
  poppy: ['A botanical plate: the opium poppy', ['Papaver somniferum. You cut the pod and it weeps, and the weeping is the useful part.']],
  feather: ['A plate of a peacock’s feather', ['They say a peacock’s feather indoors brings bad luck. This one’s been up for years, and look how well I’m doing.']],
  moths: ['A case of moths, pinned and labelled', ['One line each, on the labels. It’s as much as most of us get.', 'I didn’t catch them. They came in to the lamp one night and wouldn’t leave. I know how they felt.']],
  sea: ['A little painting of the sea by moonlight', ['Mine. I paint the sea, and that ship turns up. I’ve stopped asking it where it’s bound.', 'It gets a little darker every year. That’s only the varnish. I’m nearly sure.']],
  diploma: ['A diploma from the Lantern & Lancet', ['You have to stand very close to read the small print. That’s how they get you.']],
  instruments: ['A plate of surgeon’s instruments', ['“Of the present day,” it says. It was, when I hung it. Figure three still gets out now and then.']],
  crest: ['The crest again, in a frame', ['We had it done twice, in case anybody sat down and forgot whose room it was.']],
  heavens: ['A chart of the heavens', ['A planet, a comet, and some stars that don’t match any sky I know. Celandine says to wait.']],
  gray: ['A plate from Gray’s Anatomy', ['From Gray’s. Dr. Carter drew these, and Mr. Gray had his name set in smaller type. I say it out loud when I walk by. Carter.', 'Mr. Gray died at thirty-four, of smallpox, nursing his nephew. The nephew lived. I think of that when I’m cross about the type.']],
  sil: ['A silhouette in an oval frame', ['I don’t know who this is. They came with the frame. I hadn’t the heart to turn them out.', 'Two minutes with the scissors, and it’s the nose that lasts.', 'I bought this one for the frame. Lately it’s begun to look like family.']]
};
const hung = (...kinds) => Object.fromEntries(kinds.map(k => ['hung-' + k, HUNG[k]]));
function linesFor(h) {
  const dose = i => { const id = ['wake', 'sleep', 'forget', 'nightshade'][i], w = 'Her restoratives. One to wake, one to sleep, one to forget she needs the other two. This is the ' + ['first', 'second', 'third', 'one she won’t talk about'][i] + '.'; if (window.PeculiariumPotion) window.PeculiariumPotion(id, w); else h.say(w); };
  const { R, set, say, pick, chord, chirp, lampLine, woke } = h, note = (type, m, dur, vol, o) => { const P = window.PeculiariumMusic; P.voice(type, P.mtof(m), dur, vol, o); };
  const frame = (t, u) => window.__pbOpen ? say('(Test copy) In the real house this opens: ' + t.toLowerCase() + '.') : h.frame(t, u);
  const shelf = () => { if (window.PeculiariumShelves && window.PeculiariumGames) window.PeculiariumShelves.open('library'); else say('Anatomy, law, folklore, ghost stories, and three copies of Gray’s.'); };
  const pour = id => { h.clink(); if (window.PeculiariumPotion) window.PeculiariumPotion(id, 'From the bar cart in the library.'); };
  const act = (k, words) => { if (!(h.works && h.works(k))) say(words); };                           // what the bathroom does in 3D; in pictures, only her words
  const linen = () => { h.drawer(); h.card('The linen cupboard', [['Reach in behind the linen', () => { h.tone(110, 2.5, 'sine', 0.03, 90); setTimeout(() => h.tone(165, 2, 'sine', 0.02, 140), 400); const may = h.may('beyond');
    h.card('Behind the linen', may ? [['Step through', () => { h.tone(80, 2, 'sine', 0.03, 60); h.leave('beyond', 'Through the sheets, into the cold…'); }]] : [], { list: 'ul', head: 'Your hand goes past the sheets, past the back of the cupboard, and keeps going. The air on the other side is cold and smells of snow and pine. Somewhere a bell is ringing, very far off. Then the wood is there again, solid, and your fingers are dusty.',
      foot: may ? 'The cold keeps coming through. This time the wood doesn’t come back.' : 'Not yet. The family says the way opens when the planets stand in a row. Great-Aunt Celandine kept the dates in her ephemeris. Someone has circled one.' }); }]],
    { list: 'ul', img: ['assets/rooms/linen-open.webp?v=2', 'Inside the linen cupboard: folded sheets and towels, some odd things tucked among them, and a faint glow at the back'], head: 'Sheets, towels, lavender. And a set of false teeth, a porcelain doll’s arm, a horseshoe, and a box that says do not move these.' }); };
  const LEASE = ['A lease for one coal vault, for a term of years I will describe as generous. Signed by the owner’s agent. Countersigned C.', 'C. A common initial. Many people have it. I won’t be taking questions.', 'I drove a very hard bargain with that agent. That is the version I tell, and I tell it well.'];
  const planChest = () => h.card('Maps of the Stories', MAPS.filter(m => !m[4] || dayNow() >= m[4]).map(m => [m[1] + ' (' + m[2] + ')', () => h.card(m[1], [['Back to the drawers', planChest]], { list: 'ul', head: m[2], img: ['images/maps/' + m[0] + '.webp', 'Petunia’s hand-drawn map: ' + m[1]], link: ['The story', m[3]] })]), { list: 'ul', head: 'One drawer for every story. I drew them myself, from memory, so don’t navigate by them.', foot: 'The last drawer is empty. The next story’s. I haven’t drawn it yet.' });
  return {
    parlor: {
      fire: ['The fire', () => { const r = R(); if (woke()) { say('There. It only wanted company.'); return; } set('fire', r.on.fire > 0 ? 0 : 1);
        say(r.on.fire > 0 ? pick('fire', ['There. Apple wood. It smells of somebody else’s orchard.', 'Lit. Mind your skirts, or your trouser cuffs, or whatever you’ve come in.']) : 'Banked. It will keep till I want it.'); }],
      organ: ['The parlor organ', ['A parlor organ. You pump with your feet and pray with your hands, and it wheezes either way.', 'Eleven stops. Vox Humana is the one that sounds like someone crying in the next room.', 'My aunt played hymns on it for the dead. They asked for livelier tunes. She obliged.', 'The piano is in the music room. This is for Sundays, and for calling things up.'], chord],
      stool: ['The organ stool', ['It creaks on the left. Sit on the right, or commit to the creak.']],
      chinacase: ['The china cabinet', ['The good china. It was my grandmother’s, and it has outlived everyone who was told not to touch it.', 'Count the cups if you like. I do, after company.']],
      divan: ['The cosy corner', ['A cosy corner. Every fashionable parlor had one, for sitting out a dance or a proposal. Mine is the only one with a drain in the floor.', 'Lie down. Put your feet up. If you hear someone at the door, it’s only the cat, and if it isn’t, I’ll deal with it.', 'Cushions all the way to the wall. I like to sink.']],
      canopy: ['The canopy', ['Claret damask, hung off a spear. The spear came first. I had to do something with it.', 'It keeps the draught off, and the ceiling out of the conversation.']],
      caruso: ['Caruso, the canary', ['Caruso. He sings at four in the morning. He has never once sung when anyone was listening.', 'He came from a coal mine. He was very good at his job, and he’s retired.', 'Don’t open the door. He doesn’t want to leave. He wants you to think he does.'], chirp],
      chair: ['The caller’s chair', ['That one is for people I haven’t made up my mind about.', 'A lady’s chair. No arms, so there’s room for the skirts. Gentlemen perch on it and suffer.']],
      teatable: ['The tea table', ['It’s only tea. I’d tell you if it weren’t. Probably afterwards.', 'Two cups. I was expecting somebody. You’ll do.', 'Tea. Lapsang, because it smells like a house that has already burned down and has nothing left to fear.', 'One lump or two. The tongs are in the drawer. Use your fingers, I shan’t tell.', 'I read the leaves afterward. Yours, not mine. Mine are always the same.']],
      decanter: ['The decanter', ['Sherry. The other decanter is in the laboratory, and that one isn’t.', 'For guests, and for me when I’ve had guests.']],
      picture_flight: ['Goya’s Witches’ Flight', ['The man under the sheet thinks if he can’t see them, they can’t see him.', 'I bought it for the frame. I kept it for the face.'], null, 'Francisco Goya, Witches’ Flight, 1798'],
      picture_isle: ['Böcklin’s Isle of the Dead', ['He painted it five times. I like to think he was trying to get it right for someone.', 'Böcklin painted five of these. I would like to be rowed out to one of them, eventually, in no great hurry.'], null, 'Arnold Böcklin, Isle of the Dead, 1880'],
      picture_nightmare: ['Fuseli’s Nightmare', ['I sleep on my back on purpose. Let him try.', 'Callers ask why it hangs in the parlor. It keeps the visits short.', 'The little fellow on her chest is an incubus. He came with the frame.'], null, 'Henry Fuseli, The Nightmare, 1781'],
      picture_rosine: ['Wiertz’s Beautiful Rosine', ['Wiertz. A girl and a skeleton, regarding one another. They were both somebody’s Rosine once.'], null, 'Antoine Wiertz, The Beautiful Rosine, 1847'],
      picture_vesalius: ['A plate from Vesalius', ['Vesalius. My namesake’s namesake. The cat has never forgiven me.'], null, 'Andreas Vesalius, De humani corporis fabrica, 1543'],
      picture_fiddle: ['Böcklin, with Death playing the fiddle', ['Death plays the fiddle behind him and he keeps on painting. That’s the way to do it.'], null, 'Arnold Böcklin, Self-Portrait with Death Playing the Fiddle, 1872'],
      picture_sabbath: ['Goya’s Witches’ Sabbath', ['Goya. A meeting I was not invited to, and I am still a little hurt.'], null, 'Francisco Goya, Witches’ Sabbath (The Great He-Goat), 1821–23'],
      picture_burial: ['Wiertz’s Premature Burial', ['Buried too soon. You see why I keep a bell by my bed.'], null, 'Antoine Wiertz, The Premature Burial, 1854'],
      picture_gravedigger: ['Schwabe’s Death of the Gravedigger', ['The gravedigger, and the angel who came for him. She’s very patient with him.'], null, 'Carlos Schwabe, The Death of the Gravedigger, 1895'],
      picture_vangogh: ['Van Gogh’s smoking skeleton', ['A skeleton having a cigarette. I find him restful.'], null, 'Vincent van Gogh, Skull of a Skeleton with Burning Cigarette, 1885–86'],
      mirror: ['The overmantel mirror', ['The overmantel glass. It makes the room twice the size and the fire twice as warm.', 'You’re in it. Good. Not everyone is.', 'My aunt covered it on certain nights. I’ve never found out which ones.']],
      clock: ['The mantel clock', ['Nine minutes past ten. It has been for years, and twice a day it’s quite right.', 'It stopped. Nobody died. I checked.', 'It struck thirteen once. Nobody mentioned it, so neither did I.']],
      vase: ['The blue vases', ['A pair. One of them holds matches. The other one holds somebody’s uncle.']],
      wingchair: ['A wing chair', ['The wings keep the draught off your neck. They also keep you from seeing who’s come in.', 'Sit. The springs only complain for the first minute.', 'Sit. It’s the one room in the house where I’m obliged to be polite.', 'Horsehair under the velvet. It prickles if you tell a lie. I had it made that way.']],
      footstool: ['The footstool', ['Vesalius considers that his. Put your feet on it and see how you get on.']],
      window: ['The street window', ['The street. They look in, I look out. I’m told it’s the neighbours who complain.', 'North light. Kind to paintings, and to me.']],
      curtain: ['The curtains', ['Velvet. It holds the warm in, and the daylight out, when I ask it to.']],
      gasolier: ['The gasolier', lampLine('gas', 'Three globes, one tap. Don’t blow them out. People have, and that was that for them.', 'Out. Give your eyes a minute. The fire does most of the work.')],
      lamp: ['The oil lamp', lampLine('lamp', 'Lit. Whale oil, once. It’s kerosene now, and smells of progress.', 'Out. The wick will smoke a little. So would you.')],
      sconce: ['The gas brackets', lampLine('sconce', 'Both at once. They’re on the one pipe.', 'Down they go. The organ prefers the dark.')]
    },
    library: {                                                              // word for word from rooms.js where rooms.js has the thing; the rest are drafts for Marie (28 Dec)
      shelves: ['Shelves of books, floor to ceiling. Tap to read them.', () => shelf()], 'shelves-r': ['More shelves. Tap to read them.', () => shelf()],
      lectern: ['A great book open on a lectern', () => h.card('The Footnotes', [], { list: 'ul', head: 'Everything that didn’t fit in an episode ends up written in here: the dates, the doubts, the bits I can’t prove.', link: ['Read the transcripts', 'transcripts.html'] })],
      ladder: ['The rolling library ladder', ['It rolls. Wheee. Don’t do that again.', 'The top shelf is where I keep the books I don’t want Atticus reading. He floats. It doesn’t help.']],
      ladderbook: ['A book hung open over a rung of the ladder', ['I was halfway up when I got to the good part.']],
      catalogue: ['The card catalogue: every room, person, episode and curious thing in the house, cross-referenced', () => frame('The card catalogue', 'catalogue.html?embed=1')],
      drawers: ['The reference drawers: every source, for every episode', () => frame('The reference shelf', 'sources.html?embed=1')],
      chair: ['A wing chair by a lamp', ['My chair. It’s still warm. I haven’t been in it.', 'Sit. Read. Pour yourself something from the cart; the lamp stays lit as long as you do.']],
      barcart: ['Petunia’s bar cart: decanters, bottles, the absinthe spoon', () => h.card('The bar cart', BAR.map(b => [b[1], () => pour(b[0])]), { list: 'ul', head: 'Brass and mahogany, and a little sticky. Help yourself. Some of these are hers, and she’ll know.' })],
      ...Object.fromEntries(BAR.map(b => [b[0], [b[1] + ', on the bar cart', () => pour(b[0])]])),
      case: ['A glass case, chained: not for lending', () => { if (h.may('occult')) { h.scrape(); h.step('case'); return; } say(pick('restr', ['Not for lending. Not for reading, mostly. One of them is bound in something it shouldn’t be.', 'The chain isn’t to keep you out. Think about that.', 'Locked. Ask again in February.'])); }],
      window: ['A tall window, with a seat', ['The street. The lamplighter, the late cab, and once, a man carrying a coffin on his own. I didn’t ask.']],
      curtain: ['The curtains', ['South light. It’s lovely, and every year it takes a little more colour out of the bindings.']],
      scrape: ['A scrape on the floorboards', ['The boards were like that when I came.']],
      table: ['The reading table', ['The ring on the baize is from a teacup. I know whose.']],
      tablechair: ['The chair at the table', ['Sit, if you’ve washed your hands.']],
      folio: ['A folio, open at the moon and the tides', ['I’m halfway through that one. Lose my place and I’ll know.']],
      stack: ['Books on the table', ['Overdue. Every one of them. I’m the librarian, so nothing will be done about it.']],
      glass: ['A magnifying glass', ['For small print, and splinters.']],
      piles: ['A pile of books', ['Mind your feet. The one at the bottom is older than the house.', 'The shelves filled up in 1904. I went on buying.', 'I know exactly where everything is. Move one and I won’t.']],
      pilechair: ['Books on the floor by her chair', ['Those are for tonight. The ones underneath were for last night.', 'I can reach every one of them without getting up. It took some arranging.']],
      pileshelf: ['A tall pile of books against the shelves', ['To be put away. Atticus said he’d do it in March. He didn’t say which March.']],
      pilecase: ['A pile of books by the chained case', ['Those came out from behind the chain. They’ve been very quiet, so I’m letting them sit out a while.']],
      lamp1: ['The green-shaded lamp', lampLine('lamp', 'Lit. Green is kinder to the eyes.', 'Out. The gas will have to do.')],
      lamp0: ['The standing lamp', lampLine('lamp', 'Lit, and the green one with it. They’re on the one tap.', 'Out, the pair of them. Finish the page by the gas.')],
      typewriter: ['A typewriter, with a page in it', ['For the catalogue cards. The books don’t mind being typed about. The authors write in.', 'Nothing’s wrong with the E. It just doesn’t care for some words.', 'Leave the page. I know where it was going.'], () => { h.tone(1900, 0.03, 'square', 0.02); h.noise(0.05, 3200, 0.05); }],
      gasolier: ['The gasolier', lampLine('gas', 'Five globes. The bottom shelves still don’t get any of it.', 'Out. Mind the piles on your way to the door.')],
      sconce: ['The gas brackets', lampLine('sconce', 'Both up. You can read the titles now.', 'Down. They’re hard on the bindings.')]
    },
    map: {                                                                  // the same: rooms.js first, drafts for the new things
      chart: ['A great chart of New England. Tap to open the map board.', () => frame('The map board', 'map-board.html?embed=1')],
      shelves: ['The souvenir shelves', ['Something comes home from every story. The shelf fills as the season goes.']],
      globe: ['A globe', ['It spins. It always stops at Boston. I’ve stopped asking why.', 'Somebody has drawn a small skull on Massachusetts.']],
      plan: ['A plan chest: maps of the stories, one drawer each', () => { h.drawer(); planChest(); }],
      charts0: ['A chart of Nantucket Shoals', ['Nantucket Shoals. The sand moves about down there. The chart was right on the day it was drawn.']],
      charts1: ['A chart of Boston Harbor, 1775', ['The harbour in 1775, drawn for the King’s navy. Governor’s Island, Apple Island, Bird Island: they’re all under the airport now.', 'Mr. Des Barres drew that one so that warships could find their way in. It’s very good. They did.']],
      charts2: ['A chart of Cape Ann', ['Soundings off Cape Ann. The numbers are fathoms. The little crosses are wrecks.']],
      barrel: ['A barrel of rolled charts', ['Charts nobody has unrolled since 1880. One of them is warm.']],
      tides: ['Tide tables, framed', ['High water at the wrong times, mostly. They were printed for 1910.']],
      chest: ['A sea chest', ['A sailor’s chest. The sailor is not included. Probably.']],
      ship: ['A ship in a bottle', ['The Nottingham Galley, before the rock. I like her better in the bottle.']],
      telescope: ['A brass telescope on a tripod', ['It points out to sea. On a clear night you can see a light where there oughtn’t to be one.']],
      dividers: ['A pair of dividers', ['One point goes on Boston. The other one wanders.']],
      sky: ['The ceiling: the stars over Boston', ['That’s the sky as it stood over Boston the night I told the first story. I had every star put back where it was.']],
      plaque: ['A brass plaque about the ceiling', ['Midnight, the first of November. The engraver wanted to put the weather on as well. I told him it was a ceiling.', 'So nobody has to ask me which night. They ask me anyway.']],
      compass: ['The compass on the floor', ['That’s true north. The rest of the house has never agreed with it.']],
      lantern: ['A ship’s lantern', lampLine('lamp', 'It came off a wreck. It still burns. The ship doesn’t.', 'Out. It smells of the sea for a minute afterwards.')],
      gasolier: ['The gasolier', lampLine('gas', 'Three globes. The stars show better with them turned low.', 'Out. Look up, once your eyes come round.')],
      sconce: ['The gas brackets', lampLine('sconce', 'Both lit. You can count the wrecks from here.', 'Down, and the whole coast goes with them.')]
    },
    music: {                                                                // word for word from rooms.js, with the same sounds (assets/instruments.js)
      ...hung('sea', 'concert', 'waltz', 'nocturne', 'sil', 'lyre', 'polka', 'dirge', 'clefs', 'feather', 'fern'),
      piano: ['The player piano. Tap to choose a roll', () => { const P = window.PeculiariumMusic; if (!P) { say('The piano’s still finding its place. Give it a moment.'); return; } h.card('The player piano', P.rolls.map(r => [r[0] + ' (' + r[1] + ')', () => { h.theme(false); P.play(r); say('“' + r[0] + '.” The roll turns, and the keys go down on their own.'); }]).concat([['Stop the roll', () => P.stop()]]), { list: 'ul', head: 'Pick a roll, pump the pedals, and the keys go down by themselves. Atticus finds this restful. Nobody else does.' }); }],
      sheet: ['Sheet music on the piano', ['“Rocked in the Cradle of the Deep.” Atticus sings the low part, very low, very badly.']],
      stool: ['The piano stool', ['It winds up and it winds down. Atticus winds it down. He thinks I haven’t noticed.']],
      gramophone: ['A gramophone on the record cabinet. Tap to play the theme.', () => say(h.theme() ? 'The theme. Wind it up, put the needle down, and stand back.' : 'There. Silence. It has its own tune.')],
      records: ['The record cabinet', () => h.frame('The record cabinet', 'music.html?embed=1')],
      harp: ['A pedal harp. Tap to run your hand across the strings', ['Nobody plays it. It plays itself, on wet nights.', 'Forty-seven strings. The red ones are the Cs. The one that’s missing, I needed for something.'], () => { const P = window.PeculiariumMusic, t = P.now(); [48, 52, 55, 60, 64, 67, 72, 76, 79, 84].forEach((m, i) => P.pluck(P.mtof(m), t + i * 0.07, 0.22, 0.997)); }],
      'por-pp': ['A portrait: P.P.', ['Me, in my best hat. The painter asked me to smile. I declined.', 'P.P. The frame cost more than the painter.']],
      'por-an': ['A portrait: A.N.', ['Atticus, tipping his hat to the painter. He was doing it to annoy me.', 'A.N. He sat for it for eleven hours and never once blinked. He doesn’t need to.']],
      'por-cp': ['A portrait: C.P.', ['Great-Aunt Celandine. She played the glass harmonica until it drove her out of her mind, or she said it did.', 'C.P. Asleep, as usual. She taught me my scales, and my poisons.']],
      violin: ['A violin', ['A fiddle. Every family has one. Ours plays at night with no one holding it.', 'Gut strings. Sheep, not people. I checked.'], () => note('sawtooth', 76, 1.2, 0.05, { lp: 3200, vib: 6, depth: 0.01 })],
      flute: ['A wooden flute', ['Boxwood. It plays one tune, and I don’t know where it learned it.'], () => note('sine', 84, 1.3, 0.07, { breath: 1, vib: 5, depth: 0.006 })],
      horn: ['A French horn', ['Atticus played it at a funeral once. Not his own. The guests thought he was the ghost of someone.'], () => note('sawtooth', 53, 1.6, 0.07, { lp: 900, att: 0.2, vib: 4 })],
      concertina: ['A concertina', ['A concertina off a whaling ship. It wheezes like the man who sold it to me.'], () => [57, 61, 64].forEach(m => note('square', m, 1.1, 0.025, { lp: 1600 }))],
      banjo: ['A banjo', ['The banjo was a lodger’s. He left in a hurry. He left the banjo.'], () => { const P = window.PeculiariumMusic, t = P.now(); [62, 67, 71, 74, 79].forEach((m, i) => P.pluck(P.mtof(m), t + i * 0.11, 0.2, 0.99)); }],
      tambourine: ['A tambourine', ['For séances. The spirits like a bit of rhythm.'], () => { for (let k = 0; k < 6; k++) setTimeout(() => window.PeculiariumMusic.noise(0.12, 6500, 0.08), k * 90); }],
      saw: ['A musical saw', ['A carpenter’s saw, played with a bow. It sounds exactly like the house at three in the morning.'], () => note('sine', 72, 2.4, 0.08, { glide: 783.99, vib: 6.5, depth: 0.02, att: 0.3 })],
      ocarina: ['An ocarina', ['A clay ocarina. Little sweet potato, the Italians call it. Hollow, like me.'], () => window.PeculiariumMusic.phrase([79, 76, 72], 280, f => window.PeculiariumMusic.voice('sine', f, 0.4, 0.07, { vib: 4 }))],
      cello: ['A cello, leaning on the wall', ['The cello. Atticus’s, though he says he only holds it for a friend.', 'Low enough to rattle the jars in the cellar.'], () => note('sawtooth', 43, 2.2, 0.07, { lp: 700, vib: 4.5, depth: 0.006, att: 0.3 })],
      stand: ['A music stand', ['A song Marie hums. I wrote it down. Don’t tell her.']],
      candle: ['The candles on the piano', lampLine('candle', 'Two candles. The piano sounds older by them.', 'Pinched out. Mind your fingers.')],
      gasolier: ['The gasolier', lampLine('gas', 'Up it goes. Now you can see who’s flat.', 'Out. He plays better in the dark. So he says.')],
      sconce: ['The gas brackets', lampLine('sconce', 'Both lit. The gramophone likes an audience.', 'Down, for the slow movement.')]
    },
    land: {                                                                 // rooms.js first, drafts for the new things
      ...hung('petunia', 'sea', 'sil', 'poppy', 'fern', 'feather', 'heavens'),
      penny: ['A red door marked PENELOPE, with a press card tucked in the frame', () => { if (h.may('penelope')) { h.step('penny'); return; } say(pick('penny', ['Penelope’s. Locked: she’s out on a story. Her press card stays in the frame so you know whose door it is.', 'She lets people in when she has something to show them. Not yet.'])); }],
      linen: ['The linen cupboard. Tap to open it.', () => linen()],
      seat: ['A window seat with cushions, and books in the base', ['A good place to sit and watch the street. Vesalius thinks so too.', 'The cushion’s warm. Something was just sitting here.', 'The books under the seat are the ones I read twice. The ones I read three times are upstairs.']],
      window: ['The tall window, drapes tied back', ['Beacon Hill under the gas lamps. On a clear night you can see the State House dome.', 'Someone across the street is always at their window when I’m at mine.']],
      portrait: ['An oval portrait', ['Great-Grandmother Pickman, on her wedding day. She looks happier than she was. That was the photographer’s skill.']],
      lamptable: ['A little side table with a lamp', lampLine('lamp', 'A lamp for reading in the window. Turn it up; the landing is darker than it ought to be.', 'Out. You’ll have to read by whatever the street has to spare.')],
      sconce: ['The gas lamps', lampLine('gas', 'Turned low. The landing doesn’t need to be bright. It needs to be a landing.', 'Out. Mind the top step.')],
      gasolier: ['The gasolier', lampLine('gas', 'Lit. Three globes, so I can see who’s coming up.', 'Out. I can still hear who’s coming up.')],
      seatbook: ['A book left open on the window seat', ['Face up, so I don’t lose my place. Face down breaks its back.']],
      curtain: ['The drapes', ['They came with the house. I’ve had them cleaned twice, and they still smell of somebody’s cigars.']]
    },
    stairs: {                                                              // all drafts for Marie (2 Jan)
      window: ['The stair window, in coloured glass', ['Ruby glass has gold in it. A few grains, dissolved. Nobody believes me until they’ve tried to buy some.', 'The glazier set one pane in the wrong place. It took me eleven years to find it, and I’m not telling you which.']],
      cap: ['A sunburst in stained glass, over the window', ['That’s the only sun I keep up late for. It has never once asked me to go to bed.']],
      sconce: ['The gas brackets on the stairs', lampLine('gas', 'All three, top to bottom. You can see where you’re putting your feet, and what you’re putting them on.', 'Out. Keep a hand on the rail. If the rail is warm, somebody’s ahead of you.')]
    },
    bath: {
      geyser: ['A copper gas geyser: light with caution', () => act('geyser', 'Turn the gas, count to three, strike the match. Never count to four.')],
      tub: ['A claw-foot tub. Tap to run a bath, or to pull the plug', () => act('tub', 'Run it deep. The lion’s feet like it deep.')],
      washstand: ['A washstand, basin and jug. Tap to pour, or to empty the basin', () => act('washstand', 'Wash your hands. You’ve been touching things in this house.')],
      jug: ['The water jug', () => act('washstand', 'Cold water in the jug. Hot water from the geyser, if you’re brave.')],
      mirror: ['The mirror over the washstand. Tap to write in the steam.', () => act('mirror', 'There’s no one in the mirror. It’s condensation. I’m a woman of science.')],
      wc: ['The water closet. Tap to pull the chain', () => act('wc', 'Pull the chain firmly. Then step back. It has opinions.')],
      candles: ['Candles over the bath', lampLine('candle', 'Lit for you. A bath by candlelight, a glass of something green, and a good book.', 'Out. That smell is beeswax. Mostly.')],
      consolecandle: ['A candle on the console table', lampLine('candle', 'Lit, with the others. They like company.', 'Out, with the others.')],
      light: ['The light overhead', lampLine('gas', 'On. It’s not a kind light. It’s for finding splinters.', 'Off. Everybody looks better.')],
      plate1: ['Botanical plates: foxglove and belladonna', ['Digitalis. One leaf steadies the heart and two stop it. I hang it where I can see it from the bath.']],
      plate2: ['A botanical plate: deadly nightshade', ['Belladonna. Ladies dropped it in their eyes to make their pupils large and lovely. Some of them went blind. They were very lovely.']],
      oils: ['A shelf of bath oils in coloured glass, and a fern', () => { if (window.PeculiariumPotion) window.PeculiariumPotion('bathoil', 'Rose oil, lavender oil, bergamot, and one small brown bottle at the end that Petunia keeps an eye on.'); else say('Rose oil, lavender oil, bergamot, and one small brown bottle at the end that I keep an eye on.'); }],
      console: ['A console table: flowers, bath oils, a powder box, a candle, and towels', ['Fresh towels on the shelf. Warm ones, if the geyser’s been on.', 'Lavender, rose and bergamot. The flowers are from the glasshouse; they’re only slightly poisonous.', 'Help yourself to the powder. It’s rice powder. The other box is arsenic. The other box is not here.']],
      vase: ['Poppies in a vase', ['Lavender, rose and bergamot. The flowers are from the glasshouse; they’re only slightly poisonous.']],
      powder: ['A powder box', ['Help yourself to the powder. It’s rice powder. The other box is arsenic. The other box is not here.']],
      painting: ['A little painting of the sea at dusk, signed P.P.', ['Mine. I painted it from the window at Nahant. The ship on the horizon wasn’t there. I painted it anyway.']],
      towels: ['Towels on a brass rail', ['The red one’s Atticus’s. He doesn’t use it. He doesn’t need to dry off. Don’t ask.']],
      shelf: ['A shelf: soap, a razor, a little brown bottle', ['Carbolic soap, a cutthroat razor, and laudanum. A Victorian bathroom in three objects.']],
      window: ['A small window, frosted', ['Frosted, so the neighbours can’t see in. They try anyway.']],
      gown: ['A dressing gown on a hook', ['Mine. Silk, from a widow who no longer needed it. She insisted.']],
      basket: ['The linen basket', ['Sheets. Clean ones. The clean ones go on the bottom.']],
      shower: ['The shower', ['It rains, or it doesn’t. There’s no arguing with it.']],
      curtain: ['The shower curtain', ['Cotton duck. I keep it drawn back so I can see what’s in the tub before I get in.']],
      soapdish: ['The soap', ['Rose soap. I didn’t make it, so you may use it.']],
      stool: ['A white stool by the tub', ['That’s for whoever comes in to talk while I’m in the bath. Nobody has stayed long.']],
      green: ['A glass of something green', ['Something green. I pour it for the bath and drink about half.']],
      book: ['A book by the tub', ['Poe. “The Premature Burial,” in a hot bath. I sleep like the dead.']]
    },
    wing: {
      ...hung('moths', 'fern', 'sea', 'poppy', 'sil', 'feather', 'gray'),
      corridor: ['The corridor, running on', ['It goes on further than the house is wide. There was a door at the end, for a while. I’ve moved it to the front hall, where a parlor belongs.', 'More rooms down there, for the lodgers to come.']],
      ...Object.fromEntries(Object.entries(FAMILY).map(([k, f]) => ['sil-' + k, ['A silhouette: ' + f[0], [f[1]]]])),
      gasolier: ['The gasolier', lampLine('gas', 'Lit. Lodgers like to see their own keyholes.', 'Out. They’ll find their doors by counting.')],
      sconce: ['The gas brackets', lampLine('sconce', 'Both lit, and the one in the passage.', 'Down. The family can’t see you now. They’ll still know.')],
      console: ['A console table', ['For letters. If one comes for you, it’ll be here. If one comes for somebody who isn’t here yet, it’ll be here too.']],
      flowers: ['Dried hydrangeas in a china jar', ['Hydrangeas. I dried them the summer I took the house, and they’ve gone on changing colour ever since.']],
    },
    // the Society room (tools/society_bake.py): word for word from rooms.js, but for the wall lamps, the candles when they are out and the gasolier when it is (drafts for Marie)
    society: {
      ...hung('instruments', 'gray', 'diploma', 'crest', 'poppy', 'moths', 'sil', 'heavens'),
      crest: ['The crest of the Lantern & Lancet', ['A lantern to see by and a lancet to find out. That’s the whole of it. The motto is in Latin and means roughly “we looked.”']],
      table: ['The long table, set for a meeting', ['Places laid for everyone. Nobody sits at the head. That chair is for whoever finds the next story.', 'The candles are always lit before anyone arrives. Nobody admits to lighting them.', 'Mahogany. You can see your face in it, and on meeting nights, other faces.']],
      headchair: ['The chair at the head of the table', ['Empty. It belongs to whoever brings the next story. Sit in it and you’d better have one.']],
      reviver: ['A decanter, on the table: Corpse Reviver', () => { h.clink(); const t = 'Corpse Reviver, for after meetings. Brandy, vermouth, and something Petunia adds from a dropper.'; if (window.PeculiariumPotion) window.PeculiariumPotion('reviver', t); else say(t); }],
      'portrait-warren': ['A portrait: Dr. John Collins Warren', ['Warren. He held the knife at the first operation under ether, across the river in 1846, and said “Gentlemen, this is no humbug.” We drink to him.']],
      'portrait-morton': ['A portrait: William Morton', ['Morton, the dentist who held the ether. He spent the rest of his life trying to get paid for it. We drink to him too, a little less.']],
      'ether-painting': ['A painting: the first operation under ether', ['The Ether Dome, October 1846. Episode three, if you were listening. The man on the table felt nothing, and said so afterwards.']],
      robes: ['The members’ robes, hooded, on their pegs', ['One for each member. The hoods are for dramatic effect. The Society is very keen on dramatic effect.', 'Crimson for officers, black for the rest. Nobody remembers voting on that.', 'Put one on. Not that one. That one’s mine.']],
      instruments: ['A glass case of surgical instruments', ['The amputation saw, the trephine for the skull, bone forceps, the long catlin knife, the mallet, a tourniquet. All clean. Mostly.', 'Before ether, a surgeon was judged by his speed. Robert Liston took a leg off in under three minutes.', 'Don’t tap the glass. They wake up.']],
      slab: ['The dissection table: zinc, with a drain', ['For demonstrations. The Society believes in learning by looking.', 'Zinc. It cleans up beautifully. The drain runs into the bucket, and the bucket runs into the garden.', 'The sheet is folded. That means it’s free tonight.'], () => h.tone(320, 0.6, 'sine', 0.02, 300)],
      ring: ['An iron ring let into the floor, with a chain and an open shackle', ['For demonstrations. The Society believes in hands-on learning.', 'Some members volunteer for the demonstrations. They come back, too. Some of them more than once.', 'Resurrection men delivered, and sometimes the delivery wasn’t quite finished being alive. Hence the rings.', 'They’re open. That’s the polite way to leave them.'], () => { h.noise(0.35, 900, 0.06); h.tone(180, 0.3, 'triangle', 0.03, 150); }],
      roll: ['The roll of members', () => h.members().then(c => { const n = c.length; say(n ? 'The roll. ' + n + (n === 1 ? ' name' : ' names') + ' signed in ink, and a few in something darker.' : 'The roll. Your name will go on it, near the top. The ink’s still wet.'); })],
      ballot: ['A ballot box, a black ball and a white', ['Black ball, white ball. We vote on what to look into next. The black balls always win.'], () => h.tone(200, 0.3, 'square', 0.03)],
      ppdoor: ['A door marked P. P., private', () => { if (curator) { h.step('ppdoor'); return; } h.tone(140, 0.12, 'square', 0.04); setTimeout(() => h.tone(140, 0.12, 'square', 0.04), 160); say('Only Petunia goes in there. Stay out.'); }],
      minutes: ['The minute book, on its lectern', ['The minutes of every meeting. Item one, every time: “Atticus moved that the meeting be held at midnight. Carried.”']],
      radiator: ['A radiator, ticking', ['The furnace is in the cellar, and Atticus is in charge of it. The radiators knock when he’s pleased.'], () => h.tone(400, 0.1, 'square', 0.02)],
      gasolier: ['The gasolier, wired for electric bulbs', lampLine('gas', 'It was gas until 1911. Atticus wired it himself. It only shocks people he doesn’t like.', 'Off. Now it looks the way it does at meetings.')],
      sconce: ['The wall lamps', lampLine('sconce', 'Still gas. Atticus offered to wire these too. We voted.', 'Down. Black ball, white ball, who can tell.')],
      candelabrum1: ['A candelabrum', lampLine('candle', 'Beeswax. Tallow smells of the butcher’s, and we have enough of that downstairs.', 'Out. They’ll be lit again before anyone arrives. They always are.')],
      candelabrum2: ['A candelabrum', lampLine('candle', 'Three candles each end. Six for a meeting, one for a vigil.', 'Out. That makes it a vigil for nobody.')]
    },
    // the attic (tools/attic_bake.py): rooms.js's words; new, drafts for Marie: the bulb when it is off, the lantern, the hatch's lid
    // the séance parlor (tools/seance_bake.py): rooms.js's words; new, drafts for Marie: the gasolier
    seance: {
      table: ['The spirit board on the table. Tap to sit down.', () => frame('The séance table', 'seance.html?embed=1')],
      chair1: ['A chair, pulled up to the table', ['Atticus’s chair. He sits on the edge of it.']],
      chair2: ['A chair, pulled up to the table', ['Mine. The cushion’s flat on one side; I lean toward the board.']],
      veil: ['A portrait under a black veil', ['Leave the veil where it is.', 'Family. We don’t talk about her in the parlor. She can hear the parlor.', 'Not yet.']],
      necro: ['The necrophone: a cabinet with a brass horn. Tap to listen.', () => frame('The séance table', 'seance.html?embed=1#messages')],
      astro: ['A door marked ASTROLOGY', () => { if (h.may('astro')) { h.step('astro'); return; } h.tone(90, 0.3, 'sawtooth', 0.02, 70); say(pick('astro', ['Locked. The astrology room isn’t ready. The way back to the library is the bookcase: it swings.', 'The astrology room. Great-Aunt Celandine’s charts, and her telescope. It opens when the planets say so, and they haven’t.', 'Locked. The key is on a chain round Celandine’s neck, and Celandine has been dead since 1871. She still won’t give it up.'])); }],
      sp1: ['A spirit photograph: a woman, and someone behind her', ['William Mumler, Boston, 1862. He photographed Mary Todd Lincoln with Abraham’s hands on her shoulders. He was tried for fraud and acquitted.', 'Double exposure, the sceptics said. She paid five dollars for it, and she looked at it every day.']],
      sp2: ['Another spirit photograph', ['The extra is always a little blurred. The dead don’t sit still for the exposure.', 'I know who that is behind her. So does she. Neither of us will say.']],
      whatnot: ['A whatnot of séance things: a trumpet, a slate, a planchette, a bell jar of wax flowers, a skull', ['The trumpet floats round the table in the dark, and the voices come out of it. Luminous paint on the rim, so you can see it fly.', 'Slate writing: you hold the slate under the table and a message appears. The chalk is in a fingernail. Usually.', 'Wax flowers under glass, from a funeral in 1858. They’ve outlasted everyone at it.']],
      wreath: ['A hair wreath in a shadow box: In Memory', ['A wreath made from the hair of everyone in the family who died that decade. You can see the different colours. The grey loops are Grandmother. The red ones I won’t talk about.']],
      cab1: ['Cabinet photographs of the departed', ['Post-mortem portraits. You sat for one photograph in your life, and sometimes it was after it.', 'The one on the chaise is a girl of ten, with violets. They propped her eyes open with a little paint. I won’t.']],
      shelves: ['Shelves: books, black-ribboned candles, witch balls', ['Witch balls: hang one in the window and anything coming in gets caught in the glass. Mine are full.', 'Candles with black ribbon, for the anniversaries. I go through a lot of candles.']],
      owl: ['A stuffed owl and a jet casket', ['The owl came from a medium in Lynn. She said it carried the messages. It does look like it knows something.', 'Jet beads on the casket. Inside: one glove, one tooth, one letter. All different people.']],
      cab2: ['More cabinet photographs', ['Cartes de visite of the family. Never put the dead ones and the living ones on the same shelf. They argue.']],
      clock: ['A clock on the mantel, stopped', ['Stopped at three. We stop the clocks when someone dies. Nobody remembers who.']],
      pmirror: ['A dark mirror over the mantel', ['Don’t look too long. It’s an old mirror; it’s seen a lot of séances.', 'You, and the room behind you. Count the chairs.']],
      fire: ['A black marble fireplace, nearly out', ['Embers. Atticus prefers it dim. He says the dead are shy.']],
      ball: ['A crystal ball on a small table', () => { const q = pick('ball', ['The spirits say yes.', 'The spirits say no, and they’re laughing.', 'Ask again after midnight.', 'It is certain. Unfortunately.', 'Fog. Only fog.', 'Not while Atticus is listening.', 'Yes, but you won’t like it.', 'The cards say no. The ball says maybe. The cat says feed him.', 'Signs point to the cellar.', 'Better not tell you now. Better not tell you ever.', 'Without a doubt. Bring a lantern.', 'My sources say no. My sources are dead.', 'Outlook grim. Outlook fascinating.', 'Concentrate, and ask again. Louder. The dead are a little deaf.', 'Yes. Mind the stairs.', 'Very doubtful. Very, very doubtful.', 'It will happen on a Tuesday.', 'Ask Penelope. She’ll find out by morning.', 'Most likely, if the planets behave.', 'I see a ship, again. I don’t know what it wants.']); h.tone(880, 1.4, 'sine', 0.02, 660); if (h.works) h.works('ball'); say('Hold a question in your head, and look into the glass… “' + q + '”'); }],
      gasolier: ['A three-armed gasolier', lampLine('gas', 'Up. Atticus will complain. He says you can’t hear the dead with the gas hissing.', 'Down. The candles are enough. They always were.')]
    },
    // Celandine's astrology room (tools/astro_bake.py): rooms.js's words; new, drafts for Marie: the globe, the gas brackets, the ceiling, the sun in the floor, the curtains
    astro: {
      telescope: ['Celandine’s brass telescope, aimed out of the window', () => say(pick('atel', ['Her telescope. Tonight it shows ' + (window.PecSky && PecSky.moonPhaseName ? PecSky.moonPhaseName() : 'the moon') + ', and whatever else is up over Boston. She logged every clear night for forty years.', 'Look through it and the planets are where the sky says, not where the family wants them. That’s the whole quarrel, in one brass tube.', 'Aimed at the gap between the Old North steeple and the chimney pots. She said it was the only honest bit of sky in the North End.']))],
      window: ['The window, onto tonight’s sky', ['The real sky over Boston, tonight. Celandine sat up for it every clear night of her life, and a few since.']],
      window_e: ['The east window, where things rise', ['The east window. Everything that rises, rises there: the sun, the moon, and whatever sign is coming up over the harbour at the hour you were born.']],
      desk: ['Celandine’s desk: the ephemeris open, a date circled in red', ['Her ephemeris: where every planet will be, night by night, for fifty years. One date is circled in red. Count the days. — C.', 'An astrolabe, a quill, a candle she lights herself. Petunia says it’s a draught. It is not a draught.', 'The circled date. When the planets stand in a row, the back of the linen cupboard stops being the back of the linen cupboard.']],
      chart0: ['A star chart, pinned', ['Her own chart of the winter sky, every star pricked through with a pin so she could hold it up to a candle.']],
      chart1: ['A star chart, pinned', ['The summer sky, with the planets drawn in where they stood on the day she was born. And on the day she died. She drew that one first.']],
      chart2: ['A star chart, pinned', ['A chart of a sky that isn’t ours. The constellations have no names, only initials. Some of them are family.']],
      chair: ['Her chair, a lavender shawl over the back', ['Her shawl. It is always a little warm. Nobody sits in that chair, and nobody needs to be told.']],
      armillary: ['An armillary sphere', ['The heavens in brass rings, the earth in the middle where the Church wanted it. Celandine kept it for the look of the thing; her sums went round the sun.'], () => h.tone(880, 0.4, 'sine', 0.02, 660)],
      chest: ['A plan chest of star charts', ['Five drawers of charts: one for every member of the family, cast at birth. Mine is in the bottom drawer. I have read it. I disagree with it.', 'Atticus’s chart is in here twice. The second one has a later date. Nobody will explain that.']],
      wheel: ['A horoscope wheel, framed', ['The twelve houses. Celandine set the house’s own chart the night it was built. It says “a house of many returns”. Atticus laughed for a week.']],
      meteorites: ['A shelf of meteorites', ['Stones that fell out of the sky. She bought them from sailors and believed every story they told. Hold one: they’re heavier than they should be.', 'Iron from somewhere that isn’t here. Petunia uses the small one as a paperweight, and is sorry she told you.']],
      globe: ['A round gas globe in a slanting brass ring', lampLine('gas', 'Saturn. She had it made. The gasman asked her what the ring was for, and she told him, for two hours.', 'Out. Saturn keeps his ring in the dark; he doesn’t need us to look.')],
      sconce: ['A gas bracket by the door', lampLine('sconce', 'Lit. She only used these for finding her shoes.', 'Out. You can’t see stars with the lamps on. She said it to everyone who came up here.')],
      ceiling: ['The ceiling: the twelve signs, in gold, star for star', ['She laid the gold leaf herself, on her back, on a plank. Every star is where the sky has it. She checked them with a pin and a plumb line.', 'Find your own up there, then look down: its mark is in the floor, in brass, under it.']],
      zodfloor: ['A brass sun let into the floorboards', ['Stand on it and turn round once, slowly. She used to say you’d feel which house you were in. I felt a draught.']],
      curtain: ['Her curtains', ['Wine-coloured velvet, and a hundred candle burns. She never closed them on a clear night.']]
    },
    // Petunia's office under Archway Street, the winter of 1871 (tools/refuge1871_bake.py): rooms.js's words; new, a draft for Marie: the lamp when it's out
    refuge1871: {
      vaultlights: ['Glass set in the pavement overhead', ['Glass in the pavement, to light a coal vault. Feet go over it all day. Nobody looks down.', 'Every shadow that crosses those is somebody who doesn’t know I’m here. I find that restful.']],
      arch: ['A bricked-up arch in the back wall, one brick loose', ['One brick is loose. Behind it, cold air that smells of the harbour. The coal men bricked this up. I have unbricked one brick. So far.', 'Older than the vault. Older than the street, I think. I’ve put my ear to it at night. Something down there breathes in, and doesn’t breathe out for a very long time.'], () => h.scrape()],
      crates: ['Crates of salvaged work', ['Everything I could carry out of my labs before they found the body. Notes, jars, my good knives. Not my books. They kept my books.', 'Four crates. Seventeen years of work. I counted twice.']],
      table: ['Her work table', ['A kitchen table from a sale in Fleet Street. It doesn’t wobble. I made sure of that with a folded page of my father’s will.']],
      instruments: ['Bottles, a microscope, papers', ['My bloodline formula, attempt thirty-one. Don’t sniff it.', 'The microscope is Zeiss. I sold my mother’s pearls for it, which she would have hated, which helped.']],
      lamp: ['An oil lamp', lampLine('lamp', 'One lamp, turned low. Light carries up through the glass at night.', 'Out. I can find everything in here by touch. I’ve had to.')],
      stove: ['A small iron stove, cold', ['Cold. Smoke from a coal hole makes people curious. I keep my gloves on and my temper warm.']],
      lease: ['The lease, pinned to the wall', LEASE],
      coal: ['A bin of coal', ['Coal. The merchant still delivers, every second Tuesday, to a cellar he thinks is empty.', 'The shovel came with the vault. The coal came with the merchant. I came with the lease.']],
      cot: ['A cot in the corner, her black dress folded at the foot', ['I don’t sleep much. When I do, I sleep here, with the knife under the pillow and the lamp lit.']]
    },
    // the same office today (tools/refuge_bake.py): rooms.js's words; new, drafts for Marie: the bulb, the bricks, the desk lamp and the stove when they're out
    refuge: {
      vaultlights: ['Glass set in the pavement overhead', ['Vault lights. Thirty-five lenses, eleven cracked, one replaced in 1937 by a man who never asked what was down here.', 'At night my lamp lights them from below. People step round the glow. Nobody ever looks down twice.']],
      arch: ['The arch in the back wall, open, a lamp far off down the tunnel', ['The old tunnel. It goes under the street toward the wharves, and from there to places I won’t list. Not open yet; Atticus is still clearing his end.']],
      bricks: ['A few bricks, stacked', ['Those came out of the arch. I kept eight, in case I’m ever asked to put them back.']],
      crates: ['Crates of salvaged work', ['The crates I carried down in 1871. I never unpacked them. I know what’s in every one.']],
      table: ['Two work tables, a newer top laid over the old', ['I put the new top on in 1922 and kept the old one underneath. It has my uncle’s blood in the grain. It seemed wasteful to throw it out.']],
      instruments: ['Bottles, a microscope, papers', ['My bloodline formula, attempt thirty-one. Don’t sniff it.', 'The microscope is Zeiss. I sold my mother’s pearls for it, which she would have hated, which helped.']],
      lamp: ['A green-shaded electric lamp', lampLine('lamp', 'Wired in 1911. The wiring is original. I would ask you not to touch the wall.', 'Out. Give it a minute before you touch the shade.')],
      bulb: ['A bare bulb, hanging from the crown of the vault', lampLine('wall', 'On. It’s good for finding dropped needles, and unkind to everything else.', 'Off. It only ever shows the dust.')],
      stove: ['A small iron stove, lit', lampLine('stove', 'Lit. I can afford to be noticed now.', 'Damped down. It holds its heat till morning.')],
      lease: ['The lease, pinned to the wall', LEASE],
      coal: ['A bin of coal', ['Coal. What’s left of it. I keep a little for the look of the thing.', 'House coal, 1871 vintage. It still burns. So do I, on the right evening.']],
      cot: ['The old cot, folded against the wall', ['I slept on that for two winters. I kept it, the way you keep a scar.']],
      chaise: ['A velvet chaise where the cot was', ['Upholstered in 1889 and again in 1952. The velvet is the same colour both times. I am consistent.']],
      cabinets: ['Tall filing cabinets', ['A hundred and fifty years of notes, filed by organ.', 'The bottom drawer is labelled MISCELLANEOUS. Atticus is in it.']],
      steps: ['Steps up to Archway Street', ['Archway Street. Not today; it’s full of people taking pictures of the glass.']]
    },
    // Celandine's kitchen, 1871 (tools/celkitchen_bake.py): rooms.js's words; new, drafts for Marie: the fire when it's banked, the lamp when it's out, the candles, the window's own line, the muslin, what
    // hangs from the beams, the bread, the stool, the pantry, and the bell over the door
    celkitchen: {
      hearth: ['The great brick hearth', ['She kept the open hearth when every house on the street put in a range. Ranges don’t talk back, she said. This one does.', 'The bake oven’s still warm. Bread on Thursdays, and something on Fridays that isn’t bread.']],
      fire: ['The fire', () => { const r = R(); if (woke()) { say('It only wanted company.'); return; } set('fire', r.on.fire > 0 ? 0 : 1); h.tone(70, 1.4, 'sine', 0.03, 50);
        say(r.on.fire > 0 ? 'Apple wood. She burns apple wood and nothing else, and the whole street knows when Miss Celandine has her fire in.' : 'Banked. She rakes the ash over it at night, and in the morning there’s always one coal awake.'); }],
      pot: ['The stew pot on the crane', ['Barley, mutton, leeks, and a bundle of something tied in muslin that she fishes out before anyone eats. Don’t ask. It’s good for you.', 'Swing the crane out to stir it, never lean over the fire. She’ll say it three times and then let you learn.']],
      kettle: ['A copper kettle on the hob', ['Always just short of the boil. Tea’s the first thing she offers, and the last thing she’d let you leave without.']],
      mantel: ['The mantel shelf, bunches drying under it', ['Yarrow, tansy, feverfew, rue. And the one at the end, which isn’t for tea, and which she’d rather you didn’t touch.']],
      settle: ['A high-backed settle by the fire, a shawl, a basket of herbs', ['Her seat. The shawl is still warm. The basket’s from the morning: she walks to the Common before light, while the dew’s on.', 'Sit. The settle keeps the draught off your back. Petunia used to fall asleep here as a child, when she was allowed to visit. She was not often allowed.']],
      icebox: ['An upright ice cupboard, with tongs and a flannel on its lid. Tap to open it', () => act('icecup', 'The ice goes in at the top, and the butter and the milk go in below. The pan catches what melts. Forget the pan and the floor will remind you.')],      // it opens (Marie, 2 Jan)
      stool: ['A three-legged stool', ['Three legs, so it never rocks. Sit on it and she’ll hand you something to stir.']],
      dresser: ['The dresser: crocks, stoneware and pewter', ['Lard, honey, salt, goose grease, and a crock marked DON’T in her hand. Every jar on this dresser is food. Every jar on the other wall is not.']],
      jars: ['The jar wall: tinctures in brown and green glass, labelled by hand', ['Tinctures, steeped in brandy. Valerian, motherwort, skullcap, black cohosh, and a dozen with labels in a script that isn’t English.', 'Her labels say what it is, what it’s for, and who it’s for. Some just have a name. Some of the names are family.', 'Petunia keeps bottles. Her aunt keeps jars. Same shelves, a hundred years apart; one of them will tell you she learned nothing here.']],
      candle: ['Tallow candles', lampLine('candle', 'Tallow. It smells of Sunday’s mutton, and she won’t hear a word against it.', 'Out. She wets two fingers and pinches. Don’t copy her.')],
      table: ['The long scrubbed table', ['Scrubbed white with sand every morning. Herbs at this end, bread at that end, and never the two shall meet.']],
      bread: ['A round loaf, cut', ['The heel goes to whoever knocks. She cuts it before they’ve knocked.']],
      mortar: ['A marble mortar and pestle', ['She grinds with the left hand and stirs with the right, and she won’t say why. Petunia does the same. She doesn’t know she does.'], () => h.tone(420, 0.2, 'triangle', 0.02)],
      roots: ['Roots on the board, earth still on them, a knife', ['Burdock, angelica, a twist of mandrake that came off a ship from Lisbon. The knife is for the burdock.', 'Dug this morning, out past the Neck. Roots tell you more than leaves do, she says. They’ve been underground.']],
      rosehips: ['A bowl of rosehips', ['For the winter. A spoonful of the syrup and you won’t catch what’s going round. She makes enough for half the North End and charges none of them.']],
      receipts: ['Her receipt book, open', ['Receipts, in her hand: for soup, for a cough, for a fever, for a broken heart. The pages near the back are in a cipher. Petunia cracked it at fourteen and pretends she didn’t.', 'Today’s page: “For one who will not sleep. Lavender, hops, and a door left open.”']],
      lamp: ['A whale-oil lamp on the table', lampLine('lamp', 'Whale oil. The gas is in, all down the street. She won’t have it in the house. “It burns blue and it lies.”', 'Out. The fire’s light enough for soup, she says, and for most of what gets told in here.')],
      pots: ['Herbs on the sill', ['Rosemary, thyme, and a pot of something with a black leaf she only waters at night.']],
      window: ['The window', ['It looks east. The sun’s on her copper by breakfast in winter, and on the floor by the dresser in June. She’s been up for hours by then.']],
      curtain: ['Muslin curtains', ['Muslin. She strains the cheese through the old ones.']],
      bench: ['A bench along the table', ['Sit. Nobody leaves this kitchen without eating something. Nobody.']],
      herbs: ['Herbs hung from the beams to dry', ['Heads down, out of the sun, until they rattle. Walk under them and you’ll smell of lavender till Thursday.']],
      onions: ['Onions, garlic, and rings of apple on a string', ['Onions for soup, apples for pie. The garlic’s for soup too, whatever the neighbours say.']],
      sink: ['The soapstone sink and the pump', ['The pump comes up from a well under the house. The water tastes of iron and of something else. She says the something else is good for you.'], () => h.water(0.9, 900, 0.05)],
      lodger: ['By the drain under the sink: a dish of scraps, and a tag in her hand', ['A dish of scraps by the drain, and a tag: For Him Below. Mind your manners. — C.', 'The dish is licked clean every morning. She puts it down at night, says good night to the drain, and means it.', 'Something under the house has been fed here every night for forty years. It has never once taken the cat. It has, once, brought her back a ring she lost.', 'The bell over the door rings once, from below. She picks up the dish and says, “Coming, my dear.” Nobody has painted over her name on the plaque yet.'], () => h.noise(0.3, 600, 0.02)],
      bell: ['A bell on a spring over the door, CELANDINE on the plaque', ['Nobody in the house rings that one. The wire goes down.'], () => h.tone(1480, 1.1, 'sine', 0.02)],
      pans: ['Copper pans on the rail', ['Polished every Saturday. You can see the fire in them from across the room. That’s the point.'], () => h.tone(1240, 0.6, 'sine', 0.015)],
      pantry: ['The pantry door, with holes bored in the top', ['Flour, two hams, forty jars of plums. She keeps it locked, and says that’s on account of the cat.', 'The holes are to let the air in. She was quick to say so.'], () => h.tone(90, 0.3, 'sawtooth', 0.02, 70)],
      cupboard: ['A corner cupboard', ['Linen, candles, a mourning brooch, and a child’s drawing of a woman with a red hat. It is signed P.']],
      besom: ['A besom by the door', ['For the floor. Only for the floor. Whatever you’ve heard.']],
      rug: ['A rag rug before the hearth', ['Braided from old dresses. There’s a stripe of Delphine’s wedding silk in it, down near the edge, where you step.']]
    },
    // Petunia's kitchen (tools/kitchen_bake.py): rooms.js's words, where the thing is still the same; new, drafts for Marie (31 Dec 2026): the gas side, the Hoosier, the icebox's electricity, the milk door, the lights, and the
    // smaller things. What moves or changes is kitchen() above, with its words in KITCHEN
    kitchen: {
      range: ['The kitchen range. Tap to stoke it up or bank it down', () => act('range', pick('w-range', ['Coal on, damper open. Hear it roar? It eats more than the lodgers.', 'Banked down for the night. It keeps a little red heart in there, always.']))],
      gasside: ['The gas side of the range: three burners', ['This end’s gas, and I cook on it. That end’s coal, and it’s for the kettle, the cat and my opinions.', 'Three burners. One for supper, one for tea, and one nobody should ask about while it’s simmering.'], () => h.tone(1300, 0.08, 'square', 0.012)],
      kettle: ['The kettle on the range. Tap to put it on to boil', () => act('kettle', pick('w-kettle', ['There she blows. Tea’s in the pantry cabinet in your room.', 'Boiled. This kettle is for emergencies, and for the cat.']))],
      pot: ['A lidded pot on the range', ['Stock. It’s been going since October. I add to it. I don’t look.']],
      pans: ['Copper pans', ['Copper. You can see your face in them. Don’t look too long; sometimes it isn’t your face.'], () => h.tone(880, 0.8, 'triangle', 0.03)],
      mantel: ['The shelf over the range', ['Salt, molasses, and a jar I can’t get the lid off. I’ve stopped trying. It hasn’t.']],
      lamp: ['A kerosene lamp on the shelf over the range', lampLine('lamp', 'Kerosene. The electric goes out in a storm. This never has.', 'Out. It smells of 1890 for a minute. I rather like it.')],
      sampler: ['A cross-stitch sampler: Home is where the heart is, with a note pinned underneath. Tap to look closer', () => h.card('The sampler', [['✣ HOME IS WHERE THE HEART IS ✣'], ['Pinned underneath, in Petunia’s small hand: the icebox, second shelf.']], { list: 'ul', head: 'Red and black cross-stitch on linen, the hearts anatomically correct.', foot: pick('smp', ['I stitched it the winter I took the house. The note is not a joke.', 'Every stitch by hand. Go and look in the icebox. Second shelf.']) })],
      clock: ['The kitchen clock', ['Kitchen time runs five minutes fast, so supper is never late. It has never once been on time.']],
      scuttle: ['The coal scuttle', ['Coal. It goes down on its own a little faster than I burn it. Something in the cellar likes the crunch.']],
      logs: ['A basket of logs', ['Apple and oak. The apple’s for the smell. My aunt burned nothing else.']],
      catblanket: ['A folded red blanket on the warm end of the range', ['His blanket. It was mine first. We don’t discuss it.']],
      glasspanes: ['The glazed door to the glasshouse', () => h.step('glassdoor')],
      hoosier: ['A Hoosier cabinet: flour bin, sifter, spices and all', ['A Hoosier, 1913. Flour in that bin, sugar in this one, and everything I need without taking a step. It was built for one busy woman. It got me.', 'There’s a sifter under the flour bin. If anything other than flour comes out, stop.']],
      dresser: ['The dresser, with the good china', ['The willow pattern. The two birds on it were lovers once. Everybody in this house was something once.', 'Count the cups. There’s always one more than yesterday.']],
      cookbooks: ['A shelf of cookbooks: Celandine’s, Petunia’s own, and some newer ones. Tap to read them', () => { if (window.PeculiariumShelves && window.PeculiariumGames) window.PeculiariumShelves.open('kitchen'); else say('Cookbooks. My aunt’s on the top shelf, mine underneath. The anatomy book is there on purpose.'); }],
      crock: ['The bread crock', ['Bread from the baker on Charles Street. Day-old, because day-old is cheaper and nobody here is fussy.']],
      icebox: ['The icebox. Tap to open it', () => { if (!(h.works && h.works('icebox'))) h.card('The icebox', KITCHEN.ice[2].map(([k]) => [KITCHEN.things[k][0], () => say(KITCHEN.things[k][1])]), { list: 'ul', head: KITCHEN.icehead }); }],
      herbs: ['Herbs drying from the beams', ['Sage, thyme, rosemary, and some things that are not for cooking. They hang the same way. Ask before you use any.']],
      ham: ['A ham, hanging', ['A ham. It goes up in the dumbwaiter now and then. It always comes back changed.']],
      table: ['The scrubbed table', ['Scrubbed white with sand every morning. You can still see the knife marks. Some of them aren’t from bread.'], () => h.tone(300, 0.06, 'triangle', 0.03)],
      chair: ['A chair at the end of the table', ['That end’s the cat’s. You may borrow it. He’ll want it back the moment you’re comfortable.']],
      window: ['The kitchen window', ['It looks east. The sun comes in at breakfast, about when I go up to bed. We nod.', 'That’s the yard, and next door’s bricks. Next door looks back.']],
      bolt: ['The bolt on the back door', ['It’s bolted on the inside. That’s for show. Whatever comes to the back door knows about bolts.'], () => h.tone(150, 0.12, 'square', 0.04)],
      milkdoor: ['A little door in the wall, for the milk', ['A milk door. He opens his side, leaves the bottles, and never sees my kitchen. That suits us both.', 'Nobody’s delivered since the fifties. There’s still a bottle in there some mornings. I drink it.'], () => h.tone(220, 0.1, 'square', 0.03)],
      switch: ['The light switch, by the baize door', lampLine('electric', 'On. I had it put in the year I got the icebox. It’s a plain sort of light. It has no conversation.', 'Off. The range gives enough to see by, if you know where everything is.')],
      tablelight: ['The electric light over the table, under a green shade', lampLine('electric', 'On. The shade’s for the flies to stand on.', 'Off. Supper tastes the same.')],
      sinklight: ['A bare bulb over the sink', lampLine('electric', 'On. You can see every spot on the plates. I didn’t ask to.', 'Off. The plates look cleaner already.')],
      dumbwaiter: ['The dumbwaiter', () => act('dumbwaiter', pick('w-dumbwaiter', ['A box on ropes that goes up to the rooms. Put something in, give it a tug, and see what comes down.']))],
      geyser: ['A small copper water heater, with a flame behind mica. Tap to light it, or put it out', () => act('heater', pick('w-heater', KITCHEN.heateron.concat(KITCHEN.heateroff)))],
      sink: ['The enamel sink. Tap to fill it, or to pull the plug', () => act('sink', pick('w-sink', ['Plug out. It goes to the drain, then the sewer, then the harbour. Everything in Boston ends up in the harbour.', 'Empty. Rinse the jar before you put it back.']))],
      taphot: ['The hot tap', () => act('taphot', pick('w-taphot', KITCHEN.taphot))],
      tapcold: ['The cold tap', () => act('tapcold', pick('w-tapcold', KITCHEN.tapcold))],
      sinkcurtain: ['A gingham curtain under the sink', ['Gingham. It hides the pipes. It also hides whatever’s behind the pipes.']],
      floordrain: ['A drain in the floor, in front of the sink', () => act('floordrain', pick('w-floordrain', KITCHEN.drain))],
      pantryplate: ['The pantry door', () => h.step('pantry')]
    },
    // the glasshouse (tools/glass_bake.py): rooms.js's words; from `gardendoor` down, and the sowing tray and the wheel, drafts for Marie (1 Jan 2027)
    glass: {
      foxglove: ['Foxglove', ['Foxglove. Digitalis. A little steadies a failing heart; a little more stops it. Doctors learned the dose from a Shropshire herb woman.']],
      belladonna: ['Belladonna, with black berries', ['Belladonna. Ladies put the juice in their eyes to make the pupils big and dark. Very fetching. Rather blinding.']],
      mandrake: ['A mandrake, with a face', () => act('mandrake', MANDRAKE)],
      tentacle: ['Something with tentacles, in a big urn: do not feed', () => act('arm', pick('tent', TENT))],
      poppies: ['Red poppies', ['Papaver somniferum. Laudanum, morphine, sweet dreams and no waking. Every Victorian medicine cabinet had a little of this.']],
      wolfsbane: ['Wolfsbane', ['Wolfsbane. Aconite. Poisonous enough that you should wear gloves to pick it. Werewolves are said to dislike it. I haven’t asked one.']],
      pitchers: ['Pitcher plants', ['Pitcher plants. Insects go in. Insects don’t come out. I find them restful.']],
      can: ['A watering can. Tap to water the glasshouse', () => act('can', 'They’ve had plenty. Drown a belladonna and it sulks for a week.')],
      bonemeal: ['A sack of bone meal by the door. Tap to feed the plants', () => act('bonemeal', 'Bone meal, from downstairs. Ground fine. I don’t tell the roses where it came from, and they don’t ask.')],
      ferns: ['The fern case. Tap to mist the ferns', () => act('ferns', 'They like it damp and dim. So do I.')],
      tools: ['A tool board: the shears, a trowel, a hand fork, gloves and a dibber', ['The shears are back on their nail, where they belong. They were floating. I asked them not to.']],
      cabinet: ['A seed cabinet: rare, medicinal and poisonous seeds. Tap to open it', () => act('cabinet', 'Seeds labelled in my hand. Some of them I don’t remember buying.')],
      aloe: ['Aloe', ['Aloe, for burns. In this house there are a lot of burns.']],
      cannabis: ['A big, lush cannabis plant in a terracotta pot', ['Cannabis indica. Every chemist in Boston sells the tincture for pain and sleeplessness; I prefer to know where mine has been.', 'Hemp, Atticus calls it, as if that makes it rope. It does not make it rope.', 'For the patients. Mostly. The leaves go in the tincture, the flowers go in the tin, and the tin goes missing.', 'Water her on Sundays. Talk to her on Thursdays. She’s the only thing in this glasshouse that has never tried to poison anyone.'], () => h.tone(330, 0.25, 'sine', 0.015)],
      feverfew: ['Feverfew', ['Feverfew, for the headaches. Also for the fevers, in theory. Mostly the headaches.']],
      potions: ['Three potions on the shelf under the window', () => { if (window.PeculiariumPotion) window.PeculiariumPotion('tonic', 'Fresh from the bench. Brewed from something in this room. She won’t say which.'); else say('Fresh from the bench. Brewed from something in this room. I won’t say which.'); }],
      skull: ['A skull with something growing out of it', ['Moss, and a little yellow flower. Nature finds a way to make even me look sentimental.']],
      seeds: ['Seed packets', ['Seeds labelled in my hand. Some of them I don’t remember buying.']],
      lantern: ['A lantern hanging from the roof', () => act('lantern', 'Paraffin. It keeps the frost off the belladonna on the bad nights. The tentacled one leans toward it.')],
      tray: ['The sowing tray', () => act('tray', 'Bare soil, and plenty of patience. The seeds are in the cabinet.')],
      vent: ['An iron wheel on the wall, for the roof lights', () => act('vent', 'It winds the roof lights open. Three turns for the ferns. Four and the crows come in.')],
      diningwindow: ['The dining room’s window, curtained', ['The dining room. They can see in here over their soup. It puts some of them off the salad.', 'Somebody’s left a lamp lit in there. Nobody’s dining.']],
      palm: ['A Kentia palm', ['Every hotel lobby had one. They’ll live on gaslight, cigar smoke and neglect. So did most of the guests.']],
      treefern: ['A tree fern, taller than you are', ['It was old when there were no flowers yet. It looks at the geraniums as if they won’t last.', 'The brown ones are last year’s. I leave them on. It’s his only coat.']],
      trumpets: ['An angel’s trumpet, in flower', ['Angel’s trumpet. It smells best after dark, and then it’s best not to sit under it. People have sat under it.']],
      vine: ['A vine up the post and along the roof', ['Passionflower. The monks saw the whole crucifixion in it. I see a vine that won’t be told.']],
      tank: ['A slate tank of rainwater', ['For dipping the cans. Something lives at the bottom. We’ve agreed on the top six inches.']],
      tap: ['A brass tap over the tank', ['City water. The plants can tell. They don’t say anything, they just lean away.'], () => h.water(0.9, 1900, 0.06)],
      hose: ['A coil of hose', ['It’s a hose. I check every time. In this room I’d advise you to do the same.']],
      orchid: ['A white orchid', ['It flowers once a year, for nobody, in the worst week of winter. I respect that.']],
      staghorns: ['Staghorn ferns, mounted on boards', ['Antlers on a board. Nobody had to be shot for these.']],
      basket: ['A hanging basket', ['Mind your head. It drips when it’s been watered, and sometimes when it hasn’t.']],
      chair: ['A folding garden chair', ['Sit, if you like. Not with your back to the urn.']],
      table: ['A little iron table: a cup, and a red book', ['My herbal. It tells you what every plant in here will cure, and how much of it will cure you of everything.']],
      thermometer: ['A thermometer on the post', ['Fifty-five at night, never less. It’s the only room in the house I’d call warm.']],
      sillpots: ['Geraniums on the sill', ['They come in from the front path for the winter. They’re very common. I don’t mean it unkindly. So am I.']],
      aspidistra: ['An aspidistra', ['You can’t kill an aspidistra. I’ve seen it tried, and by professionals.']],
      shadeferns: ['Ferns under the bench', ['They like it under there. Plenty of things do.']],
      floorferns: ['A fern in a pot', ['A sword fern. It isn’t one. I’ve tried.']]
    },
    // Atticus's tunnels (tools/tunnels_bake.py): rooms.js's words; the bulb's are drafts for Marie (1 Jan 2027)
    tunnels: {
      furnace: ['The furnace, glowing', () => act('furnace', 'His furnace. It hasn’t gone out in sixty years. He has, several times.')],
      tunnel: ['The tunnel, going on into the dark. Tap to walk in', () => act('tunnel', 'It doesn’t go anywhere, says Atticus. Not without a light, it doesn’t.')],
      vault: ['A bricked-up arch, the mortar still pale: VAULT, not till the thaw', () => act('vault', 'The receiving vault. In winter the ground was too hard to dig, so the dead waited here for spring. Some of them are still waiting.')],
      retorts: ['Retorts and an alembic over a spirit lamp', ['Something distilling, a drop at a time. He says it’s the Animus. It smells of sulphur and the river.', 'Don’t touch the green one. Don’t touch the gold one either. He labels nothing, on purpose.'], () => { h.tone(900, 0.3, 'sine', 0.02); setTimeout(() => h.tone(700, 0.3, 'sine', 0.02), 400); }],
      bench: ['The long bench, with leather straps', ['The long bench. The straps are for the work, he says. Some nights the work struggles.', 'Scrubbed, mostly. The stains are older than either of us.']],
      bottles: ['Bottles in a row', ['Mercury, sulphur, salt, and one he only calls “the fourth”.']],
      letter: ['A letter on the bench, sealed, addressed to P.', ['His letter to Petunia, about Mrs. Piper. It’s been opened. By her. She read it twice.']],
      letters: ['Letters, in his hand', ['Letters he never sent. He writes them so the next Atticus will know what this one thought.']],
      candle: ['A candle', lampLine('candle', 'Lit. He’s always just stepped out.', 'Out. He’ll blame the draught.')],
      tools: ['Tools on a rail', ['Lock picks, mostly. And a spoon. Ask him about the spoon.']],
      steps: ['The steps, up to the laboratory', () => h.step('steps')],
      cane: ['His father’s cane, leaning by the steps', ['His father’s cane. The initials on the head are worn nearly smooth under his thumb.']],
      animus: ['THE ANIMUS, chalked on the wall', ['THE ANIMUS. He’s crossed out the soul, memory, the will and the name. Under them, in fresher chalk: “Is this what remains once we’re gone?”']],
      tally: ['A tally, chalked on the wall', ['A tally. Every mark is a time he came back. He doesn’t remember most of them; the marks do.', 'Thirty-three. He says thirty-three. The wall says otherwise, but the wall has had a hard life.']],
      notes: ['Notes he’s pinned up for himself, in case he forgets', () => act('notes', 'Notes to himself, in case he forgets. “Mind the third stair.”')],
      cot: ['A narrow cot', ['He doesn’t sleep. He lies down to be polite.']],
      trunk: ['A trunk marked A. N.', ['A. N. Atticus Nobody, last of the Nobodys. The trunk is the only thing he hasn’t sold.']],
      coat: ['His coat rack: the long black coat, the top hat, a red muffler', ['His other coat. The hat’s the same hat. He only has the one.', 'Petunia bought him the coat rack. Before that, the coat lived on the floor and the hat lived on the skull.', 'The muffler is red so she can find him in the fog.']],
      drip: ['Water dripping from the ceiling', () => act('drip', 'The Charles comes through the brick at high tide. You can see the line on the walls. Keep your books off the floor.')],
      bulb: ['A bare bulb on a wire', lampLine('wall', 'On. He wired it himself. Don’t touch the wire where the cloth’s worn through.', 'Out. He sees better without it. You don’t.')]
    },
    // the laboratory (tools/lab_bake.py): rooms.js's words; from `leyden` down, drafts for Marie (1 Jan 2027),
    dining: {
      peacock: ['A stuffed peacock on a marble pedestal, tail down. The plate says LORD BYRON', ['Lord Byron. He was beautiful, he was unbearable, and he screamed under my window for eleven years. I miss him most mornings.', 'Real feathers, all his own. He dropped them every August, and I kept every one.', 'They say peacock feathers in the house bring bad luck. By the time anybody told me, it was a bit late.']],
      gong: ['The dinner gong', () => { h.tone(98, 3.2, 'sine', 0.09, 92); h.tone(147, 2.6, 'sine', 0.05, 143); h.tone(233, 1.8, 'triangle', 0.025, 228); h.noise(0.5, 900, 0.03); say(pick('gong', ['Dinner. Nobody’s cooked, but it’s nice to be asked.', 'They can hear that in the attic. They can hear it in Copp’s Hill.', 'Once for dinner. Twice for fire. Three times and we count the guests.'])); }],
      places: ['The table, laid for ten', ['Ten places. We had thirteen once, in 1911. We don’t set thirteen any more.', 'Forks on the left, knives on the right, and nobody touches anything until I’ve sat down.', 'Work from the outside in. That’s cutlery. It’s also autopsies.']],
      placecard: ['A card at the head of the table: Reserved', ['Reserved. I can’t tell you who for. I can tell you they’re late.']],
      headchair: ['The chair at the head of the table', ['The head of the table. You may look at it.', 'I keep that place laid. It’s only manners.']],
      footchair: ['The chair at the foot of the table', ['Mine. I like to see the door.']],
      chairs: ['The dining chairs, in green leather', ['Green leather. It wipes clean. That’s the whole reason.', 'Somebody’s pushed their chair back and gone. I lay the place anyway.']],
      cloche: ['A silver dish cover', () => { h.tone(1320, 0.9, 'sine', 0.03, 1310); say(pick('cloche', ['Leave the lid on. It’s resting.', 'It’s hot. It was hot an hour ago, too. I don’t ask.', 'Somebody’s supper. Or somebody.'])); }],
      epergne: ['A silver centrepiece, with fruit', ['An épergne. You put it in the middle so you can’t see the person you’re not speaking to.', 'Peaches, plums and grapes. The feathers are the only part that won’t spoil.']],
      candelabra: ['Two candelabra', lampLine('candle', 'Everybody looks better by candlelight. Some of us insist on it.', 'Out. Mind the wax on the damask.')],
      gasolier: ['The gasolier', lampLine('gas', 'Up it goes. Now you can see what you’re eating.', 'Down. Some dishes want to be met in the dark.')],
      sconce: ['A gas bracket by the chimney glass', lampLine('sconce', 'Lit. He glares in this light. That’s the bird, not the portrait. There isn’t a portrait.', 'Out it goes.')],
      fire: ['The fire', lampLine('fire', 'Lit. The guest nearest the fire gets the soup hot and the back scorched.', 'Out. It’ll hold its heat through the fish.')],
      mantel: ['A chimneypiece in green marble', ['Green marble, from Connecticut. The stone’s called serpentine. Put your hand on it. It’s always cold.']],
      mirrorframe: ['A tall glass over the fire', ['It doubles the candles, and it doubles the company. Count the guests in the room, not in the glass.']],
      vase: ['Peacock feathers in a vase', ['More of Lord Byron. There was a great deal of him.']],
      clock: ['A black slate clock', () => { h.tone(1046, 0.5, 'sine', 0.03, 1040); say('Dinner’s at eight. It’s been nearly eight for some time.'); }],
      sideboard: ['A mahogany sideboard with a looking glass in it', ['It came in through the window in 1874, with six men and a good deal of language. It isn’t going out.', 'The middle drawer sticks. Good. Leave it sticking.']],
      tureen: ['A china soup tureen', ['Soup. It’s always soup first. You learn a lot about a person from how they look at the soup.']],
      decanters: ['Two decanters and the small glasses', ['Sherry on the left. The other’s claret, and it was a gift, so I’d let somebody else try it first.']],
      platepile: ['Blue and white plates', ['The good plates. If you drop one I won’t be cross. I’ll be quiet. You’d rather I was cross.']],
      wallplates: ['Four plates hung on the wall', ['They’re hung up because they’re chipped. Turn them round and every one of them has a story and a date.']],
      palm: ['A palm on a stand', ['A Kentia. It came through that window from the glasshouse for one party, and it’s never gone home.', 'You can hide a whole person behind a palm. I’ve watched it done.']],
      console: ['A side table', ['For the dishes coming in from the pantry, and the ones going back untouched.']],
      tantalus: ['A teapot, a jug and the dessert plates', ['For afterward. If everybody’s still here, there’s afterward.']],
      carpet: ['The carpet, all feathers and eyes', ['A hundred and something eyes in that carpet. They’re all very discreet.']],
      curtain: ['Velvet curtains', ['Peacock velvet. It holds the smell of every dinner since 1890. You can still find the oysters.']],
      window: ['The window, into the glasshouse', ['The glasshouse is on the other side. If a leaf taps on the glass during the fish, be polite and don’t let it in.']]
    },
    lab: {
      ring: ['An iron ring let into the flagstones by the slab, with a chain and an open shackle', ['For the subjects who wake up early. It happens more than the textbooks admit.', 'Bolted through the flagstones into the bedrock. Nobody has pulled one out yet. Several have tried.', 'Open, you’ll notice. I always leave them open. It’s a courtesy.'], () => h.noise(0.3, 900, 0.05)],
      chalkboard: ['A chalkboard: the Subject’s tally', ['My tally. The frame, the works, and a good coat. The coat comes last.']],
      subject: ['The Subject, on the slab', () => act('subject', 'Nothing on the slab yet. The frame comes from the specimens: find the keyholes, and the bones come down here.')],
      panel: ['The electrical panel: two gauges, three switches, and a great lever', () => act('panel', 'Sparks, and nothing for them to land in. Bones first.')],
      lamp: ['The operating lamp', lampLine('lamp', 'Electric, these days. Atticus wired it. It hums when someone’s on the slab.', 'Out. You’ll want it on again before you put your hand down anywhere.')],
      coil: ['An induction coil', () => act('coil', 'Forty thousand volts, give or take. Mostly give.')],
      workslabel: ['A label: the works, keep cool', ['The works: everything that makes a body more than a coat rack. One jar for each, as the season brings them.']],
      alembic: ['A copper alembic on a little furnace', () => act('alembic', 'The alembic. Heat in the pot, vapour in the head, drops down the beak. The Pickmans have distilled everything in this house at least once.')],
      tunneldoor: ['An arched door, chained shut', () => act('tunneldoor', 'His door, his chain, his padlock. January, he says. He’s very firm about January.')],
      labkit: ['The lab kit on its pegs: a holland coat, a leather apron, face shields, goggles, gauntlets, and waders', ['My apron. That stain was there when I bought it, I promise you.', 'Goggles for the coil, the shield for the alembic, gauntlets for the jars. The waders are for… reasons. We don’t discuss the waders.', 'The holland coat is the clean one. It has never once been clean.']],
      rack: ['A rack of surgical instruments on the wall', ['The amputation saw, a trephine for opening skulls, bone forceps, a catlin knife, a mallet, and a tourniquet. In that order, usually.', 'The trephine. Twist it and it cuts a neat round door in the skull. People have been doing that for seven thousand years, and some of them lived.'], () => h.tone(2400, 0.2, 'triangle', 0.02)],
      roll: ['A roll of surgical instruments', ['Scalpels, lancets, a tenaculum. Clean, all of them. Cleaner than you’d think.'], () => h.tone(2200, 0.25, 'triangle', 0.03)],
      bowl: ['A pewter bleeding bowl on a hook', ['A bleeding bowl, with the lines for measuring ounces. Bleeding never cured anything. I keep it to remind me.']],
      retort: ['A glass retort over a spirit lamp', ['Something purple, reducing nicely. Don’t breathe in for a bit.', 'The retort: the oldest shape in chemistry. The alchemists drew it as a bird.'], () => h.tone(500, 0.6, 'sine', 0.015, 520)],
      scales: ['Brass apothecary scales', ['Grains and scruples. Twenty grains to a scruple, and I have very few scruples.']],
      mask: ['A wire-frame ether mask', () => act('mask', 'Morton used a glass globe with a sponge in it. This is kinder. Lie down first.')],
      ether: ['A brown bottle labelled ETHER', () => act('ether', 'Don’t sniff it! … Well. Sit down a moment.')],
      mortar: ['A mortar and pestle', ['Ground bone, for the garden. The roses love it.']],
      demijohn: ['A stone demijohn: Aqua Vitae', ['Water of life. Alcohol, for the specimens and occasionally for me.']],
      books: ['A shelf of books', ['Gray’s, Vesalius, Bell on the nerves, and a cookbook. The cookbook is the most dangerous.', 'Somebody’s been at the Vesalius. Pawprints.']],
      crate: ['A crate stamped: the Subject, parts to follow', ['Parts to follow. They come with the episodes. The first of the works is due with the next one.']],
      leyden: ['Leyden jars, lined with foil', ['Leyden jars. They keep electricity the way a cellar keeps cider. Don’t uncork one with your tongue.']],
      pail: ['An enamel pail under the slab', ['For drips. He hasn’t got anything to drip yet. I like to be ready.']],
      drain: ['An iron drain in the floor', ['It goes where the kitchen’s goes. Something down there has opinions about what I pour.']],
      benchlamp: ['A green-shaded bulb over the bench', lampLine('bench', 'On. That’s the good light. I do the fiddly work here.', 'Off. Mind the scalpels.')]
    },
    // the pantry (tools/pantry_bake.py): a new room, so every word here is a draft for Marie (31 Dec 2026)
    pantry: {
      preserves: ['Preserves, in rows', ['Plum, quince, piccalilli, and one jar nobody labelled. I know what it is. It knows what I am.', 'Everything I put up in August. If a lid is domed, don’t open it, and don’t stand in front of it.']],
      stores: ['The shelves', ['Everything in its place. If something isn’t in its place, it moved itself, and you should let it settle.']],
      tins: ['Tins, painted and plain', ['Tea, biscuits, baking powder. The red one’s buttons. The other red one’s teeth.']],
      sacks: ['Flour and sugar, in sacks', ['Fifty pounds of each. I like to be ready. For what is nobody’s business.']],
      potatoes: ['A basket of potatoes', ['They’ve all got eyes. I turn them to the wall at night.']],
      bags: ['Beans, rice and oats', ['Beans for Saturday. Rice for when somebody’s ill. Oats for when somebody’s pretending.']],
      bottles: ['A jug of molasses and a bottle of vinegar', ['Molasses. We don’t make jokes about it in the North End. We make gingerbread.']],
      bread: ['Loaves, on the top shelf', ['Up there, away from the mice. The mice have been up there too. They left a very civil note.']],
      squash: ['Two squashes', ['Hubbards. You open them with an axe. I look forward to it all autumn.']],
      cabbages: ['Two cabbages', ['Cabbages. In a poor light they look like people listening.']],
      bin: ['A bin for the vegetables', ['Roots at the bottom, beets at the top. It’s not alphabetical. It’s by how much they bleed.']],
      binbeets: ['Beets, with their tops on', ['Beets. They come up out of the ground bleeding and nobody screams. I admire that in a vegetable.', 'Wash your hands after. People will ask you questions otherwise. They’ve asked me.']],
      binroots: ['Carrots and parsnips', ['The pale ones are parsnips. They aren’t carrots that have seen something. I checked.']],
      binturnips: ['Turnips', ['They carved these for Halloween before anybody had pumpkins. The faces were worse.']],
      apples: ['A basket of apples', ['Roxbury Russets. Ugly as sin, and they keep till spring. I’ve always felt a kinship.']],
      eggs: ['A basket of eggs', ['Count them before you come out. If there’s one more than when you went in, put it back.']],
      ham: ['A ham, hanging', ['There are two hams in this house, and only one of them stays where I hang it.']],
      sausages: ['A string of sausages', ['From the butcher on Salem Street. I watched him make them. I know exactly what’s in those.']],
      onions: ['Strings of onions and garlic', ['The garlic isn’t for that. It’s for soup.']],
      cupboard: ['A cupboard with a slate top', ['Slate. It stays cold all summer. So does whatever I lay out on it.']],
      china: ['The dining room’s china', ['The best service, for company. We had company in 1911.', 'Twelve plates. Thirteen, if you count them in the dark.']],
      shaft: ['The dumbwaiter’s shaft, with a little door to its works', ['Keep it shut, it says. That’s Atticus’s writing. He doesn’t say what from.'], () => h.tone(110, 0.5, 'sawtooth', 0.015, 90)],
      stool: ['A step stool', ['For the top shelf. Take it back down before you say anything you’d mind being overheard.']],
      light: ['A bare bulb on a string', lampLine('electric', 'On. Everything pretends it was sitting still.', 'Off. Listen a minute. That’s the potatoes.')],
      diningplate: ['A plate over the door: DINING ROOM', ['That door’s for carrying in the soup. There’s nobody to carry it in to yet.']]
    },
    // behind the chained case (tools/occult_bake.py): rooms.js's words; new, drafts for Marie: the lantern, the lamp over the cards
    occult: {
      altar: ['An altar, with candles, a cup and a book', ['My grandmother’s altar. She believed in it. I believe in her.', 'Don’t touch the cup. It isn’t wine and it isn’t empty.']],
      celandine: ['Aunt Celandine’s case: a spirit trumpet, notebooks, a black mirror', ['Aunt Celandine’s things. The trumpet still hums when someone dies on our street.']],
      zodiac: ['A zodiac wheel', ['When the planets line up just so, the linen cupboard upstairs goes somewhere else. Not yet.']],
      chart: ['A chart: salt, sulphur, mercury', ['Body, soul and spirit. Paracelsus. I keep the body part; the rest I leave to the family.']],
      divination: ['A divination table: cards, runes, a pendulum, a teacup', ['The cards say a journey. They always say a journey.', 'The pendulum swings yes. It always swings yes. That’s why I trust it least.', 'Tea leaves: a skull, a ship, and something that might be a cat.']],
      orrery: ['A brass orrery: the planets, where the family wants them', ['The planets as the family wants them, not as they are. When the sky catches up with the orrery, the linen cupboard opens. Not yet.', 'Grandmother wound it every full moon. I wind it when I remember. It doesn’t seem to mind.'], () => h.tone(660, 0.8, 'sine', 0.02, 880)],
      print: ['A print: Éliphas Lévi’s Baphomet, 1856. Tap to look closer', () => h.card('Éliphas Lévi, Baphomet, 1856', [], { list: 'ul', img: ['assets/rooms/occult-print-big.webp?v=1', 'Éliphas Lévi’s engraving of Baphomet'], foot: pick('baph', ['Lévi drew him for his book on high magic. The family thought he looked like Uncle Ambrose.', 'Solve on one arm, coagula on the other: take apart, put together. That’s anatomy, too.']) })],
      grimoires: ['Grimoires on the shelves', () => { if (window.PeculiariumShelves) { window.PeculiariumShelves.open('occult'); return; } say(pick('grim', ['The family library. Half of it is nonsense, and the other half works.', 'The Key of Solomon, three copies. They disagree with each other.'])); }],
      lantern: ['A pierced brass lamp hanging over the circle', lampLine('lantern', 'Lit. My cousin brought it home from Cairo, along with a cough and a great many opinions.', 'Out. The chalk shows better without it, she used to say.')],
      shade: ['A red silk lamp over the card table', lampLine('lamp', 'Lit. Red silk is kind to the cards, and to whoever is reading them.', 'Out. The cards say the same thing in the dark.')]
    },
    attic: {
      yellow: ['A strip of old yellow wallpaper, left behind the boxes', ['The paper came down the year I moved in. I missed a strip. I didn’t like the way it watched, and I’d rather not discuss it.', 'Yellow paper, at the top of the house, where the family kept people they didn’t care to explain. Somebody lay up here a long time, looking at that pattern.', 'Leave it. If you look at it long enough the pattern starts to look back, and then you have to decide whether you believe in that sort of thing.']],
      bolts: ['Four old bolt holes in the floorboards', ['Four bolt holes, a bed’s width apart. A bed was fixed to the floor up here once, so it couldn’t be moved. Or so nobody in it could move it.', 'The boards are worn in a path round where the bed stood. Someone walked round and round it for years. I know who.']],
      case: ['A glass case, locked: Season One', () => {
        if (!(curator || h.may('case'))) { say('The season museum. Season One goes in here when it’s over, in April. Locked till then; I have the only key, and I’ve put it somewhere clever.'); return; }
        const F = window.PeculiariumKeep.finds, S = window.PeculiariumSubject, n = k => Object.keys(F.all(k)).length, rows = [['The ten specimens: ' + n('specimens') + ' of 10'], ['From the episodes: ' + n('weekly')]]; if (S && S.on()) rows.push(['The Works: ' + n('organs') + ' of 12 jars, and the frame ' + n('specimens') + ' of 10']); rows.push(['Visiting specimens: ' + n('visitors')]);
        h.card('Season One', rows, { list: 'ul', head: 'Your key fits. The case is empty but for the labels; the season goes in on April 11, and what you found goes in with it.', foot: 'Petunia: “Don’t breathe on the glass. Nothing in here is finished, and neither are you.”' }); }],
      window: ['A round window', ['The only window up here. The pigeons think it’s theirs.']],
      raven: ['A stuffed raven on the case', ['Nevermore, says nobody. He was a gift from a Mr. Poe’s admirer. He came stuffed. I checked.', 'His eye follows you. It’s glass. It still follows you.'], () => h.tone(300, 0.2, 'sawtooth', 0.02, 200)],
      lamb: ['A two-headed lamb under a glass dome', ['A two-headed lamb, stuffed and mounted under glass. Born in Vermont in 1858, lived a day. The left head was the clever one.', 'Taxidermy oddities are a weakness of mine. So are lambs. Don’t tell the butcher.']],
      trunks: ['Three old trunks, and a stack of hatboxes', ['Costumes, mostly. And one trunk nobody has the key to.', 'Labels from Liverpool, Calcutta and Lowell. Somebody in this family travelled, and came back with less than they took.', 'Hatboxes. One of them is heavy. Hats aren’t heavy.']],
      jewel: ['A tray of mourning jewellery: jet beads, a hairwork brooch', ['Jet from Whitby, and a brooch woven from someone’s hair. I collect them. Every one is somebody who was missed.']],
      dressform: ['A dress form in a half-mourning dress: plum silk, trimmed in black', ['It came with the house, like most things up here. It moves when you’re not looking. It’s fine.', 'Half-mourning: after the two years in black crape you were allowed plum, with black at the edges. I wore the black for a week and then took up anatomy instead.', 'Plum means the worst is over. Somebody wore that and felt better. Mostly.']],
      bones: ['A classroom skeleton on a stand: Mr. Bones', ['Mr. Bones, from the Medical College. Retired. He clatters when the trams go by. There are no trams.', 'Articulated with brass wire. I did his left hand myself; the college did it backwards.', 'Two hundred and six bones. Count them. He’s got two hundred and seven. I don’t know where the extra came from.'], () => { for (let k = 0; k < 5; k++) h.tone(900 + Math.random() * 600, 0.05, 'square', 0.02, 0, k * 0.07); }],
      lady: ['A mannequin in an enormous dress and an enormous hat', ['Aunt Celandine’s afternoon dress, 1885, with the bustle. The hat has a whole ostrich on it, more or less.', 'Nobody puts the hat on. The last person who did started speaking in Celandine’s voice for a week.', 'She faces the window at night. I turn her back every morning.']],
      horse: ['A rocking horse', ['It rocks by itself sometimes. Draughts. Let’s say draughts.', 'Its name is Bucephalus. Nobody rode it. Something does.'], () => h.tone(120, 0.4, 'triangle', 0.02, 100)],
      phono: ['A phonograph with a great brass horn, and a crate of 78s', ['A tango, on a record from Buenos Aires, 1913. Atticus won’t dance it. The coat stand will.', 'Old recordings are a weakness of mine. Voices that stopped, still going round.'], () => { [392, 0, 392, 440, 466, 0, 440, 392, 349, 0, 392, 330, 294, 0, 0, 294, 330, 349, 392, 440, 0, 392, 349, 330].forEach((f, i) => { if (f) h.tone(f, 0.26, 'triangle', 0.035, 0, i * 0.21); if (i % 4 === 0) h.tone(f ? f / 2 : 98, 0.2, 'sine', 0.03, 0, i * 0.21); }); }],
      boxes: ['Boxes for when the neighbours move in', () => { if (h.keeping()) say(pick('nbx', ['The guest room things, a tea set, and Atticus’s coats. Petunia had them brought up when you signed for Keeping House. They come down when the ghosts do.', 'A.N. – coats. He has eleven. They all look the same. He says they don’t.'])); else say('Boxes marked GUEST ROOM, TEA SET and A.N. – COATS. Things for when the neighbours move in. That’s Keeping House, at the gaming table, if you’d like them to.'); }],
      bulb: ['A bare bulb on a cord', lampLine('gas', 'Atticus wired it in 1911. It hums a note he says is a B flat. It flickers when someone says his name downstairs.', 'Out. It goes on humming for a while.')],
      lantern: ['A barn lantern on a trunk', lampLine('lamp', 'Lit. Mind the hats. They’re mostly feather.', 'Out. Give the glass a minute before you touch it.')]
    },
    // Penelope's room (tools/penelope_bake.py): rooms.js's words; new, drafts for Marie: the ceiling light, the lamps when they are out, the curtains
    penelope: (() => { const P = () => window.PecPenelope; let au = null; return {
      casewall: ['The case wall: clippings, photographs and red string', () => { const c = P().now(); h.card('The case wall', [], { list: 'ul', head: 'Clippings, photographs, and red string from one to the next. Pinned in the middle this week: ' + c[3] + ', ' + c[0].toLowerCase() + ', ' + c[1] + '. In Penelope’s hand, on a card at the bottom: Who? Why? Where next?', link: c[4] ? ['The story, in full', c[4]] : null, foot: 'The wall changes every few days, as she moves on to the next story.' }); }],
      typewriter: ['A typewriter with a page in it', () => h.card('The page in the typewriter', [], { list: 'ul', head: P().now()[2].split('. ').slice(0, 3).join('. ') + '. (more)' })],
      phone: ['A candlestick telephone', ['Penelope’s line goes straight to the city desk. The city desk does not always want it to.', 'Operator? Get me the Globe. No, the other Globe.']],
      camera: ['A press camera with a flash', ['A press camera. The flash takes your eyebrows and gives you a headline.']],
      papers: ['A stack of newspapers', ['Every paper in Boston, every morning. She reads them to see who got it wrong.']],
      banker: ['A green banker’s lamp', lampLine('lamp', 'Green glass. She says it’s easier on the eyes at three in the morning. She would know.', 'Out. She’ll be back before it’s cold.')],
      desk: ['Her desk', ['Three drawers of notes, one of stockings, one locked. The locked one is for sources.']],
      frontpage: ['Her first front page, framed', ['PICKWICK CLUB COLLAPSES, by P. Pickman. Her first front page. Episode one, if you were listening.']],
      daybed: ['A brass daybed with a patchwork quilt, and a cloche hat on the bedpost', ['A daybed. She sleeps when the story does, and not before.', 'The cloche hat on the bedpost goes everywhere with her. So does the hatpin.']],
      walllamp: ['A wall lamp over the daybed', lampLine('wall', 'Electric. She had it put in herself and didn’t ask. The house sulked for a week.', 'Off. The house approves.')],
      light: ['The light overhead', lampLine('gas', 'On. She had the gas taken out. I heard about it from the gasman.', 'Off. That’s better for the photographs, she says. And for the secrets.')],
      radio: ['A cathedral radio: her reports', () => { let i = 0; const show = () => { const S = P().stories, r = S[i]; if (au) { au.pause(); au = null; } h.tone(523, 0.2, 'triangle', 0.02); h.noise(0.4, 2600, 0.03); if (window.PirateRadio) PirateRadio.off();
        const a = new Audio('assets/audio/penelope/report-' + (i + 1) + '.mp3'); a.volume = 0.9; a.play().then(() => { au = a; }).catch(() => {});                 // her recordings, once Marie has made them
        h.card('The wireless', [['◂ Turn the dial back', () => { i = (i + S.length - 1) % S.length; show(); }], ['Turn the dial on ▸', () => { i = (i + 1) % S.length; show(); }], ['The wireless: stations, and Petunia’s Pirate Radio', () => { if (au) { au.pause(); au = null; } if (window.Wireless) window.Wireless.open(); else say('Static. Try the dial again in a moment.'); }]], { list: 'ul', head: 'Station ' + (i + 1) + ' of ' + S.length + ' · ' + r[0] + ' · ' + r[1] + '. ' + r[2] }); }; show(); }],
      coat: ['A trench coat and a fedora on the stand, a press card in the band', ['PRESS, says the card in the hat. It gets her into most places, and her smile gets her into the rest.']],
      trunk: ['A steamer trunk with labels, and a suitcase on top', ['Paris, New York, Cairo. She went for the stories and came back with three more trunks. The suitcase is always packed. Always.']],
      bookcase: ['A bookcase of detective stories', ['Detective stories, train timetables and a dictionary with half the pages turned down.']],
      gramophone: ['A portable gramophone and a jazz record', ['Jazz, loud. Petunia bangs on the ceiling. Penelope turns it up.'], () => [392, 466, 523].forEach((f, i) => h.tone(f, 0.2 + 0.05 * i, 'square', 0.02, 0, i * 0.16))],
      pearls: ['Pearls on the windowsill', ['Her pearls. A reporter at the opera, a socialite at the docks: she dresses for whoever will talk.']],
      ashtray: ['An ashtray on the sill, a cigarette still burning, and a pack of Harbour Lights', ['Harbour Lights, Turkish blend. She says they keep her awake on a story. They keep her awake, full stop.', 'One still burning. She’ll be back for it; she always is.', 'Three ends in the tray. That’s a hard story, or a slow one.', 'She smokes at the open window so the room won’t smell of it. The room smells of it.']],
      fern: ['A fern', ['A Boston fern. It’s survived three editors and a fire.']],
      window: ['The window', ['Down there, the cab rank, and a boy selling the late edition. She’s usually in it.']],
      curtain: ['Pink curtains', ['Pink. Penelope says it’s salmon. It’s pink.']]
    }; })(),
    hall: {                                                                 // the hall's own lines, as they are in rooms.js; dining's are new (drafts for Marie, in house.json)
      coats: ['The hall stand: a black coat, an opera cape and a tall hat', ['My second-best coat. The best one is at the cleaner’s, for reasons.', 'The cape is for the opera, and for nights when I want to be looked at. Most nights.', 'Don’t touch the hat. There’s a hatpin in it, and the hatpin has opinions.']],
      rules: ['The house rules, framed', () => h.card('House rules', RULES.map(r => [r]), { list: 'ol', foot: 'P. Pickman, landlady' })],
      book: ['The visitors’ book, open on its stand', () => h.members().then(c => h.card('The visitors’ book', c.map(x => [x.label]), { list: 'ul', head: c.length ? 'Signed in this season:' : 'No names yet. The ink’s fresh.', foot: 'Members whose cups are on the shelf are listed here, the way they chose to be shown. Private cups stay private.' }))],
      umbrella: ['An umbrella stand, with a sword-stick in it', ['Two umbrellas and a cane. The cane has a blade in it. This is Boston; it rains, and people follow you.']],
      cupboard: ['The china cupboard', () => h.members().then(c => { const all = ['Every member’s cup comes down here when they’re not using it. The good china, and the Society.', 'Glass doors, so everyone can see who’s in the house.'].concat(c.slice(0, 12).map(x => 'A cup marked ' + x.label + '. ' + pick('hcup', ['One of ours.', 'They come down for tea when the house is quiet.', 'Not yours, I suspect. Put it back.']))); say(pick('china', all)); })],
      plate: ['A brass plate: Lantern & Lancet', () => { if (h.may('society')) { h.scrape(); h.step('plate'); } else say('The plate is loose, and warm. Behind it, something clicks, and stops. Members only.'); }],
      cellar: ['The cellar door, beside the stairs', () => { if (h.may('lab')) h.leave('lab', 'Down to the cellar…'); else say('Locked. I let people down there once I know they can be trusted with specimens: five of them found, or a hand in The Works. You have ' + h.found() + '.'); }],
      clock: ['A longcase clock', () => { h.chime(); const t = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', minute: '2-digit' }).format(new Date());
        say(pick('clock', ['It says ' + t + '. It’s usually right, which is more than I can say for most clocks in this house.', t + '. Boston time. The house keeps Boston time even when it’s somewhere else.'])); }],
      phone: ['A candlestick telephone', ['Hello? … Nobody. There’s never anybody. There’s breathing, sometimes.', 'The exchange says the line was disconnected in 1919. It rings anyway.', 'Wrong number. They wanted the undertaker. Easy mistake on this street.'], () => h.ring()],
      tube: ['A speaking tube, marked TUNNELS', () => { h.whistle(); say(h.tube() || pick('tube', ['You blow the whistle. A long way down, Atticus: “Is it supper?” It is not supper.', 'You blow the whistle. Nothing. Then, very faintly, dripping. Then something that might be humming.', 'You blow the whistle. “If that’s about the furnace,” says the tube, “I know.”'])); }],
      lantern: ['The hall lantern', lampLine('gas', 'Gas, with a glass box round it so the draught from the door doesn’t put it out. The draught has tried.', 'Out. The side lights will have to do.')],
      sconce: ['The gas brackets', lampLine('sconce', 'All three. The hall was never meant to be dark.', 'Down. Mind the umbrella stand.')]
    }
  };
}

/* ---------- the room in pictures, for a phone that can't do 3D: a few views of it, every thing in it as a button with her lines, and the way on ---------- */
function flatRoom(id, why) {
  if (flatNow) return; const spec = house.rooms[id], on = {}, said = {}; let at = 0, t = 0;
  if (!spec.flat) { location.replace('index.html?room=' + (spec.page || 'hall')); return; }
  flatNow = true; $('pb-stage').hidden = true; $('pb-sky').hidden = true; $('pb-lampsbtn').hidden = true; $('pb-lampsbox').classList.remove('on'); $('pb-nb').hidden = true; $('pb-list').textContent = ''; $('pb-dark').classList.remove('on'); $('pb-wait').hidden = true; $('pb-title').textContent = spec.name;
  const say = (text, title) => { const el = $('pb-say'); el.textContent = ''; el.onclick = null; if (title) { const b = document.createElement('b'); b.textContent = title; el.append(b, document.createElement('br')); } el.append(text); el.classList.add('on'); clearTimeout(t); t = setTimeout(() => el.classList.remove('on'), 3200 + 45 * text.length); };
  const pick = (k, l) => { said[k] = (said[k] == null ? Math.floor(Math.random() * l.length) : said[k] + 1) % l.length; return l[said[k]]; };
  Object.keys(spec.lamps || {}).forEach(k => { on[k] = 1; });
  const set = (k, v) => { on[k] = v; const n = Object.keys(on).filter(x => on[x] > 0).length / Math.max(1, Object.keys(on).length); pic.style.filter = 'brightness(' + (0.3 + 0.7 * n).toFixed(2) + ')'; };
  const lines = linesFor({ R: () => ({ on }), set, say, pick, chord() {}, chirp() {}, woke: () => false, lampLine: (k, lit, out) => () => { set(k, on[k] > 0 ? 0 : 1); say(on[k] > 0 ? lit : out); }, ...HOUSEHOLD, step: k => { const d = spec.doors[k]; location.href = d.to ? 'lab/house.html?room=' + d.to + '&from=' + d.at : 'index.html?room=' + d.page; } })[id] || {};
  const box = document.createElement('div'); box.id = 'pb-flat'; const pic = document.createElement('img'), views = document.createElement('div'), things = document.createElement('div');
  views.className = 'pb-views'; things.className = 'pb-things'; things.setAttribute('role', 'group'); things.setAttribute('aria-label', 'Things in the room');
  const btn = (label, fn, into) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.addEventListener('click', fn); into.append(b); return b; };
  const show = i => { at = i; pic.src = spec.dir + 'flat-' + spec.flat[i][0] + '.webp' + (spec.v || ''); pic.alt = spec.name + ': ' + spec.flat[i][1]; [...views.children].forEach((b, k) => b.setAttribute('aria-pressed', k === i ? 'true' : 'false')); };
  spec.flat.forEach((f, i) => btn(f[1], () => show(i), views));
  Object.entries(spec.doors || {}).forEach(([k, d]) => { if (d.own) return; const b = btn(d.label, () => { if (d.locked) { say(pick(k, d.locked)); return; } const n = house.rooms[d.to]; location.href = n && letIn(d.to) ? 'lab/house.html?room=' + d.to + (d.at ? '&from=' + d.at : '') + (new URLSearchParams(location.search).get('flat') ? '&flat=1' : '') : 'index.html?room=' + (d.page || (n || {}).page || 'hall'); }, things); b.className = 'door'; });
  if (id === 'dining') delete lines.placecard;      // until the card itself is in the room (it was under the cloche; tools/dining_bake.py stands it clear)
  if (id === 'kitchen') { delete lines.glasspanes; delete lines.pantryplate; Object.assign(lines, { spread: ['Supper on the table', [KITCHEN.spread.evening1[0]]], cat: ['Vesalius, the cat, on the floor by the dresser', ['Down on the floor, sulking. He likes the range warm, not on fire.', 'He’ll be back up the moment it’s banked. He keeps an eye on it.']] }); KITCHEN.bells.forEach((b, k) => { lines['bell' + k] = [k === 8 ? 'The ninth bell on the bell board' : 'The bell for ' + b[0], b[1]]; }); }      // the two door plates are doors already
  Object.entries(lines).forEach(([k, l]) => btn(l[0], () => { if (typeof l[1] === 'function') l[1](); else say(pick(k, l[1]), l[3]); }, things));
  const way = (spec.doors || {})[spec.out], a = document.querySelector('a[data-out]'), nx = way && house.rooms[way.to]; if (a && way) { a.href = nx && letIn(way.to) ? 'lab/house.html?room=' + way.to + '&from=' + way.at : 'index.html?room=' + (way.page || (nx || {}).page || 'hall'); a.textContent = '← ' + way.label; }
  box.append(pic, views, things); document.body.append(box); show(0); if (why) say(why);
  (spec.scripts || []).forEach(u => { if (document.querySelector('script[src="' + u + '"]')) return; const x = document.createElement('script'); x.src = u; document.head.appendChild(x); });      // the room's own sounds and shelves, here too
  if (!window.__pb) window.__pb = {}; window.__pb.flat = id; window.__pb.keys = mine ? () => keyRing(id) : null;
}

/* ---------- Marie's keys, opened where she stands (29 Dec): the same ring as in the picture rooms (assets/keyring.js). `walk` takes her to another 3D room without a new page ---------- */
function keyRing(here, walk) {
  const G = window.PecKeyring; if (!G || !mine) return; const at = houseName(here);
  HOUSEHOLD.card('My keys', G.keys.map(([r, name]) => [name, () => {
    for (let j = 0; j < 7; j++) HOUSEHOLD.tone(2600 + Math.random() * 2600, 0.2, 'triangle', 0.035, null, j * 0.045);
    if (r === at) return; const id = r === 'frontparlor' ? 'parlor' : r === 'parlor' ? 'seance' : r;
    if (id && house.rooms[id]) { if (walk) walk(id); else location.href = 'lab/house.html?room=' + id; return; }
    location.href = G.pages[r] || (r === 'copps' ? 'lab/copps-hill.html' : 'index.html?room=' + (r === 'max' || r === 'cassidy' ? 'peek-' + r : r));
  }]), { list: 'ul', head: 'Every door in the house, on one ring. Two of them are mine alone.' });
  const ul = document.querySelector('.pb-card ul'); if (!ul) return; ul.classList.add('ring');
  [...ul.querySelectorAll('button')].forEach((b, i) => { const c = G.keys[i][2]; b.classList.toggle('here', G.keys[i][0] === at); b.innerHTML = `<svg viewBox="0 0 64 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="${c}" stroke-width="4"/><circle cx="12" cy="12" r="3" fill="${c}"/><path d="M21 12h36v5h-5v-3h-4v4h-5v-4h-4" fill="none" stroke="${c}" stroke-width="4" stroke-linejoin="round"/></svg><span></span>`; b.lastChild.textContent = G.keys[i][1]; });
}

/* ---------- a note to Marie (from the old parlor, 16 Dec: if something misbehaves in here, tell her) ---------- */
(() => {
  const b = $('pb-note'), box = $('pb-notebox'), f = $('pb-notef'); if (!b || !f) return; const err = $('pb-noteerr'), post = 'The post is stuck. Try again in a moment.';
  b.addEventListener('click', () => { box.classList.toggle('on'); if (box.classList.contains('on')) $('pb-notemsg').focus(); }); $('pb-notex').addEventListener('click', () => box.classList.remove('on'));
  f.addEventListener('submit', e => {
    e.preventDefault(); const msg = $('pb-notemsg').value.trim(); if (msg.length < 2) { err.textContent = 'Write something first, dear.'; return; }
    const P = window.__pb || {}, dev = `[${$('pb-title').textContent}] ${innerWidth}×${innerHeight} @${devicePixelRatio}x · ${P.flat ? 'pictures' : P.seen ? P.seen().join(', ') : ''} · ${navigator.userAgent.slice(0, 160)}`;
    err.textContent = 'Posting…';
    fetch('data/notes.json', { cache: 'no-store' }).then(r => r.json()).then(c => String(c.api_url || '').replace(/\/$/, ''))
      .then(api => fetch(api + '/letter', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ vid: '', name: $('pb-notename').value, message: (msg + '\n\n' + dev).slice(0, 1000), trail: {}, website: '' }) }))
      .then(r => r.json().then(j => ({ ok: r.ok && j.ok, j }))).then(res => { if (!res.ok) { err.textContent = (res.j && res.j.error) || post; return; } f.innerHTML = '<p>Posted. Marie will read it and put it right. Thank you.</p>'; }).catch(() => { err.textContent = post; });
  });
})();

/* ---------- what the hall's things need from the rest of the house: who may go where, the members' names, a paper card, small sounds. The same places
   rooms.js looks (keep.js for keys, finds and settings), so nothing a visitor has earned is lost by coming in this way. ---------- */
const HOUSEHOLD = (() => {
  const K = () => window.PeculiariumKeep, ls = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const found = () => { try { return Object.keys(JSON.parse(ls('pec-specimens') || '{}') || {}).length; } catch (e) { return 0; } }, member = () => !!(ls('pec-member') && ls('pec-member-info') && ls('pec-member-info') !== 'null'), on = id => { try { return !!K().settings.get(id); } catch (e) { return false; } };
  let ac = null, shelf = null, theme = null;
  const tone = (f, dur, type, vol, to, at = 0) => { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const t = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.linearRampToValueAtTime(to, t + dur); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + dur + 0.02); } catch (e) {} };
  // Keeping House comes along only for people who ticked it (the speaking tube brings Atticus)
  if (on('house') && !window.PeculiariumKeeping) { const s = document.createElement('script'); s.src = 'assets/keeping.js?v=6'; document.head.appendChild(s); }
  const sound = (dur, freq, vol, shape) => { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const n = Math.ceil(ac.sampleRate * dur), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * shape(i / n); const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq; g.gain.value = vol; s.connect(f); f.connect(g); g.connect(ac.destination); s.start(); return f; } catch (e) { return null; } };
  return {
    tone, raw: ls, kept: k => { try { return JSON.parse(ls(k) || '{}') || {}; } catch (e) { return {}; } }, keep: (k, v) => { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v)); } catch (e) {} },
    me: () => { if (!member()) return null; try { return JSON.parse(ls('pec-member-info')); } catch (e) { return null; } }, noise: (dur, freq, vol) => sound(dur, freq, vol, t => 1 - t),
    water: (dur, freq, vol, away) => { const f = sound(dur, freq, vol, t => Math.min(1, t * 12) * (away ? Math.pow(1 - t, 1.4) : Math.min(1, (1 - t) * 6))); if (!f) return; f.Q.value = 0.7; if (away) { f.frequency.setValueAtTime(freq, ac.currentTime); f.frequency.exponentialRampToValueAtTime(freq * 0.25, ac.currentTime + dur); for (let k = 0; k < 7; k++) tone(180 + Math.random() * 260, 0.12, 'sine', 0.03, 90, 0.6 + k * 0.18 + Math.random() * 0.12); } },
    found, keeping: () => on('house'), may: r => curator || (K() && K().holds && K().holds(r)) || (r === 'society' ? member() : ['penelope', 'astro', 'occult', 'refuge', 'refuge1871', 'street1871'].includes(r) ? member() && !!(JSON.parse(ls('pec-member-info') || '{}') || {}).tester : r === 'lab' ? member() || on('works') || found() >= 5 : r === 'tunnels' ? dayNow() >= TUNNELS || (member() && !!(JSON.parse(ls('pec-member-info') || '{}') || {}).tester) : false),
    leave: (r, words) => { $('pb-wait').hidden = false; $('pb-wait').textContent = words; $('pb-dark').classList.add('on'); setTimeout(() => { location.href = 'index.html?room=' + r; }, 420); },
    // Marie's devices only: every lodger with a room, by their real name (the same list as Personal parcels on backstage)
    lodgers: () => { const key = ls('pec-curator-key'); if (!key) return Promise.reject(new Error('no key')); return fetch('data/notes.json', { cache: 'no-store' }).then(r => r.json()).then(c => fetch(String(c.api_url || '').replace(/\/$/, '') + '/tidy', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ key, action: 'members' }) })).then(r => r.json()).then(j => { if (!j.ok) throw new Error('refused'); return j.members.filter(m => m.painted && m.status !== 'gone').map(m => ({ id: m.id, label: m.name })).reverse(); }); },
    members: () => shelf || (shelf = fetch('data/notes.json', { cache: 'no-store' }).then(r => r.json()).then(c => fetch(String(c.api_url || '').replace(/\/$/, '') + '/society/shelf', { cache: 'no-store' })).then(r => r.json()).then(j => (j && j.cups) || []).catch(() => { shelf = null; return []; })),
    clink: () => { tone(900, 0.15, 'sine', 0.02, 600); }, scrape: () => tone(70, 1.4, 'sawtooth', 0.02, 50), drawer: () => tone(160, 0.5, 'sawtooth', 0.015, 110),
    tube: () => { try { return on('house') ? window.PeculiariumKeeping.tube() : null; } catch (e) { return null; } },
    chime: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, 1.6, 'sine', 0.045, 0, i * 0.42)), ring: () => { for (let i = 0; i < 6; i++) { tone(1250, 0.05, 'square', 0.02, 0, i * 0.07); tone(1500, 0.05, 'square', 0.02, 0, i * 0.07); } }, whistle: () => tone(1800, 0.6, 'sine', 0.03, 2200),
    theme: on => { if (!theme && on === false) return false; theme = theme || new Audio('assets/audio/theme-soft.mp3'); if (on === false || !theme.paused) { theme.pause(); return false; } if (window.PeculiariumMusic) window.PeculiariumMusic.stop(); theme.volume = 0.6; theme.currentTime = 0; theme.play().catch(() => {}); return true; },
    hush: () => { if (theme) theme.pause(); if (window.PeculiariumMusic) window.PeculiariumMusic.stop(); },
    frame: (title, src) => { HOUSEHOLD.card(title, [], { list: 'ul' }); const c = document.querySelector('.pb-card > div'), f = document.createElement('iframe'); f.title = title; f.src = src; c.classList.add('wide'); c.append(f); },
    card: (title, rows, o) => {
      const was = document.activeElement, c = document.createElement('div'); c.className = 'pb-card'; c.setAttribute('role', 'dialog'); c.setAttribute('aria-modal', 'true'); c.setAttribute('aria-label', title);
      const inn = document.createElement('div'), t = (tag, x, cls) => { const e = document.createElement(tag); e.textContent = x; if (cls) e.className = cls; return e; }, x = t('button', '×', 'x'); x.type = 'button'; x.setAttribute('aria-label', 'Close');
      const close = () => { c.remove(); removeEventListener('keydown', esc, true); if (was && was.focus) was.focus(); }, esc = e => { if (e.key === 'Escape') { e.stopPropagation(); close(); } };
      x.addEventListener('click', close); c.addEventListener('click', e => { if (e.target === c) close(); }); addEventListener('keydown', esc, true);
      inn.append(x, t('h2', title)); if (o.head) inn.append(t('p', o.head)); if (o.img) { const i = document.createElement('img'); i.src = o.img[0]; i.alt = o.img[1]; i.className = 'pic'; inn.append(i); } const l = document.createElement(o.list); rows.forEach(r => { const li = document.createElement('li'); if (r[1]) { const b = t('button', r[0]); b.type = 'button'; b.addEventListener('click', () => { close(); r[1](); }); li.append(b); } else li.textContent = r[0]; l.append(li); }); if (rows.some(r => r[1])) l.className = 'pick'; if (rows.length) inn.append(l); if (o.link) { const a = t('a', o.link[0], 'go'); a.href = o.link[1]; inn.append(a); } if (o.foot) inn.append(t('p', o.foot, 'foot')); c.append(inn); document.body.append(c); x.focus();
    }
  };
})();

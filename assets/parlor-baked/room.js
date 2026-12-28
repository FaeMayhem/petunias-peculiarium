/* The front parlor with baked light (27 Dec 2026; the whole room, 28 Dec).
   Marie, after a post on making browser 3D look like a real place: "I want the realistic version."
   The room was built and lit in Blender (tools/parlor_bake.py). Cycles worked out how the light really falls, and that
   light is painted onto the surfaces as pictures. This page has no lamps of its own. It adds up four baked lights
   (the gasolier, the fire, the oil lamp, the gas brackets) and the sky's, each of which can be switched, and works out only three things live: the
   flames, the mirror, and the shine on polished wood, brass and marble (taken from a small all-round picture of the room
   itself, made again whenever a light changes).
   Nothing runs when nobody is here: the page draws only when the view moves or the fire flickers (20 times a second, and
   only while the page is in view); after three minutes untouched the fire banks itself and the drawing stops. */
import * as THREE from '../vendor/three/three.module.min.js';
import { GLTFLoader } from '../vendor/three/GLTFLoader.js';
import { Reflector } from '../vendor/three/Reflector.js';
import { MeshoptDecoder } from '../vendor/three/meshopt_decoder.module.js';

const $ = id => document.getElementById(id);
const D = 'assets/parlor-baked/', V = '?v=5', SRC = ['gas', 'fire', 'lamp', 'sconce'], NS = SRC.length + 2;   // NS: pictures per mesh, its colour and one for each light and the sky
let curator = false; try { curator = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
if (!curator) {
  $('pb-wait').innerHTML = 'This room isn’t ready for company.<br><a href="index.html">Back to the house</a>';
} else main().catch(e => { $('pb-wait').textContent = 'The room wouldn’t open. ' + String(e && e.message || e).slice(0, 160); });

async function main() {
  const q = new URLSearchParams(location.search), coarse = matchMedia('(pointer: coarse)').matches;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, still = q.get('still') === '1', IDLE_MS = +q.get('idle') || 180000;
  const stage = $('pb-stage');
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });   // see-through where the window is: the live sky is behind the picture
  renderer.setClearColor(0x000000, 0);
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, coarse ? 1.75 : 2)); renderer.setSize(innerWidth, innerHeight);
  // the same film response the house's Blender pictures use (AgX), with their "medium high contrast" look laid over it: deeper
  // shadows and a little more colour than plain AgX gives
  const CT = 'vec3 CustomToneMapping( vec3 color ) { return color; }';
  if (THREE.ShaderChunk.tonemapping_pars_fragment.includes(CT)) THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(CT,
    `vec3 CustomToneMapping( vec3 color ) {
      vec3 c = pow( clamp( AgXToneMapping( color ), 0.0, 1.0 ), vec3( 1.0 / 2.2 ) );
      vec3 lo = 0.5 * pow( c / 0.5, vec3( ${(+q.get('con') || 1.18).toFixed(3)} ) ), hi = 1.0 - 0.5 * pow( ( 1.0 - c ) / 0.5, vec3( ${(+q.get('con') || 1.18).toFixed(3)} ) );
      c = mix( lo, hi, step( 0.5, c ) );
      float l = dot( c, vec3( 0.3, 0.6, 0.1 ) ); c = clamp( mix( vec3( l ), c, ${(+q.get('sat') || 1.22).toFixed(3)} ), 0.0, 1.0 );
      return pow( c, vec3( 2.2 ) );
    }`);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.CustomToneMapping; renderer.toneMappingExposure = +q.get('expo') || 0.88;
  stage.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(52, innerWidth / innerHeight, 0.05, 30);

  const tex = (f, srgb) => new THREE.TextureLoader().loadAsync(D + f + V).then(t => {
    t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.channel = 0;
    if (srgb) t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; });
  const GR = ['shell', 'things'];
  const [info, gltf, ...maps] = await Promise.all([
    fetch(D + 'room.json' + V).then(r => r.json()), new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(D + 'room.glb' + V),
    ...GR.flatMap(g => [tex('alb-' + g + '.webp', true), ...SRC.concat('sky').map(s => tex('lm-' + g + '-' + s + '.webp', false))])]);
  const Y = p => new THREE.Vector3(p[0], p[2], -p[1]);                       // Blender's axes to the page's
  const T = {}; GR.forEach((g, i) => { T[g] = { alb: maps[i * NS], lm: maps.slice(i * NS + 1, i * NS + NS), w: { value: new THREE.Vector4() }, sky: { value: new THREE.Vector3() } }; });

  /* ---------- the lights: how much of each baked light is added in ---------- */
  const on = { gas: true, fire: true, lamp: true, sconce: true }; let flick = 1, banked = false;
  const level = s => !on[s] ? 0 : s === 'fire' ? (banked ? 0.2 : flick) : 1;
  const glowMats = [];
  /* ---------- the daylight: Boston's real sun and weather, as the rest of the house has them ---------- */
  // The window faces north, so no sun comes straight in; what comes in is the sky's light. It was baked once, white; here it is
  // dimmed and tinted by the sun's real height and the real cloud. ?skyt=2026-12-27T08:00 and ?wx=code,cloud% try other hours.
  const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  let wxNow = null; const day = { level: 0, tint: [0.5, 0.6, 1], alt: -30, cloud: 0 };
  function daylight() {
    let alt = -30; try { alt = window.PecSky.sky().sun.alt; } catch (e) {}
    const cloud = wxNow && wxNow.cloud_cover != null ? wxNow.cloud_cover / 100 : 0.3, wet = wxNow && window.PecSky ? window.PecSky.kind(wxNow) : '';
    const up = sm(-7, 9, alt), high = sm(0, 38, alt);
    let lv = up * (0.5 + 0.5 * high) * (1 - 0.62 * cloud) * (wet ? 0.75 : 1);
    const blue = [0.42, 0.52, 1.0], north = [0.8, 0.89, 1.0], grey = [0.93, 0.95, 0.97], k = sm(-3, 14, alt);
    let t = blue.map((b, i) => b + (north[i] - b) * k).map((c, i) => c + (grey[i] - c) * cloud * 0.85);
    if (lv < 0.012) { lv = 0.012 * (1 - 0.5 * cloud); t = [0.5, 0.62, 1.0]; }           // night: a little moon and street light, enough to find the window by
    { const u = up, mixc = [[9, 14, 38], [150, 188, 226], [168, 176, 186]]; $('pb-sky').style.background = `rgb(${[0, 1, 2].map(i => { const d = mixc[1][i] + (mixc[2][i] - mixc[1][i]) * cloud; return Math.round(mixc[0][i] + (d - mixc[0][i]) * u); })})`; }   // behind the sky panels, for a sliver none of them reaches
    day.level = lv; day.tint = t; day.alt = alt; day.cloud = cloud;
  }
  const SKYGAIN = +q.get('skygain') || 2.4, outside = [];
  function weights() {
    GR.forEach(g => { T[g].w.value.set(...SRC.map(s => level(s) * info.tops[g][s])); T[g].sky.value.set(...day.tint.map(c => c * day.level * SKYGAIN * info.tops[g].sky)); });
    outside.forEach(o => o.material.color.setRGB(...o.userData.col.map((c, i) => (o.userData.self && day.level >= 0.1 ? 0.05 : c) * (o.userData.self && day.level < 0.1 ? 1 : day.tint[i] * (day.level * o.userData.k + 0.004)))));
    glowMats.forEach(m => { const e = m.userData.emit, k = e[3] * level(m.userData.glow) * (m.userData.glow === 'fire' ? 0.14 : 1.4); m.color.setRGB(e[0] * k + 0.02, e[1] * k + 0.02, e[2] * k + 0.02); });
  }

  /* ---------- materials: the baked colour, the three baked lights added up, and a live shine ---------- */
  const C = THREE.ShaderChunk.lights_fragment_maps, A = 'vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );',
    B = 'iblIrradiance += getIBLIrradiance( geometryNormal );', R1 = 'radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );',
    R2 = 'clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );';
  [A, B, R1, R2].forEach(s => { if (!C.includes(s)) console.warn('parlor-baked: three.js changed; missing', s); });
  // Each baked light is stored as the cube root of its share of a ceiling value: cube it, scale it, add the three.
  // The shine is live, in two parts. Each lamp (three gas globes, the fire, the oil lamp) gives a highlight worked out from where
  // you stand, so it slides over brass, marble and varnish as you look round; a lamp's highlight is let through only as far as
  // that lamp's own baked light reaches the spot, so things in its shadow do not glint. And polished things reflect a small
  // all-round picture of the room, held back where little light falls, so the dark under a chair does not gleam.
  // (Only the sources that have a place in SRC. The sky has none: counted as a lamp it was number -1, which reads and writes outside
  // pbDue and pbVis. A computer lets that pass; a phone may draw the whole room black, as Marie's did, 27 Dec.)
  const LN = Object.keys(info.lights).filter(n => SRC.includes(n.slice(2).replace(/\d+$/, ''))).sort(), NL = LN.length;
  const lampP = LN.map(n => { const l = info.lights[n], v = Y(l.at); return new THREE.Vector4(v.x, v.y, v.z, l.watts); });
  const lampC = LN.map(n => { const l = info.lights[n]; return new THREE.Vector4(l.col[0], l.col[1], l.col[2], SRC.indexOf(n.slice(2).replace(/\d+$/, ''))); });
  const lampR = LN.map(n => info.lights[n].r);
  const srcOf = n => 'xyzw'[SRC.indexOf(n.slice(2).replace(/\d+$/, ''))];
  const chunk = C.replace(A, `vec3 pbA = texture2D( lightMap, vLightMapUv ).rgb, pbB = texture2D( pbLmB, vLightMapUv ).rgb, pbC = texture2D( pbLmC, vLightMapUv ).rgb, pbE = texture2D( pbLmE, vLightMapUv ).rgb, pbD = texture2D( pbLmD, vLightMapUv ).rgb;
      pbA *= pbA * pbA * pbW.x; pbB *= pbB * pbB * pbW.y; pbC *= pbC * pbC * pbW.z; pbE *= pbE * pbE * pbW.w;
      vec3 pbIrr = ( pbA + pbB + pbC + pbE + pbD * pbD * pbD * pbSky ) * pbDim;
      float pbSO = clamp( dot( pbIrr, vec3( 0.3, 0.6, 0.1 ) ) / ${(+q.get('so') || 0.14).toFixed(3)}, 0.0, 1.0 );
      // Written out plainly for phones: no list is looked up by a worked-out number and no material is copied (both can go wrong on
      // phone graphics chips), and nothing that isn't a real number is let through. Marie's phone drew every surface black, 27 Dec.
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
      material.roughness = pbR0;
      reflectedLight.directSpecular += pbReal( pbSp );
      #ifdef USE_CLEARCOAT
        clearcoatSpecularDirect += pbReal( pbCo );
      #endif
      #ifdef USE_SHEEN
        reflectedLight.indirectDiffuse += pbIrr / ( 1.0 + pbIrr * 2.5 ) * material.sheenColor * pow( 1.0 - saturate( dot( geometryNormal, geometryViewDir ) ), 2.5 ) * ${(+q.get('rim') || 0.4).toFixed(2)};   // the nap catching light edge-on
      #endif
      vec4 lightMapTexel = vec4( pbIrr * PI, 1.0 );`)
    .replace(B, '').replace(R1, 'radiance += pbReal( getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) ) * pbSO;').replace(R2, 'clearcoatRadiance += pbReal( getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness ) ) * pbSO;');
  const shineU = { value: q.get('shine') === null ? 1 : +q.get('shine') };
  const made = {};
  function material(name, g) {
    const key = g + '|' + name; if (made[key]) return made[key];
    const d = info.mats[name] || { rough: 0.6, metal: 0, coat: 0 }, coat = d.coat >= 0.4 && !q.get('nocoat'), nap = d.sheen >= 0.25 && !q.get('nonap');
    const m = new (coat || nap ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial)({ map: T[g].alb, lightMap: T[g].lm[0], roughness: d.rough, metalness: d.metal });
    if (coat) { m.clearcoat = d.coat * 0.6; m.clearcoatRoughness = 0.16; }
    if (nap) { m.sheen = d.sheen * (+q.get('nap') || 0.4); m.sheenRoughness = 0.5; m.sheenColor = new THREE.Color(1, 1, 1); }   // the nap of velvet and flock paper: a soft light at the edges
    if (name.includes('glass')) { m.transparent = true; m.depthWrite = false; m.opacity = name.includes('decanter') ? 0.18 : 0.35; }
    m.onBeforeCompile = sh => {
      sh.uniforms.pbLmB = { value: T[g].lm[1] }; sh.uniforms.pbLmC = { value: T[g].lm[2] }; sh.uniforms.pbW = T[g].w; sh.uniforms.pbLmE = { value: T[g].lm[3] }; sh.uniforms.pbLmD = { value: T[g].lm[4] }; sh.uniforms.pbSky = T[g].sky; sh.uniforms.pbDim = { value: d.dim || 1 };
      sh.uniforms.pbLp = { value: lampP }; sh.uniforms.pbLc = { value: lampC }; sh.uniforms.pbLr = { value: lampR }; sh.uniforms.pbShine = shineU;
      sh.fragmentShader = sh.fragmentShader.replace('#include <lightmap_pars_fragment>', `#include <lightmap_pars_fragment>\nuniform sampler2D pbLmB, pbLmC, pbLmD, pbLmE; uniform vec4 pbW; uniform vec3 pbSky; uniform float pbDim; uniform vec4 pbLp[ ${NL} ]; uniform vec4 pbLc[ ${NL} ]; uniform float pbLr[ ${NL} ]; uniform float pbShine;\nvec3 pbReal( vec3 v ) { return vec3( v.r > 0.0 ? min( v.r, 60.0 ) : 0.0, v.g > 0.0 ? min( v.g, 60.0 ) : 0.0, v.b > 0.0 ? min( v.b, 60.0 ) : 0.0 ); }`)
        .replace('#include <lights_fragment_maps>', chunk);
    };
    m.customProgramCacheKey = () => 'pb' + (coat ? 'c' : nap ? 'n' : 's');   // (the dimming is a setting each material carries, not a different program)
    return (made[key] = m);
  }
  // The plain way of lighting the room, for a phone that can't manage the other: the same baked colour and the same baked lights, no live shine
  const plainMade = {};
  function plain(name, g) {
    const key = g + '|' + name; if (plainMade[key]) return plainMade[key]; const d = info.mats[name] || {}, L = T[g];
    return (plainMade[key] = new THREE.ShaderMaterial({ transparent: name.includes('glass'), depthWrite: !name.includes('glass'), uniforms: { map: { value: L.alb }, a: { value: L.lm[0] }, b: { value: L.lm[1] }, c: { value: L.lm[2] }, e: { value: L.lm[3] }, s: { value: L.lm[4] }, w: L.w, sky: L.sky, k: { value: (d.dim || 1) * (d.metal > 0.5 ? 0.8 : 1) }, o: { value: name.includes('glass') ? 0.35 : 1 } },
      vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
      fragmentShader: `uniform sampler2D map; uniform sampler2D a; uniform sampler2D b; uniform sampler2D c; uniform sampler2D e; uniform sampler2D s; uniform vec4 w; uniform vec3 sky; uniform float k; uniform float o; varying vec2 vUv;
        void main() { vec3 A = texture2D( a, vUv ).rgb, B = texture2D( b, vUv ).rgb, C = texture2D( c, vUv ).rgb, E = texture2D( e, vUv ).rgb, S = texture2D( s, vUv ).rgb;
          gl_FragColor = vec4( texture2D( map, vUv ).rgb * ( A * A * A * w.x + B * B * B * w.y + C * C * C * w.z + E * E * E * w.w + S * S * S * sky ) * k, o );
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` }));
  }
  const painted = [];
  const room = gltf.scene; scene.add(room); room.updateMatrixWorld(true); let mirrorSrc = null, tris = 0;
  room.traverse(o => {
    if (!o.isMesh) return;
    let g = null; for (let n = o; n && !g; n = n.parent) { const k = (n.name || '').split(/[_.]/)[0]; if (k === 'shell' || k === 'things' || k === 'glows' || k === 'mirror') g = k; }   // packing nests the meshes a level down
    tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
    if (g === 'mirror') { mirrorSrc = o; return; }
    if (g === 'glows') {
      const d = info.mats[o.material.name] || {}; const m = new THREE.MeshBasicMaterial(); m.userData = { glow: d.glow || 'gas', emit: d.emit || [1, 0.8, 0.5, 2] }; glowMats.push(m); o.material = m; return; }
    painted.push([o, o.material.name, g || 'things']); o.material = material(o.material.name, g || 'things');
  });

  /* ---------- the overmantel mirror: a true reflection, drawn afresh with each frame ---------- */
  let mirror = null;
  if (mirrorSrc) {
    mirrorSrc.geometry.computeBoundingBox(); const bb = mirrorSrc.geometry.boundingBox.clone().applyMatrix4(mirrorSrc.matrixWorld), sz = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
    mirrorSrc.visible = false; const px = coarse ? 512 : 1024;
    mirror = new Reflector(new THREE.PlaneGeometry(sz.x, sz.y), { textureWidth: px, textureHeight: Math.round(px * sz.y / sz.x), color: 0x8a8a8a, multisample: 4 });
    mirror.position.set(c.x, c.y, bb.max.z + 0.001); scene.add(mirror);
  }

  /* ---------- outside the window: the houses across the street, and the real sky behind everything ---------- */
  const [wt, , wsill, wh] = info.win, WXb = -info.size[0] / 2, lits = [];
  const brickTex = (() => {                                       // brick courses, drawn once: mottled, with mortar lines and soot under the eaves
    const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    for (let r = 0; r < 32; r++) for (let b = 0; b < 9; b++) { const v = 150 + rnd() * 90 | 0; g.fillStyle = `rgb(${v},${v - 8 - rnd() * 14 | 0},${v - 14 - rnd() * 16 | 0})`; g.fillRect(b * 32 - (r % 2) * 16, r * 8, 31, 7); }
    g.globalAlpha = 0.5; g.fillStyle = '#8a857c'; for (let r = 0; r < 32; r++) g.fillRect(0, r * 8 + 7, 256, 1);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const paneTex = (() => {                                        // a sash window seen from across the street: drawn curtains, a blind half down, the bars
    const c = document.createElement('canvas'); c.width = 64; c.height = 112; const g = c.getContext('2d'), l = g.createRadialGradient(32, 66, 4, 32, 60, 62); l.addColorStop(0, '#fff'); l.addColorStop(1, '#8a8a8a'); g.fillStyle = l; g.fillRect(0, 0, 64, 112);
    g.fillStyle = 'rgba(60,50,45,.55)'; g.fillRect(0, 0, 64, 26); [0, 1].forEach(r => { g.beginPath(); g.moveTo(r * 64, 0); g.lineTo(r ? 44 : 20, 0); g.quadraticCurveTo(r ? 48 : 16, 60, r ? 57 : 7, 112); g.lineTo(r * 64, 112); g.fill(); });
    g.fillStyle = '#17120f'; g.fillRect(0, 0, 64, 4); g.fillRect(0, 108, 64, 4); g.fillRect(0, 0, 4, 112); g.fillRect(60, 0, 4, 112); g.fillRect(0, 54, 64, 5); g.fillRect(30.5, 0, 3, 112);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const out = (geo, col, k, at, self, brick) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial(brick ? { map: brick === true ? brickTex : brick } : {})); m.userData = { col, k, self }; m.position.copy(Y(at)); outside.push(m); scene.add(m); return m; };
  // plain shapes for now: brick fronts, slate roofs, chimneys, and a few windows that light after dark
  [[-11, 6.5, 6.6], [-4.2, 6, 5.6], [2.6, 7, 7.0], [10, 7, 6.0]].forEach(([y, w, h], i) => {
    const front = new THREE.BoxGeometry(6, h, w - 0.08), uv = front.attributes.uv; for (let n = 0; n < uv.count; n++) uv.setXY(n, uv.getX(n) * w * 0.55, uv.getY(n) * h * 0.55);
    out(front, [[0.5, 0.26, 0.2], [0.42, 0.3, 0.25], [0.52, 0.3, 0.21], [0.4, 0.26, 0.23]][i], 0.62, [WXb - 21, y, h / 2 - 1.3], false, true);
    out(new THREE.BoxGeometry(6.4, 0.5, w + 0.1), [0.07, 0.075, 0.09], 0.9, [WXb - 21, y, h - 1.05]);
    out(new THREE.BoxGeometry(0.7, 1.5, 0.9), [0.3, 0.16, 0.12], 0.5, [WXb - 21.5, y + (i % 2 ? 1.6 : -1.9), h - 0.2], false, true);
    for (let f = 0; f < 2; f++) for (let c = -1; c <= 1; c++) {
      const litNow = (i * 7 + f * 3 + c + 5) % 4 === 0, win = out(new THREE.PlaneGeometry(0.85, 1.5), litNow ? [0.62, 0.34, 0.12] : [0.05, 0.055, 0.075], 0.5, [WXb - 17.98, y + c * 1.9, 0.9 + f * 2.5], litNow, paneTex);
      out(new THREE.BoxGeometry(0.12, 0.14, 1.05), [0.5, 0.48, 0.44], 0.6, [WXb - 17.95, y + c * 1.9, 0.08 + f * 2.5]);           // its stone sill
      win.rotation.y = Math.PI / 2; if (litNow) lits.push(win); }
  });
  const paved = (w, l, sc, col, at) => { const g = new THREE.BoxGeometry(w, 0.3, l), uv = g.attributes.uv; for (let n = 0; n < uv.count; n++) uv.setXY(n, uv.getX(n) * w * sc, uv.getY(n) * l * sc); out(g, col, 0.55, at, false, true); };
  paved(9, 60, 0.5, [0.27, 0.26, 0.27], [WXb - 9, 0, -1.55]); paved(4.6, 60, 0.28, [0.42, 0.33, 0.28], [WXb - 2.3, 0, -1.42]); paved(4.6, 60, 0.28, [0.42, 0.33, 0.28], [WXb - 15.8, 0, -1.42]);     // the setts, and a brick pavement each side
  // a sheet of sky, only for the mirror and for what polished things reflect (the page itself shows the real sky, drawn behind the picture)
  const backdrop = out(new THREE.PlaneGeometry(90, 60), [1, 1, 1], 5, [WXb - 40, 0, 12]); backdrop.rotation.y = Math.PI / 2; backdrop.visible = false;
  if (mirror) { const draw0 = mirror.onBeforeRender; mirror.onBeforeRender = function () { backdrop.visible = true; draw0.apply(this, arguments); backdrop.visible = false; }; }
  // The real sky: the house's own live sky (sun, moon, stars, cloud, rain, snow over Boston), painted on five flat panels that are
  // set behind the picture and turned with the view, as if they stood far away. North is straight out of the window.
  const RAD = Math.PI / 180, PW = 560, PH = 760, HF = 44, ALT = 26, panels = [];
  if (window.PecSky) [-80, -40, 0, 40, 80].forEach(off => {
    const el = document.createElement('div'); el.style.width = PW + 'px'; el.style.height = PH + 'px'; $('pb-sky').appendChild(el);
    window.PecSky.paint(el, { flat: { az: (360 + off) % 360, alt: ALT, hfov: HF }, rect: [0, 0, PW, PH], moon: 18, star: 0.13 });   // moon and stars at the size the rest of the house draws them
    const vec = (alt, az) => new THREE.Vector3(-Math.cos(az * RAD) * Math.cos(alt * RAD), Math.sin(alt * RAD), -Math.sin(az * RAD) * Math.cos(alt * RAD));   // north is -x here, east is -z
    const f = vec(ALT, off), r = vec(0, off + 90), u = new THREE.Vector3().crossVectors(f, r).negate(), sx = 1 / Math.tan(HF / 2 * RAD), sy = sx * PW / PH;
    // (the sky module's own "up" is r x f in its east-north-up frame; mirrored into this frame that is -(f x r)... checked below against straight up)
    if (u.y < 0) u.negate();
    panels.push({ el, dirs: [[0, 0], [PW, 0], [PW, PH], [0, PH]].map(([x, y]) => f.clone().addScaledVector(r, (x / PW * 2 - 1) / sx).addScaledVector(u, (1 - y / PH * 2) / sy).normalize()) });
  });
  function solve(A, b) {                                       // a small linear solve, for the four-corner fit below
    const n = b.length; for (let i = 0; i < n; i++) { let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(A[k][i]) > Math.abs(A[p][i])) p = k; [A[i], A[p]] = [A[p], A[i]]; [b[i], b[p]] = [b[p], b[i]];
      for (let k = i + 1; k < n; k++) { const m = A[k][i] / A[i][i]; for (let j = i; j < n; j++) A[k][j] -= m * A[i][j]; b[k] -= m * b[i]; } }
    const x = new Array(n); for (let i = n - 1; i >= 0; i--) { let t = b[i]; for (let j = i + 1; j < n; j++) t -= A[i][j] * x[j]; x[i] = t / A[i][i]; } return x; }
  const fwd = new THREE.Vector3(), pt = new THREE.Vector3();
  function skyPanels() {
    camera.updateMatrixWorld(); camera.getWorldDirection(fwd); const W = innerWidth, H = innerHeight;
    panels.forEach(p => {
      if (p.dirs.some(d => d.dot(fwd) < 0.015)) { p.el.style.visibility = 'hidden'; return; }
      const dst = p.dirs.map(d => { pt.copy(camera.position).addScaledVector(d, 200).project(camera); return [(pt.x + 1) / 2 * W, (1 - pt.y) / 2 * H]; });
      const src = [[0, 0], [PW, 0], [PW, PH], [0, PH]], A = [], b = [];
      src.forEach(([x, y], i) => { const [X, Yp] = dst[i]; A.push([x, y, 1, 0, 0, 0, -x * X, -y * X]); b.push(X); A.push([0, 0, 0, x, y, 1, -x * Yp, -y * Yp]); b.push(Yp); });
      const h = solve(A, b); if (!h.every(isFinite)) { p.el.style.visibility = 'hidden'; return; }
      p.el.style.visibility = 'visible'; p.el.style.transform = `matrix3d(${h[0]},${h[3]},0,${h[6]},${h[1]},${h[4]},0,${h[7]},0,0,1,0,${h[2]},${h[5]},0,1)`;
    });
  }

  /* ---------- the fire: sheets of flame, drawn afresh from moving noise ----------
     Marie's phone (PowerVR) showed the firelight flickering and no flames, with the noise worked out in the shader, twice over. So nothing
     here asks a phone for clever arithmetic: the noise is a small picture made once in the page, every smoothstep runs from low to high
     (the other way round is undefined and chips differ), and the colour is held to real numbers. flameCheck() then looks whether the
     flames change the picture; if not, painted flames take over, drawn with three.js's plain material, as the lamp globes are. */
  const fp = Y(info.lights.L_fire.at), NZ = 256, nz = new Float32Array(NZ * NZ);
  (() => {                                                      // four octaves of smooth noise that tiles; one unit of noise is 32 dots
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
  const nzTex = new THREE.DataTexture(nzPx, NZ, NZ); nzTex.wrapS = nzTex.wrapT = THREE.RepeatWrapping; nzTex.magFilter = nzTex.minFilter = THREE.LinearFilter; nzTex.needsUpdate = true;
  const flameSrc = {
    transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false,   // laid over the bricks, not added to them: added light vanished against the bright firebox (Marie, 27 Dec: "it needs more visible flame")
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
  const flames = q.get('flames') === '0' ? [] : [[0, 0.66, 0.6, 0], [-0.14, 0.5, 0.5, 0.5], [0.15, 0.48, 0.46, -0.6], [0.02, 0.4, 0.4, 1.3]].map(([x, w, hgt, ry], i) => {
    const g = new THREE.PlaneGeometry(w, hgt); g.translate(0, hgt / 2, 0);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ ...flameSrc, uniforms: { nz: { value: nzTex }, t: { value: i * 3.7 }, seed: { value: i * 1.9 + 0.3 }, lit: { value: 1 } } }));
    m.position.set(fp.x + x, 0.19, fp.z - 0.09 + i * 0.014); m.rotation.y = ry; m.renderOrder = 5; scene.add(m); return m; });

  // the painted flames: the same flame worked out here instead of on the graphics chip, 24 pictures of it on one sheet, shown in turn
  const FC = 6, FR = 4, FW = 64, FH = 80; let flameWay = 'drawn', flameSaw = [];
  function paintedFlames() {
    const c = document.createElement('canvas'); c.width = FC * FW; c.height = FR * FH; const g = c.getContext('2d'), im = g.createImageData(c.width, c.height);
    const wrap = v => ((Math.floor(v) % NZ) + NZ) % NZ, N = (x, y) => nz[wrap(y * 32) * NZ + wrap(x * 32)], ss = (a, b, v) => { v = Math.max(0, Math.min(1, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
    for (let f = 0; f < FC * FR; f++) for (let j = 0; j < FH; j++) for (let i = 0; i < FW; i++) {
      const x = (i + 0.5) / FW * 2 - 1, y = 1 - (j + 0.5) / FH, t = f * 0.05, sway = (N(y * 1.5 + 0.3, t * 0.7) - 0.5) * 0.55 * y, n1 = N((x + sway) * 2.2 + 0.9, y * 2.6 - t * 1.9), n2 = N((x + sway) * 5 - 0.3, y * 5 - t * 3.1);
      const ht = (1 - Math.abs(x + sway) * 1.25) * (0.5 + 0.8 * n1) - y * (1.05 - 0.3 * n2), k1 = ss(0, 0.35, ht), k2 = ss(0.25, 0.7, ht), k3 = ss(0.65, 1, ht) * (1 - y);
      const col = [[0.8, 1, 1, 1], [0.1, 0.42, 0.8, 0.96], [0.02, 0.05, 0.32, 0.78]].map(v => { let r = v[0] + (v[1] - v[0]) * k1; r += (v[2] - r) * k2; return r + (v[3] - r) * k3; });
      const o = (((f / FC | 0) * FH + j) * c.width + (f % FC) * FW + i) * 4, edge = i < 1 || i > FW - 2 || j < 1 ? 0 : 1;
      col.forEach((v, n) => { im.data[o + n] = Math.min(255, v * 285); }); im.data[o + 3] = edge * 255 * ss(0, 0.3, ht) * ss(0, 0.05, y) * (0.78 + 0.22 * n2);
    }
    g.putImageData(im, 0, 0);
    flames.forEach((m, i) => {
      const tx = new THREE.CanvasTexture(c); tx.repeat.set(1 / FC, 1 / FR); tx.generateMipmaps = false; tx.minFilter = THREE.LinearFilter;
      m.material = new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }); m.userData.at = i * 7; });
    flameWay = 'painted'; flameStep(0);
  }
  function flameStep(d) {
    flames.forEach(m => {
      if (flameWay === 'drawn') { m.material.uniforms.t.value = (m.material.uniforms.t.value + d) % 80; return; }      // 80: every scroll is back where it started, so nothing jumps
      m.userData.at = (m.userData.at + d / 0.05) % (FC * FR); const f = Math.floor(m.userData.at); m.material.map.offset.set((f % FC) / FC, 1 - (1 + (f / FC | 0)) / FR); });
  }
  function flameLook() {       // how much the flames change a small picture of the hearth: with them, less without them
    const rt = new THREE.WebGLRenderTarget(48, 48), e = new THREE.PerspectiveCamera(40, 1, 0.05, 30), px = [new Uint8Array(9216), new Uint8Array(9216)];
    e.position.set(fp.x, 0.75, fp.z + 1.3); e.lookAt(fp.x, 0.42, fp.z); e.updateMatrixWorld(); const was = flames.map(m => m.visible), mv = mirror && mirror.visible; if (mirror) mirror.visible = false;
    try { [true, false].forEach((v, i) => { flames.forEach(m => { m.visible = v; }); renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, e); renderer.readRenderTargetPixels(rt, 0, 0, 48, 48, px[i]); }); }
    finally { renderer.setRenderTarget(null); flames.forEach((m, i) => { m.visible = was[i]; }); if (mirror) mirror.visible = mv; rt.dispose(); }
    let n = 0; for (let i = 0; i < 9216; i += 4) if (Math.max(Math.abs(px[0][i] - px[1][i]), Math.abs(px[0][i + 1] - px[1][i + 1])) > 14) n++; return n / 2304 * 100;
  }
  function flameCheck() {
    if (!flames.length) return; const look = () => { let n = 0; try { n = flameLook(); } catch (e) {} flameSaw.push(flameWay + ' ' + n.toFixed(1) + '%'); return n; };
    if (q.get('flame') === 'painted') { paintedFlames(); look(); return; }
    if (look() < 2 || q.get('failflame')) { paintedFlames(); look(); }
  }

  /* ---------- the shine: an all-round picture of the room as it is lit now, for polished things to reflect ---------- */
  const cubeRT = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType }), cube = new THREE.CubeCamera(0.1, 20, cubeRT);
  cube.position.set(0, 1.35, -0.7); const pm = new THREE.PMREMGenerator(renderer); let envRT = null;
  function shine() {
    weights(); if (mirror) mirror.visible = false; backdrop.visible = true;
    cube.update(renderer, scene); backdrop.visible = false; const next = pm.fromCubemap(cubeRT.texture);
    Object.values(made).forEach(m => { m.envMap = way ? null : next.texture; m.envMapIntensity = +q.get('env') || 1; m.needsUpdate = !envRT; });
    if (envRT) envRT.dispose(); envRT = next; if (mirror) mirror.visible = true;
  }

  /* ---------- does it really show? The page looks at its own picture, and if the walls came out black it tries a simpler way ---------- */
  let way = 0, seen = []; const WAYS = ['full', 'no reflections', 'plain'];
  function lookAt() {       // how bright the painted surfaces are, out of 255, without the lamps' own globes, the flames, the mirror or the street
    const rt = new THREE.WebGLRenderTarget(32, 32), px = new Uint8Array(32 * 32 * 4), eye2 = new THREE.PerspectiveCamera(60, 1, 0.05, 30), hid = [];
    const hide = o => { if (o && o.visible) { hid.push(o); o.visible = false; } };
    flames.forEach(hide); outside.forEach(hide); hide(mirror); room.traverse(o => { if (o.isMesh && glowMats.includes(o.material)) hide(o); });
    eye2.position.copy(Y(info.stand)); eye2.lookAt(Y(info.look)); eye2.updateMatrixWorld();
    const was = { ...on }; SRC.forEach(s => { on[s] = true; }); weights();
    renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, eye2); renderer.readRenderTargetPixels(rt, 0, 0, 32, 32, px); renderer.setRenderTarget(null);
    Object.assign(on, was); weights(); hid.forEach(o => { o.visible = true; }); rt.dispose();
    if (way < +q.get('fail')) return 0; let sum = 0; for (let i = 0; i < px.length; i += 4) sum += Math.max(px[i], px[i + 1], px[i + 2]); return sum / 1024;
  }
  function setWay(n) {
    way = n; painted.forEach(([o, name, g]) => { o.material = n === 2 ? plain(name, g) : material(name, g); });
    Object.values(made).forEach(m => { m.envMap = n ? null : envRT && envRT.texture; m.needsUpdate = true; });
  }
  function check() {
    const from = Math.min(2, +q.get('way') || 0); if (from) setWay(from);
    for (let n = from; n < 3; n++) { if (n > way) setWay(n); let b = 0; try { b = lookAt(); } catch (e) {} seen.push(WAYS[n] + ' ' + b.toFixed(1)); if (b > 2) return; }
  }

  /* ---------- where you stand and where you look ---------- */
  const RX = info.size[0] / 2, RZ = info.size[1] / 2, home = Y(info.stand), pos = home.clone();
  const look0 = Y(info.look).sub(home), yaw0 = Math.atan2(-look0.x, -look0.z), pitch0 = Math.atan2(look0.y, Math.hypot(look0.x, look0.z)); let yaw = yaw0, pitch = pitch0, zoom = 1;
  function lens() {
    const a = innerWidth / innerHeight; camera.aspect = a;
    const base = a >= 1.2 ? info.fov : Math.min(70, 2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(30)) / a)));
    camera.fov = base / zoom; camera.updateProjectionMatrix();
  }
  function place() { camera.position.copy(pos); camera.rotation.set(pitch, yaw, 0, 'YXZ'); }
  let dirty = true, raf = 0, last = performance.now(), frames = 0;
  const draw = () => { dirty = true; if (!raf) raf = requestAnimationFrame(frame); };
  function frame(now) {
    raf = 0; if (!dirty) return; dirty = false; place(); skyPanels(); renderer.render(scene, camera); frames++;
    if (walk) stride(now); if (turn) turning(now);
  }
  /* ---------- walking: tap the floor to go there, or step with the bar's Closer and Farther or the up and down arrows. The way goes round
     the furniture (its footprints are in room.json, `solid`); the picture is redrawn only while somebody walks. ---------- */
  const GS = 0.1, GI = Math.round(RX * 2 / GS), GJ = Math.round(RZ * 2 / GS), X = i => -RX + (i + 0.5) * GS, Z = j => -RZ + (j + 0.5) * GS; let walk = null, turn = null;
  const grid = (() => {
    const g = new Uint8Array(GI * GJ), seen = new Uint8Array(GI * GJ);
    for (let j = 0; j < GJ; j++) for (let i = 0; i < GI; i++) { const x = X(i), y = -Z(j);
      g[j * GI + i] = Math.abs(x) < RX - 0.3 && Math.abs(y) < RZ - 0.3 && !info.solid.round.some(c => Math.hypot(x - c[0], y - c[1]) < c[2]) && !info.solid.box.some(b => x > b[0] && x < b[1] && y > b[2] && y < b[3]) ? 1 : 0; }
    const q = [near(g, home.x, home.z)]; seen[q[0]] = 1;                       // only what can be reached on foot from the door
    while (q.length) { const c = q.pop(), i = c % GI, j = (c - i) / GI; [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([a, b]) => { const u = i + a, v = j + b, n = v * GI + u; if (u >= 0 && v >= 0 && u < GI && v < GJ && g[n] && !seen[n]) { seen[n] = 1; q.push(n); } }); }
    return seen; })();
  function near(g, x, z) { let best = 0, bd = 1e9; for (let n = 0; n < g.length; n++) if (g[n]) { const d = Math.hypot(X(n % GI) - x, Z(Math.floor(n / GI)) - z); if (d < bd) { bd = d; best = n; } } return best; }
  function route(x, z) {
    const a = near(grid, pos.x, pos.z), b = near(grid, x, z), from = new Int32Array(GI * GJ).fill(-1), cost = new Float32Array(GI * GJ).fill(1e9), open = [a]; cost[a] = 0;
    while (open.length) { let k = 0; for (let i = 1; i < open.length; i++) if (cost[open[i]] < cost[open[k]]) k = i; const c = open.splice(k, 1)[0]; if (c === b) break; const i = c % GI, j = (c - i) / GI;
      for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const ii = i + u, jj = j + v, n = jj * GI + ii; if ((!u && !v) || ii < 0 || jj < 0 || ii >= GI || jj >= GJ || !grid[n] || !grid[j * GI + ii] || !grid[jj * GI + i]) continue;
        const d = cost[c] + Math.hypot(u, v); if (d < cost[n] - 1e-4) { cost[n] = d; from[n] = c; open.push(n); } } }
    const p = []; for (let c = b; c !== -1 && c !== a; c = from[c]) p.unshift([X(c % GI), Z(Math.floor(c / GI))]); return p;
  }
  function goTo(x, z) {
    const p = route(x, z); if (!p.length) return false; turn = null;
    if (calm) { [pos.x, pos.z] = p[p.length - 1]; walk = null; } else walk = { p, t: 0 }; draw(); return true;
  }
  function stride(t) {
    const dt = walk.t ? Math.min(0.06, (t - walk.t) / 1000) : 0.016; walk.t = t; let left = 1.5 * dt;
    while (walk.p.length && left > 0) { const [x, z] = walk.p[0], d = Math.hypot(x - pos.x, z - pos.z); if (d <= left) { pos.x = x; pos.z = z; left -= d; walk.p.shift(); } else { pos.x += (x - pos.x) / d * left; pos.z += (z - pos.z) / d * left; left = 0; } }
    if (!walk.p.length) walk = null; draw();
  }
  function go(dir) {        // a pace forward or back: the first place to stand that way, round whatever is in between
    const dx = -Math.sin(yaw) * dir, dz = -Math.cos(yaw) * dir, at = (x, z) => { const i = Math.floor((x + RX) / GS), j = Math.floor((z + RZ) / GS); return i >= 0 && j >= 0 && i < GI && j < GJ && grid[j * GI + i]; };
    for (let d = 0.6; d < 4; d += 0.1) { const x = pos.x + dx * d, z = pos.z + dz * d; if (Math.abs(x) > RX || Math.abs(z) > RZ) break; if (at(x, z)) { goTo(x, z); return; } }
    let best = -1, bs = 0.12; for (let n = 0; n < grid.length; n++) if (grid[n]) { const x = X(n % GI) - pos.x, z = Z(Math.floor(n / GI)) - pos.z, v = x * dx + z * dz - 0.6 * Math.abs(x * dz - z * dx); if (v > bs) { bs = v; best = n; } }
    if (best >= 0) goTo(X(best % GI), Z(Math.floor(best / GI))); else say('That’s as far as the furniture allows.');
  }
  function face(p) {        // turn to look at a spot
    const d = p.clone().sub(pos), y1 = Math.atan2(-d.x, -d.z), p1 = Math.max(-1.1, Math.min(1.1, Math.atan2(d.y, Math.hypot(d.x, d.z))));
    const dy = Math.atan2(Math.sin(y1 - yaw), Math.cos(y1 - yaw)); if (calm || still) { yaw += dy; pitch = p1; draw(); return; }
    turn = { t0: performance.now(), y: yaw, p: pitch, dy, dp: p1 - pitch }; draw();
  }
  function turning(now) { const k = Math.max(0, Math.min(1, (now - turn.t0) / 600)), e = k * k * (3 - 2 * k); yaw = turn.y + turn.dy * e; pitch = turn.p + turn.dp * e; if (k >= 1) turn = null; draw(); }
  function straighten() { walk = turn = null; pos.copy(home); yaw = yaw0; pitch = pitch0; zoom = 1; lens(); draw(); }

  /* ---------- the fire's own clock: it flickers while someone is here, and banks itself when nobody is ---------- */
  let clock = 0, timer = 0, idleAt = performance.now() + IDLE_MS;
  function tick() {
    if (document.hidden || !on.fire || banked) return;
    if (performance.now() > idleAt) { bank(true); return; }
    clock += 0.05; flameStep(0.05);
    flick = 0.86 + 0.1 * Math.sin(clock * 11.3) * Math.sin(clock * 3.1) + 0.06 * Math.sin(clock * 23.7); weights(); draw();
  }
  function run() { clearInterval(timer); timer = 0; if (!calm && !still && on.fire && !banked) timer = setInterval(tick, 50); }
  function bank(b) { banked = b; flames.forEach(m => { m.visible = on.fire && !banked; }); flick = 1; shine(); eye(); run(); draw(); }
  let justWoke = false;
  function touched() { idleAt = performance.now() + IDLE_MS; justWoke = banked; if (banked) bank(false); }
  // the eye opens up when the room goes dim: with the gasolier out, the picture is exposed for the firelight or the lamp instead
  const EXPO = renderer.toneMappingExposure; let eyeTo = EXPO, eyeRaf = 0;
  function eye(now) {
    const budget = (on.gas ? 1 : 0) + (on.fire ? (banked ? 0.06 : 0.22) : 0) + (on.lamp ? 0.14 : 0) + (on.sconce ? 0.3 : 0) + day.level * 2.2;      // daylight counts too: the eye closes down at noon
    eyeTo = EXPO * Math.min(3.4, Math.max(0.62, Math.pow(Math.max(budget, 0.02), -0.62)));
    if (calm || still || now === true) { renderer.toneMappingExposure = eyeTo; return; }
    cancelAnimationFrame(eyeRaf);
    (function ease() { const d = eyeTo - renderer.toneMappingExposure; renderer.toneMappingExposure += d * 0.07; draw();
      if (Math.abs(d) > 0.004) eyeRaf = requestAnimationFrame(ease); else renderer.toneMappingExposure = eyeTo; })();
  }
  function set(s, v) {
    on[s] = v; $('pb-' + s).setAttribute('aria-pressed', v ? 'true' : 'false');
    if (s === 'fire') flames.forEach(m => { m.visible = v && !banked; });
    shine(); eye(); run(); draw();
  }
  SRC.forEach(s => $('pb-' + s).addEventListener('click', () => { touched(); set(s, !on[s]); }));
  $('pb-fwd').addEventListener('click', () => { touched(); go(1); }); $('pb-back').addEventListener('click', () => { touched(); go(-1); }); $('pb-straight').addEventListener('click', () => { touched(); straighten(); });
  addEventListener('keydown', e => { if (e.target.closest && e.target.closest('input,select,textarea,[role=slider]')) return; if (/^Arrow/.test(e.key)) e.preventDefault(); if (e.key === 'ArrowUp') { touched(); go(1); } else if (e.key === 'ArrowDown') { touched(); go(-1); }
    else if (e.key === 'ArrowLeft') { touched(); yaw += 0.12; draw(); } else if (e.key === 'ArrowRight') { touched(); yaw -= 0.12; draw(); } });

  /* ---------- looking round: drag, and pinch or scroll to look closer ---------- */
  const pts = new Map(); let pinch = 0, tapAt = null;
  stage.addEventListener('pointerdown', e => { touched(); stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); pinch = 0; turn = null; tapAt = pts.size === 1 ? [e.clientX, e.clientY, performance.now()] : null; stage.style.cursor = 'grabbing'; });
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

  /* ---------- the things you can tap, and what Petunia says about them ----------
     Each is a box in room.json (`taps`, in metres, from tools/parlor_bake.py). The nearest box under the finger answers, so a chair in
     front of the organ is the chair. Every one is also a button for a keyboard or a screen reader (#pb-list), which turns you to face it. */
  let sayT = 0; const said = {};
  function say(t, title) {
    const el = $('pb-say'); el.textContent = ''; if (title) { const b = document.createElement('b'); b.textContent = title; el.append(b, document.createElement('br')); }
    el.append(t); el.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => el.classList.remove('on'), 3200 + 45 * t.length); }
  function pick(k, list) { let i; do { i = Math.floor(Math.random() * list.length); } while (list.length > 1 && i === said[k]); said[k] = i; return list[i]; }
  let ac = null;
  function chord() {        // the reed organ: three wheezy notes with a slow swell
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const t = ac.currentTime;
      pick('chord', [[174.6, 220, 261.6], [146.8, 174.6, 220], [130.8, 196, 246.9], [164.8, 196, 246.9]]).forEach((f, i) => [-3, 4].forEach(ct => {
        const o = ac.createOscillator(), l = ac.createBiquadFilter(), g = ac.createGain(); o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = ct; l.type = 'lowpass'; l.frequency.value = 900;
        g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.022, t + 0.25 + i * 0.04); g.gain.setValueAtTime(0.022, t + 1.3); g.gain.linearRampToValueAtTime(0.0001, t + 2.1);
        o.connect(l); l.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + 2.2); })); } catch (e) {}
  }
  const lamp = (s, lit, out) => () => { set(s, !on[s]); say(on[s] ? lit : out); };
  const SAY = {
    parlordoor: ['The door to the hall', () => { const a = document.querySelector('a[data-out]'); if (!a) { say('The door to the hall. In the finished house it opens.'); return; } $('pb-dark').classList.add('on'); setTimeout(() => a.click(), calm ? 0 : 350); }],
    fire: ['The fire', () => { if (woke) { say('There. It only wanted company.'); return; } if (!on.fire) set('fire', true); else set('fire', false);
      say(on.fire ? pick('fire', ['There. Apple wood. It smells of somebody else’s orchard.', 'Lit. Mind your skirts, or your trouser cuffs, or whatever you’ve come in.']) : 'Banked. It will keep till I want it.'); }],
    organ: ['The parlor organ', ['A parlor organ. You pump with your feet and pray with your hands, and it wheezes either way.', 'Eleven stops. Vox Humana is the one that sounds like someone crying in the next room.', 'My aunt played hymns on it for the dead. They asked for livelier tunes. She obliged.', 'The piano is in the music room. This is for Sundays, and for calling things up.'], chord],
    stool: ['The organ stool', ['It creaks on the left. Sit on the right, or commit to the creak.']],
    chinacase: ['The china cabinet', ['The good china. It was my grandmother’s, and it has outlived everyone who was told not to touch it.', 'Count the cups if you like. I do, after company.']],
    settee: ['The settee', ['Callers get twenty minutes and one cup. Friends get the settee and whatever’s in the decanter.', 'Horsehair, under the velvet. It keeps callers from settling in.']],
    chair: ['The caller’s chair', ['That one is for people I haven’t made up my mind about.']],
    teatable: ['The tea table', ['It’s only tea. I’d tell you if it weren’t. Probably afterwards.', 'Two cups. I was expecting somebody. You’ll do.']],
    decanter: ['The decanter', ['Sherry. The other decanter is in the laboratory, and that one isn’t.', 'For guests, and for me when I’ve had guests.']],
    picture_flight: ['Goya’s Witches’ Flight', ['The man under the sheet thinks if he can’t see them, they can’t see him.'], null, 'Francisco Goya, Witches’ Flight, 1798'],
    picture_isle: ['Böcklin’s Isle of the Dead', ['He painted it five times. I like to think he was trying to get it right for someone.'], null, 'Arnold Böcklin, Isle of the Dead, 1880'],
    picture_nightmare: ['Fuseli’s Nightmare', ['I sleep on my back on purpose. Let him try.'], null, 'Henry Fuseli, The Nightmare, 1781'],
    mirror: ['The overmantel mirror', ['The overmantel glass. It makes the room twice the size and the fire twice as warm.', 'You’re in it. Good. Not everyone is.', 'My aunt covered it on certain nights. I’ve never found out which ones.']],
    clock: ['The mantel clock', ['Nine minutes past ten. It has been for years, and twice a day it’s quite right.', 'It stopped. Nobody died. I checked.']],
    vase: ['The blue vases', ['A pair. One of them holds matches. The other one holds somebody’s uncle.']],
    wingchair: ['A wing chair', ['The wings keep the draught off your neck. They also keep you from seeing who’s come in.', 'Sit. The springs only complain for the first minute.']],
    footstool: ['The footstool', ['Vesalius considers that his. Put your feet on it and see how you get on.']],
    window: ['The street window', ['The street. They look in, I look out. I’m told it’s the neighbours who complain.', 'North light. Kind to paintings, and to me.']],
    curtain: ['The curtains', ['Velvet. It holds the warm in, and the daylight out, when I ask it to.']],
    gasolier: ['The gasolier', lamp('gas', 'Three globes, one tap. Don’t blow them out. People have, and that was that for them.', 'Out. Give your eyes a minute. The fire does most of the work.')],
    lamp: ['The oil lamp', lamp('lamp', 'Lit. Whale oil, once. It’s kerosene now, and smells of progress.', 'Out. The wick will smoke a little. So would you.')],
    sconce: ['The gas brackets', lamp('sconce', 'Both at once. They’re on the one pipe.', 'Down they go. The organ prefers the dark.')]
  };
  const boxes = Object.entries(info.taps).map(([k, b]) => ({ k, id: SAY[k] ? k : k.replace(/\d+$/, ''), box: new THREE.Box3(new THREE.Vector3(b[0], b[4], -b[3]), new THREE.Vector3(b[1], b[5], -b[2])) }));
  let woke = false;
  function use(id) { woke = false; const [, what, also, title] = SAY[id]; if (typeof what === 'function') what(); else { if (also) also(); say(pick(id, what), title); } }
  const ray = new THREE.Raycaster(), nd = new THREE.Vector2(), hit = new THREE.Vector3(), FLOOR = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  function under(x, y) {      // the nearest thing under a finger, or null
    place(); camera.updateMatrixWorld(); nd.set(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2); ray.setFromCamera(nd, camera); let best = null, bd = 1e9;
    boxes.forEach(o => { if (o.box.containsPoint(camera.position)) return; const h = ray.ray.intersectBox(o.box, hit); if (h) { const d = h.distanceTo(camera.position); if (d < bd) { bd = d; best = o; } } }); return best;
  }
  function tap(x, y) {
    const o = under(x, y); if (o) { if (o.id === 'fire' && justWoke) { woke = true; SAY.fire[1](); woke = false; } else use(o.id); return; }
    if (ray.ray.intersectPlane(FLOOR, hit) && Math.abs(hit.x) < RX && Math.abs(hit.z) < RZ) goTo(hit.x, hit.z);
  }
  { const seen = {}; boxes.forEach(o => { if (seen[o.id]) return; seen[o.id] = 1; const b = document.createElement('button'); b.type = 'button'; b.textContent = SAY[o.id][0];
      b.addEventListener('focus', () => { touched(); face(o.box.getCenter(new THREE.Vector3())); }); b.addEventListener('click', () => { touched(); use(o.id); }); $('pb-list').append(b); }); }

  /* ---------- numbers: what the room weighs, and how fast this device draws it ---------- */
  let testing = false;
  function chip() { try { const g = renderer.getContext(), x = g.getExtension('WEBGL_debug_renderer_info'); return String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER)).slice(0, 60) + ', ' + g.getParameter(g.MAX_TEXTURE_IMAGE_UNITS) + ' pictures at once'; } catch (e) { return ''; } }
  $('pb-nb').addEventListener('click', () => {
    const el = $('pb-num'), show = !el.classList.contains('on'); el.classList.toggle('on', show); $('pb-nb').setAttribute('aria-pressed', show ? 'true' : 'false');
    if (!show || testing) return; testing = true; touched(); el.textContent = 'measuring…';
    let n = 0; const t0 = performance.now(); const y0 = yaw;
    (function spin(now) {                                             // two seconds of drawing flat out, the view swinging a little
      yaw = y0 + 0.25 * Math.sin((now - t0) / 320); place(); renderer.render(scene, camera); n++;
      if (now - t0 < 2000) requestAnimationFrame(spin);
      else { yaw = y0; testing = false; const i = renderer.info;
        el.style.bottom = document.querySelector('.pb-bot').offsetHeight + 6 + 'px'; el.textContent = Math.round(n / ((now - t0) / 1000)) + ' frames a second\n' + Math.round(tris / 1000) + ' thousand triangles, ' + i.render.calls + ' draws\n' +
          renderer.domElement.width + ' × ' + renderer.domElement.height + ' pixels\nlight: ' + seen.join(', ') + '\nflames: ' + (flameSaw.join(', then ') || 'none') + '\n' + chip(); draw(); }
    })(t0);
  });

  // the hour and the weather: looked at once a minute while the page is in view, and whenever the weather report comes in
  function hour(first) { const was = day.level; daylight(); if (first || Math.abs(day.level - was) > 0.004) { shine(); eye(first === true ? true : undefined); draw(); } }
  if (window.PecSky) window.PecSky.wx(c => { wxNow = c; hour(true); });
  setInterval(() => { if (!document.hidden) hour(); }, 60000);
  lens(); place(); flames.forEach(m => { m.visible = true; }); daylight(); shine(); check(); if (way) shine(); flameCheck(); eye(true); run(); draw();
  $('pb-wait').remove();
  window.__pb = { seen, flameSaw, flames, painted: () => { if (flameWay === 'drawn') { paintedFlames(); draw(); } }, way: () => way, look: lookAt, on, set, go, bank, shine, draw, tap, under, boxes, SAY, use, straighten, grid, goTo, walking: () => !!walk, state: () => ({ on: { ...on }, banked, at: [+pos.x.toFixed(2), +pos.z.toFixed(2)], yaw, frames, running: !!timer, tris, day: { level: +day.level.toFixed(3), alt: +day.alt.toFixed(1), cloud: day.cloud }, panels: panels.map(p => p.el.style.visibility) }), stand: (x, y, z, yw, p) => { pos.set(x, z, -y); yaw = yw; pitch = p; draw(); }, view: (y, p) => { yaw = y; pitch = p; draw(); }, renderer, scene, camera };
}

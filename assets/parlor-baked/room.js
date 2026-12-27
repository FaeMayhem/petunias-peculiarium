/* The front parlor with baked light: a test corner (27 Dec 2026).
   Marie, after a post on making browser 3D look like a real place: "I want the realistic version."
   The room was built and lit in Blender (tools/parlor_bake.py). Cycles worked out how the light really falls, and that
   light is painted onto the surfaces as pictures. This page has no lamps of its own. It adds up three baked lights
   (the gasolier, the fire, the oil lamp), each of which can be switched, and works out only three things live: the
   flames, the mirror, and the shine on polished wood, brass and marble (taken from a small all-round picture of the room
   itself, made again whenever a light changes).
   Nothing runs when nobody is here: the page draws only when the view moves or the fire flickers (20 times a second, and
   only while the page is in view); after three minutes untouched the fire banks itself and the drawing stops. */
import * as THREE from '../vendor/three/three.module.min.js';
import { GLTFLoader } from '../vendor/three/GLTFLoader.js';
import { Reflector } from '../vendor/three/Reflector.js';
import { MeshoptDecoder } from '../vendor/three/meshopt_decoder.module.js';

const $ = id => document.getElementById(id);
const D = 'assets/parlor-baked/', V = '?v=2', SRC = ['gas', 'fire', 'lamp'];
let curator = false; try { curator = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
if (!curator) {
  $('pb-wait').innerHTML = 'This room isn’t ready for company.<br><a href="index.html">Back to the house</a>';
} else main().catch(e => { $('pb-wait').textContent = 'The room wouldn’t open. ' + String(e && e.message || e).slice(0, 160); });

async function main() {
  const q = new URLSearchParams(location.search), coarse = matchMedia('(pointer: coarse)').matches;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, still = q.get('still') === '1', IDLE_MS = +q.get('idle') || 180000;
  const stage = $('pb-stage');
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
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
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#050403');
  const camera = new THREE.PerspectiveCamera(52, innerWidth / innerHeight, 0.05, 30);

  const tex = (f, srgb) => new THREE.TextureLoader().loadAsync(D + f + V).then(t => {
    t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.channel = 0;
    if (srgb) t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; });
  const GR = ['shell', 'things'];
  const [info, gltf, ...maps] = await Promise.all([
    fetch(D + 'room.json' + V).then(r => r.json()), new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(D + 'room.glb' + V),
    ...GR.flatMap(g => [tex('alb-' + g + '.webp', true), ...SRC.map(s => tex('lm-' + g + '-' + s + '.webp', false))])]);
  const Y = p => new THREE.Vector3(p[0], p[2], -p[1]);                       // Blender's axes to the page's
  const T = {}; GR.forEach((g, i) => { T[g] = { alb: maps[i * 4], lm: maps.slice(i * 4 + 1, i * 4 + 4), w: { value: new THREE.Vector3() } }; });

  /* ---------- the lights: how much of each baked light is added in ---------- */
  const on = { gas: true, fire: true, lamp: true }; let flick = 1, banked = false;
  const level = s => !on[s] ? 0 : s === 'fire' ? (banked ? 0.2 : flick) : 1;
  const glowMats = [];
  function weights() {
    GR.forEach(g => T[g].w.value.set(...SRC.map(s => level(s) * info.tops[g][s])));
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
  const LN = Object.keys(info.lights).sort(), NL = LN.length;
  const lampP = LN.map(n => { const l = info.lights[n], v = Y(l.at); return new THREE.Vector4(v.x, v.y, v.z, l.watts); });
  const lampC = LN.map(n => { const l = info.lights[n]; return new THREE.Vector4(l.col[0], l.col[1], l.col[2], SRC.indexOf(n.slice(2).replace(/\d+$/, ''))); });
  const lampR = LN.map(n => info.lights[n].r);
  const chunk = C.replace(A, `vec3 pbA = texture2D( lightMap, vLightMapUv ).rgb, pbB = texture2D( pbLmB, vLightMapUv ).rgb, pbC = texture2D( pbLmC, vLightMapUv ).rgb;
      pbA *= pbA * pbA * pbW.x; pbB *= pbB * pbB * pbW.y; pbC *= pbC * pbC * pbW.z;
      vec3 pbIrr = pbA + pbB + pbC;
      float pbSO = clamp( dot( pbIrr, vec3( 0.3, 0.6, 0.1 ) ) / ${(+q.get('so') || 0.14).toFixed(3)}, 0.0, 1.0 );
      vec3 pbGot = vec3( dot( pbA, vec3( 0.3, 0.6, 0.1 ) ), dot( pbB, vec3( 0.3, 0.6, 0.1 ) ), dot( pbC, vec3( 0.3, 0.6, 0.1 ) ) ), pbDue = vec3( 1e-5 );
      vec3 pbL[ ${NL} ]; float pbE[ ${NL} ];
      for ( int i = 0; i < ${NL}; i ++ ) {
        vec3 lv = ( viewMatrix * vec4( pbLp[ i ].xyz, 1.0 ) ).xyz - geometryPosition; float d2 = max( dot( lv, lv ), 0.01 );
        pbL[ i ] = lv * inversesqrt( d2 ); pbE[ i ] = pbLp[ i ].w / ( 4.0 * PI * d2 ) * saturate( dot( geometryNormal, pbL[ i ] ) );
        pbDue[ int( pbLc[ i ].w ) ] += pbE[ i ] / PI * dot( pbLc[ i ].rgb, vec3( 0.3, 0.6, 0.1 ) );
      }
      vec3 pbVis = clamp( pbGot / pbDue, 0.0, 1.0 ); pbVis *= pbVis;
      for ( int i = 0; i < ${NL}; i ++ ) {
        vec3 e = pbLc[ i ].rgb * pbE[ i ] * pbVis[ int( pbLc[ i ].w ) ] * pbShine;
        PhysicalMaterial pm = material; pm.roughness = clamp( material.roughness + pbLr[ i ] * 0.6 * inversesqrt( max( dot( ( viewMatrix * vec4( pbLp[ i ].xyz, 1.0 ) ).xyz - geometryPosition, ( viewMatrix * vec4( pbLp[ i ].xyz, 1.0 ) ).xyz - geometryPosition ), 0.01 ) ), 0.04, 1.0 );
        reflectedLight.directSpecular += e * BRDF_GGX( pbL[ i ], geometryViewDir, geometryNormal, pm );
        #ifdef USE_CLEARCOAT
          clearcoatSpecularDirect += pbLc[ i ].rgb * pbLp[ i ].w / ( 4.0 * PI ) * pbVis[ int( pbLc[ i ].w ) ] * pbShine * saturate( dot( geometryClearcoatNormal, pbL[ i ] ) )
            / max( dot( ( viewMatrix * vec4( pbLp[ i ].xyz, 1.0 ) ).xyz - geometryPosition, ( viewMatrix * vec4( pbLp[ i ].xyz, 1.0 ) ).xyz - geometryPosition ), 0.01 )
            * BRDF_GGX_Clearcoat( pbL[ i ], geometryViewDir, geometryClearcoatNormal, pm );
        #endif
      }
      #ifdef USE_SHEEN
        reflectedLight.indirectDiffuse += pbIrr * material.sheenColor * pow( 1.0 - saturate( dot( geometryNormal, geometryViewDir ) ), 2.5 ) * ${(+q.get('rim') || 1.2).toFixed(2)};   // the nap catching light edge-on
      #endif
      vec4 lightMapTexel = vec4( pbIrr * PI, 1.0 );`)
    .replace(B, '').replace(R1, R1.replace(';', ' * pbSO;')).replace(R2, R2.replace(';', ' * pbSO;'));
  const shineU = { value: q.get('shine') === null ? 1 : +q.get('shine') };
  const made = {};
  function material(name, g) {
    const key = g + '|' + name; if (made[key]) return made[key];
    const d = info.mats[name] || { rough: 0.6, metal: 0, coat: 0 }, coat = d.coat >= 0.4 && !q.get('nocoat'), nap = d.sheen >= 0.25 && !q.get('nonap');
    const m = new (coat || nap ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial)({ map: T[g].alb, lightMap: T[g].lm[0], roughness: d.rough, metalness: d.metal });
    if (coat) { m.clearcoat = d.coat * 0.6; m.clearcoatRoughness = 0.16; }
    if (nap) { m.sheen = d.sheen * (+q.get('nap') || 0.8); m.sheenRoughness = 0.5; m.sheenColor = new THREE.Color(1, 1, 1); }   // the nap of velvet and flock paper: a soft light at the edges
    if (name.includes('glass')) { m.transparent = true; m.opacity = 0.35; }
    m.onBeforeCompile = sh => {
      sh.uniforms.pbLmB = { value: T[g].lm[1] }; sh.uniforms.pbLmC = { value: T[g].lm[2] }; sh.uniforms.pbW = T[g].w;
      sh.uniforms.pbLp = { value: lampP }; sh.uniforms.pbLc = { value: lampC }; sh.uniforms.pbLr = { value: lampR }; sh.uniforms.pbShine = shineU;
      sh.fragmentShader = sh.fragmentShader.replace('#include <lightmap_pars_fragment>', `#include <lightmap_pars_fragment>\nuniform sampler2D pbLmB, pbLmC; uniform vec3 pbW; uniform vec4 pbLp[ ${NL} ]; uniform vec4 pbLc[ ${NL} ]; uniform float pbLr[ ${NL} ]; uniform float pbShine;`)
        .replace('#include <lights_fragment_maps>', chunk);
    };
    m.customProgramCacheKey = () => 'pb' + (coat ? 'c' : nap ? 'n' : 's');
    return (made[key] = m);
  }
  const room = gltf.scene; scene.add(room); room.updateMatrixWorld(true); let mirrorSrc = null, tris = 0;
  room.traverse(o => {
    if (!o.isMesh) return;
    let g = null; for (let n = o; n && !g; n = n.parent) { const k = (n.name || '').split(/[_.]/)[0]; if (k === 'shell' || k === 'things' || k === 'glows' || k === 'mirror') g = k; }   // packing nests the meshes a level down
    tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
    if (g === 'mirror') { mirrorSrc = o; return; }
    if (g === 'glows') {
      const d = info.mats[o.material.name] || {}; const m = new THREE.MeshBasicMaterial(); m.userData = { glow: d.glow || 'gas', emit: d.emit || [1, 0.8, 0.5, 2] }; glowMats.push(m); o.material = m; return; }
    o.material = material(o.material.name, g || 'things');
  });

  /* ---------- the overmantel mirror: a true reflection, drawn afresh with each frame ---------- */
  let mirror = null;
  if (mirrorSrc) {
    mirrorSrc.geometry.computeBoundingBox(); const bb = mirrorSrc.geometry.boundingBox.clone().applyMatrix4(mirrorSrc.matrixWorld), sz = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
    mirrorSrc.visible = false; const px = coarse ? 512 : 1024;
    mirror = new Reflector(new THREE.PlaneGeometry(sz.x, sz.y), { textureWidth: px, textureHeight: Math.round(px * sz.y / sz.x), color: 0x8a8a8a, multisample: 4 });
    mirror.position.set(c.x, c.y, bb.max.z + 0.001); scene.add(mirror);
  }

  /* ---------- the fire: three sheets of flame, each drawn afresh from moving noise (the same flame as the live parlor's) ---------- */
  const fp = Y(info.lights.L_fire.at);
  const flameSrc = {
    transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false,   // laid over the bricks, not added to them: added light vanished against the bright firebox (Marie, 27 Dec: "it needs more visible flame")
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `precision mediump float; varying vec2 vUv; uniform float t; uniform float seed; uniform float lit;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y); }
      float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++){ s += a * n(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
      void main(){
        float x = (vUv.x - 0.5) * 2.0, y = vUv.y;
        float sway = (fbm(vec2(y * 1.5 + seed, t * 0.7)) - 0.5) * 0.55 * y;
        float q = fbm(vec2((x + sway) * 2.2 + seed * 3.0, y * 2.6 - t * 1.9));
        float q2 = fbm(vec2((x + sway) * 5.0 - seed, y * 5.0 - t * 3.1));
        float shape = 1.0 - abs(x + sway) * 1.25;
        float ht = shape * (0.5 + 0.8 * q) - y * (1.05 - 0.3 * q2);
        float f = smoothstep(0.0, 0.3, ht) * lit;
        vec3 c = mix(vec3(0.8, 0.1, 0.02), vec3(1.0, 0.42, 0.05), smoothstep(0.0, 0.35, ht));
        c = mix(c, vec3(1.0, 0.8, 0.32), smoothstep(0.25, 0.7, ht));
        c = mix(c, vec3(1.0, 0.96, 0.78), smoothstep(0.65, 1.0, ht) * (1.0 - y));
        c = mix(c, vec3(0.3, 0.4, 1.0), smoothstep(0.1, 0.0, y) * 0.3);
        float a = f * smoothstep(0.0, 0.05, y) * (0.78 + 0.22 * q2);
        gl_FragColor = vec4(c * 1.12, a);
      }` };
  const flames = q.get('flames') === '0' ? [] : [[0, 0.66, 0.6, 0], [-0.14, 0.5, 0.5, 0.5], [0.15, 0.48, 0.46, -0.6], [0.02, 0.4, 0.4, 1.3]].map(([x, w, hgt, ry], i) => {
    const g = new THREE.PlaneGeometry(w, hgt); g.translate(0, hgt / 2, 0);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ ...flameSrc, uniforms: { t: { value: i * 3.7 }, seed: { value: i * 1.9 + 0.3 }, lit: { value: 1 } } }));
    m.position.set(fp.x + x, 0.19, fp.z - 0.09 + i * 0.014); m.rotation.y = ry; m.renderOrder = 5; scene.add(m); return m; });

  /* ---------- the shine: an all-round picture of the room as it is lit now, for polished things to reflect ---------- */
  const cubeRT = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType }), cube = new THREE.CubeCamera(0.1, 20, cubeRT);
  cube.position.set(0, 1.35, -0.7); const pm = new THREE.PMREMGenerator(renderer); let envRT = null;
  function shine() {
    weights(); if (mirror) mirror.visible = false;
    cube.update(renderer, scene); const next = pm.fromCubemap(cubeRT.texture);
    Object.values(made).forEach(m => { m.envMap = next.texture; m.envMapIntensity = +q.get('env') || 1; m.needsUpdate = !envRT; });
    if (envRT) envRT.dispose(); envRT = next; if (mirror) mirror.visible = true;
  }

  /* ---------- where you stand and where you look ---------- */
  const stops = [info.stand, [0, -0.35, 1.5], [0, 0.75, 1.42]].map(Y); let stop = 0; const pos = stops[0].clone();
  const look0 = Y(info.look).sub(stops[0]); let yaw = Math.atan2(-look0.x, -look0.z), pitch = Math.atan2(look0.y, Math.hypot(look0.x, look0.z)), zoom = 1;
  function lens() {
    const a = innerWidth / innerHeight; camera.aspect = a;
    const base = a >= 1.2 ? info.fov : Math.min(70, 2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(30)) / a)));
    camera.fov = base / zoom; camera.updateProjectionMatrix();
  }
  function place() { camera.position.copy(pos); camera.rotation.set(pitch, yaw, 0, 'YXZ'); }
  let dirty = true, raf = 0, last = performance.now(), frames = 0;
  const draw = () => { dirty = true; if (!raf) raf = requestAnimationFrame(frame); };
  function frame(now) {
    raf = 0; if (!dirty) return; dirty = false; place(); renderer.render(scene, camera); frames++;
    if (moving) step(now);
  }
  let moving = null;
  function step(now) {
    const k = Math.min(1, (now - moving.t0) / 700), e = k * k * (3 - 2 * k); pos.lerpVectors(moving.a, moving.b, e);
    if (k >= 1) moving = null; draw();
  }
  function go(d) {
    const n = Math.max(0, Math.min(stops.length - 1, stop + d)); if (n === stop) return; stop = n;
    $('pb-back').disabled = stop === 0; $('pb-fwd').disabled = stop === stops.length - 1;
    if (calm) { pos.copy(stops[stop]); draw(); } else { moving = { a: pos.clone(), b: stops[stop], t0: performance.now() }; draw(); }
  }

  /* ---------- the fire's own clock: it flickers while someone is here, and banks itself when nobody is ---------- */
  let clock = 0, timer = 0, idleAt = performance.now() + IDLE_MS;
  function tick() {
    if (document.hidden || !on.fire || banked) return;
    if (performance.now() > idleAt) { bank(true); return; }
    clock += 0.05; flames.forEach(m => { m.material.uniforms.t.value += 0.05; });
    flick = 0.86 + 0.1 * Math.sin(clock * 11.3) * Math.sin(clock * 3.1) + 0.06 * Math.sin(clock * 23.7); weights(); draw();
  }
  function run() { clearInterval(timer); timer = 0; if (!calm && !still && on.fire && !banked) timer = setInterval(tick, 50); }
  function bank(b) { banked = b; flames.forEach(m => { m.visible = on.fire && !banked; }); flick = 1; shine(); eye(); run(); draw(); }
  function touched() { idleAt = performance.now() + IDLE_MS; if (banked) bank(false); }
  // the eye opens up when the room goes dim: with the gasolier out, the picture is exposed for the firelight or the lamp instead
  const EXPO = renderer.toneMappingExposure; let eyeTo = EXPO, eyeRaf = 0;
  function eye(now) {
    const budget = (on.gas ? 1 : 0) + (on.fire ? (banked ? 0.06 : 0.22) : 0) + (on.lamp ? 0.14 : 0);
    eyeTo = EXPO * Math.min(3.4, Math.max(1, Math.pow(Math.max(budget, 0.02), -0.62)));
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
  $('pb-fwd').addEventListener('click', () => { touched(); go(1); }); $('pb-back').addEventListener('click', () => { touched(); go(-1); });
  addEventListener('keydown', e => { if (e.key === 'ArrowUp') { touched(); go(1); } else if (e.key === 'ArrowDown') { touched(); go(-1); }
    else if (e.key === 'ArrowLeft') { touched(); yaw += 0.12; draw(); } else if (e.key === 'ArrowRight') { touched(); yaw -= 0.12; draw(); } });

  /* ---------- looking round: drag, and pinch or scroll to look closer ---------- */
  const pts = new Map(); let pinch = 0;
  stage.addEventListener('pointerdown', e => { touched(); stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); pinch = 0; stage.style.cursor = 'grabbing'; });
  stage.addEventListener('pointermove', e => {
    const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 1) { const k = THREE.MathUtils.degToRad(camera.fov) / innerHeight; yaw += dx * k; pitch = Math.max(-1.1, Math.min(1.1, pitch + dy * k)); draw(); }
    else if (pts.size === 2) { const [a, b] = [...pts.values()], dist = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) { zoom = Math.max(1, Math.min(3, zoom * dist / pinch)); lens(); draw(); } pinch = dist; }
  });
  const up = e => { pts.delete(e.pointerId); pinch = 0; stage.style.cursor = 'grab'; };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
  stage.addEventListener('wheel', e => { e.preventDefault(); touched(); zoom = Math.max(1, Math.min(3, zoom * Math.exp(-e.deltaY * 0.0012))); lens(); draw(); }, { passive: false });
  addEventListener('resize', () => { renderer.setSize(innerWidth, innerHeight); lens(); draw(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { touched(); draw(); } });

  /* ---------- numbers: what the room weighs, and how fast this device draws it ---------- */
  let testing = false;
  $('pb-nb').addEventListener('click', () => {
    const el = $('pb-num'), show = !el.classList.contains('on'); el.classList.toggle('on', show); $('pb-nb').setAttribute('aria-pressed', show ? 'true' : 'false');
    if (!show || testing) return; testing = true; touched(); el.textContent = 'measuring…';
    let n = 0; const t0 = performance.now(); const y0 = yaw;
    (function spin(now) {                                             // two seconds of drawing flat out, the view swinging a little
      yaw = y0 + 0.25 * Math.sin((now - t0) / 320); place(); renderer.render(scene, camera); n++;
      if (now - t0 < 2000) requestAnimationFrame(spin);
      else { yaw = y0; testing = false; const i = renderer.info;
        el.textContent = Math.round(n / ((now - t0) / 1000)) + ' frames a second\n' + Math.round(tris / 1000) + ' thousand triangles, ' + i.render.calls + ' draws\n' +
          renderer.domElement.width + ' × ' + renderer.domElement.height + ' pixels'; draw(); }
    })(t0);
  });

  lens(); place(); flames.forEach(m => { m.visible = true; }); shine(); run(); draw();
  $('pb-wait').remove();
  window.__pb = { on, set, go, bank, shine, draw, state: () => ({ on: { ...on }, banked, stop, frames, running: !!timer, tris }), view: (y, p) => { yaw = y; pitch = p; draw(); }, renderer, scene, camera };
}

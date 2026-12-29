/* Bell ropes (24 Dec 2026): a hemp rope down through the ceiling, the woollen grip it's caught by (the sally), and a tail that lies on the floor
   when there's nothing holding it up. ropes(THREE, [{ x, z, b, color }], { rest, rise, ceil, tail }) gives { group, set(i, h), glow(i, a) }. */
export const COLOURS = [0xf2cf4a, 0xeda22f, 0xe0702a, 0xc93f2b, 0xa92a45, 0x8a2c6a, 0x643a8c, 0x3f4da0, 0x2b6fa8, 0x23898c, 0x2f7a4c, 0x25323f];
export function ropes(THREE, list, { rest = 1.35, rise = 1.43, ceil = 3.4, tail = 1.8 } = {}) {
  const group = new THREE.Group(), n = list.length, SL = .8, SH = 11, d = new THREE.Object3D(), col = new THREE.Color();
  const strand = document.createElement('canvas'); strand.width = 32; strand.height = 64; { const g = strand.getContext('2d'); g.fillStyle = '#c9b288'; g.fillRect(0, 0, 32, 64); g.lineWidth = 5; for (let i = -2; i < 6; i++) { g.strokeStyle = i % 2 ? 'rgba(80,55,25,.6)' : 'rgba(255,240,205,.5)'; g.beginPath(); g.moveTo(-4, i * 16); g.lineTo(36, i * 16 + 32); g.stroke(); } }
  const tx = new THREE.CanvasTexture(strand); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.colorSpace = THREE.SRGBColorSpace; const hemp = new THREE.MeshStandardMaterial({ map: tx, roughness: .95 });
  // the grip: a core, and shells of cut wool over it
  const pr = []; for (let i = 0; i <= 22; i++) { const t = i / 22; pr.push(new THREE.Vector2(.0085 + .0125 * Math.pow(Math.min(1, Math.min(t, 1 - t) * 9), .6), (t - .5) * SL)); }
  const lathe = new THREE.LatheGeometry(pr, 18), core = new THREE.InstancedMesh(lathe, new THREE.MeshStandardMaterial({ roughness: 1 }), n), wool = new THREE.InstancedMesh(lathe.clone(), null, n * SH);
  const sh = new Float32Array(n * SH), gl = new Float32Array(n * SH); for (let i = 0; i < n; i++) { col.set(list[i].color); core.setColorAt(i, col.clone().multiplyScalar(.6)); for (let s = 0; s < SH; s++) { sh[i * SH + s] = (s + 1) / SH; wool.setColorAt(i * SH + s, col); } }
  wool.geometry.setAttribute('aS', new THREE.InstancedBufferAttribute(sh, 1)); wool.geometry.setAttribute('aG', new THREE.InstancedBufferAttribute(gl, 1));
  const wm = new THREE.MeshStandardMaterial({ roughness: 1, side: THREE.DoubleSide }); wm.defines = { USE_UV: '' }; wm.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aS,aG;varying float vS,vG;varying vec2 vQ;').replace('#include <begin_vertex>', 'vec3 transformed=position+normal*aS*.013;transformed.y-=aS*aS*.006;vS=aS;vG=aG;vQ=uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vS,vG;varying vec2 vQ;float hs(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5453);}')
      .replace('#include <color_fragment>', `#include <color_fragment>
      vec2 g=vec2(vQ.x*52.,vQ.y*230.);vec2 c=floor(g),q=fract(g)-.5;float r=hs(c);if(vS>.12&&(r*1.05<vS||length(q)>.62-.34*vS))discard;
      float st=abs(fract(vQ.y*4.5+vQ.x)-.5)*2.;diffuseColor.rgb=mix(vec3(.86,.79,.64),diffuseColor.rgb,smoothstep(.36,.42,st));diffuseColor.rgb*=.38+.72*vS;diffuseColor.rgb*=.85+.3*r;`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=diffuseColor.rgb*vG;'); };
  wool.material = wm; core.castShadow = true; wool.frustumCulled = core.frustumCulled = false; group.add(core, wool);
  // the rope above it
  const um = new THREE.MeshStandardMaterial({ map: tx, roughness: .95 }); um.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv.y*=length(instanceMatrix[1].xyz)*14.;'); };
  const up = new THREE.InstancedMesh(new THREE.CylinderGeometry(.0085, .0085, 1, 8), um, n); up.castShadow = true; up.frustumCulled = false; group.add(up);
  // and the tail below it
  const RN = 34, SD = 6, pos = new Float32Array(n * RN * SD * 3), nor = new Float32Array(n * RN * SD * 3), uv = [], idx = []; for (let i = 0; i < n; i++) for (let r = 0; r < RN; r++) for (let s = 0; s < SD; s++) { uv.push(s / SD, r / RN * tail * 14); if (r < RN - 1) { const a = (i * RN + r) * SD, b = a + SD, u = (s + 1) % SD; idx.push(a + s, a + u, b + s, a + u, b + u, b + s); } }
  const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); tg.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); tg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); tg.setIndex(idx); hemp.side = THREE.DoubleSide; const tm = new THREE.Mesh(tg, hemp); tm.castShadow = tm.receiveShadow = true; tm.frustumCulled = false; group.add(tm);
  const BR = .07, CR = .13, P = new THREE.Vector3(), Q = new THREE.Vector3(), T = new THREE.Vector3(), A = new THREE.Vector3(), B = new THREE.Vector3();
  function at(o, a0, top, s, out) { const drop = top - .012, bend = drop - BR; let f = 0, y; if (s < bend) y = top - s; else { const a = (s - bend) / BR; if (a < Math.PI / 2) { y = .012 + BR - BR * Math.sin(a); f = BR * (1 - Math.cos(a)); } else { f = BR + s - bend - BR * Math.PI / 2; y = .012 + .012 * Math.min(1, f / .8); } }
    const w = f / CR, k = CR * (1 - .1 * w / 6.3), x = k * Math.sin(w), z = k * (1 - Math.cos(w)); return out.set(o.x + x * Math.cos(a0) - z * Math.sin(a0), y, o.z + x * Math.sin(a0) + z * Math.cos(a0)); }
  function set(i, h) { const o = list[i], y = rest + rise * h, top = y + SL / 2, bot = y - SL / 2; d.rotation.set(0, o.b * 1.7, 0); d.position.set(o.x, y, o.z); d.scale.set(1, 1, 1); d.updateMatrix(); core.setMatrixAt(i, d.matrix); for (let s = 0; s < SH; s++) wool.setMatrixAt(i * SH + s, d.matrix);
    const hi = Math.max(.01, ceil - top); d.position.y = top + hi / 2 - .01; d.scale.y = hi + .02; d.updateMatrix(); up.setMatrixAt(i, d.matrix);
    const a0 = o.b * 2.4; for (let r = 0; r < RN; r++) { const s = tail * r / (RN - 1); at(o, a0, bot + .02, s, P); at(o, a0, bot + .02, s + .004, Q); T.subVectors(Q, P).normalize(); A.set(Math.cos(a0 + 1), 0, Math.sin(a0 + 1)); if (Math.abs(T.y) < .5) A.set(0, 1, 0); A.addScaledVector(T, -A.dot(T)).normalize(); B.crossVectors(T, A);
      for (let q = 0; q < SD; q++) { const c = Math.cos(q / SD * 6.2832), e = Math.sin(q / SD * 6.2832), v = ((i * RN + r) * SD + q) * 3; for (let k = 0; k < 3; k++) { const N = A.getComponent(k) * c + B.getComponent(k) * e; nor[v + k] = N; pos[v + k] = P.getComponent(k) + N * .0085; } } }
    core.instanceMatrix.needsUpdate = wool.instanceMatrix.needsUpdate = up.instanceMatrix.needsUpdate = tg.attributes.position.needsUpdate = tg.attributes.normal.needsUpdate = true; }
  const glow = (i, a) => { for (let s = 0; s < SH; s++) gl[i * SH + s] = a; wool.geometry.attributes.aG.needsUpdate = true; };
  list.forEach((o, i) => set(i, 0)); for (const m of [core, wool, up, tm]) m.raycast = () => {}; return { group, set, glow };
}

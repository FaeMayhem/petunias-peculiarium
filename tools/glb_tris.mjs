/* The triangles of one or more materials in a finished 3D room, for painting its colour map again without Blender (31 Dec 2026, tools/papers.py).
     node tools/glb_tris.mjs <room> <out.json> <mesh> <material> [material ...]
   mesh is shell or things. Writes room metres (x, y, z with z up) and the place on the map (0 to 1, from the top). '*' for every material, to know what else is on the map. */
import fs from 'fs'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), V = path.join(ROOT, 'assets/vendor/three');
const [room, out, mesh, ...want] = process.argv.slice(2);
globalThis.self = globalThis; globalThis.ProgressEvent = globalThis.ProgressEvent || class {};
// the vendored loader imports 'three' by name: hand it copies that point at the vendored file
const tmp = fs.mkdtempSync(path.join(process.env.TMPDIR || '/tmp', 'tris-')); fs.copyFileSync(path.join(V, 'three.module.min.js'), path.join(tmp, 'three.mjs'));
for (const f of fs.readdirSync(V)) if (f.startsWith('three.') && f !== 'three.module.min.js') fs.copyFileSync(path.join(V, f), path.join(tmp, f));
for (const f of ['GLTFLoader.js', 'BufferGeometryUtils.js', 'meshopt_decoder.module.js']) fs.writeFileSync(path.join(tmp, f.replace(/\.js$/, '.mjs')), fs.readFileSync(path.join(V, f), 'utf8').replace(/from\s*['"][^'"]*BufferGeometryUtils\.js['"]/g, "from './BufferGeometryUtils.mjs'").replace(/from\s*['"]three['"]/g, "from './three.mjs'").replace(/from\s*['"][^'"]*three\.module\.min\.js['"]/g, "from './three.mjs'"));
const THREE = await import(pathToFileURL(path.join(tmp, 'three.mjs'))), { GLTFLoader } = await import(pathToFileURL(path.join(tmp, 'GLTFLoader.mjs'))), { MeshoptDecoder } = await import(pathToFileURL(path.join(tmp, 'meshopt_decoder.module.mjs')));
await MeshoptDecoder.ready; const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
const b = fs.readFileSync(path.join(ROOT, `assets/${room}-baked/room.glb`)), g = await L.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), '');
g.scene.updateMatrixWorld(true); const res = {}, v = new THREE.Vector3();
g.scene.traverse(o => { if (!o.isMesh) return; let k = null; for (let n = o; n && !k; n = n.parent) { const w = (n.name || '').split(/[_.]/)[0]; if (['shell', 'things', 'glows', 'mirror', 'loose'].includes(w)) k = w; }
  if (k !== mesh) return; const m = o.material.name; const p = o.geometry.attributes.position, u = o.geometry.attributes.uv, ix = o.geometry.index; if (!u) return; const t = (res[m] = res[m] || []);
  const full = want.includes(m) || want.includes('*full'); const n = ix ? ix.count : p.count;
  for (let i = 0; i < n; i++) { const j = ix ? ix.getX(i) : i; const row = [+u.getX(j).toFixed(6), +u.getY(j).toFixed(6)]; if (full) { v.fromBufferAttribute(p, j).applyMatrix4(o.matrixWorld); row.push(+v.x.toFixed(4), +(-v.z).toFixed(4), +v.y.toFixed(4)); } t.push(row); } });
if (!want.includes('*')) for (const m of Object.keys(res)) if (!want.includes(m)) delete res[m];
fs.writeFileSync(out, JSON.stringify(res)); fs.rmSync(tmp, { recursive: true }); console.log(room, mesh, Object.entries(res).filter(([m]) => want.includes(m)).map(([m, t]) => m + ' ' + t.length / 3).join(', '), Object.keys(res).length + ' materials');

/* The roof (24 Dec 2026). Up the ladder in the break room.
   The roof is made up. The sky isn't: it's the one over Boston at this minute, worked out rather than photographed. 5,070 stars, the sun,
   the moon and the five planets you can see without a telescope, each where it really is, day or night.
   - LIGHT IS LATE. Every light up there left at some time or other, and the two buttons go through whatever's up in the order it set out:
     about a second ago for the moon, two and a half million years for the galaxy in Andromeda.
   - THE SUN CAN BE PUT OUT, because the stars are there in the day as well. The moon and the planets only borrow its light, so they go too,
     but not until the dark has had time to get there and back: a second or two for the moon, over an hour for Jupiter.
   - THE NIGHT CAN BE LET RUN, twenty minutes to the second. Touch the clock to come back to now.
   Test: ?now=2026-12-25T01:00:00Z, ?hold. RF.step(dt, t) draws a frame, RF.look(azimuth, altitude, zoom), RF.next(1). */
import * as THREE from '../../../../vendor/three/three.module.min.js';
import { GLTFLoader } from '../../../../vendor/three/GLTFLoader.js';
import { MeshoptDecoder } from '../../../../vendor/three/meshopt_decoder.module.js';
import { MakeTime, Observer, Rotation_EQJ_HOR, GeoVector, GeoMoon, Illumination, Body, KM_PER_AU, C_AUDAY } from './astronomy.js';

const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id), stage = $('rf-stage'), RAD = Math.PI / 180;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = THREE.MathUtils.clamp, smooth = THREE.MathUtils.smoothstep, V = (x, y, z) => new THREE.Vector3(x, y, z);
const BOSTON = new Observer(42.36, -71.06, 20), BASE = Q.get('now') ? Date.parse(Q.get('now')) - Date.now() : 0; let shift = 0, running = false;
const real = () => Date.now() + BASE, now = () => real() + shift;

const renderer = new THREE.WebGLRenderer({ antialias: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(60, 1, .05, 400); cam.rotation.order = 'YXZ'; cam.position.set(0, 1.45, .3); let base = 60;
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; base = cam.aspect < .8 ? 74 : 60; cam.updateProjectionMatrix(); } addEventListener('resize', size); size();

/* ---------- where everything is. World: x east, y up, z south ---------- */
const E2W = new THREE.Matrix4(), E3 = new THREE.Matrix3(); let T = MakeTime(new Date(now()));
function turnSky() { const r = Rotation_EQJ_HOR(T, BOSTON).rot;      // out: north, west, up
  E2W.set(-r[0][1], -r[1][1], -r[2][1], 0, r[0][2], r[1][2], r[2][2], 0, -r[0][0], -r[1][0], -r[2][0], 0, 0, 0, 0, 1); E3.setFromMatrix4(E2W); }
const eq = (ra, dec) => V(Math.cos(dec * RAD) * Math.cos(ra * RAD), Math.cos(dec * RAD) * Math.sin(ra * RAD), Math.sin(dec * RAD));
const wd = v => v.clone().applyMatrix3(E3).normalize(), altOf = d => Math.asin(clamp(d.y, -1, 1)) / RAD;
const au = v => Math.hypot(v.x, v.y, v.z), vec = v => V(v.x, v.y, v.z), minutes = a => a / C_AUDAY * 1440;

/* ---------- the sun's switch. Each borrowed light answers to the sun as it was a while ago ---------- */
let sun = [{ t: -Infinity, on: true }]; const sunAt = t => { let k = sun.length - 1; while (k > 0 && sun[k].t > t) k--; return sun[k].on; };
const BODIES = [{ n: 'The Moon', b: Body.Moon }, { n: 'The Sun', b: Body.Sun }, { n: 'Mercury', b: Body.Mercury, c: 0xe8dcc8 }, { n: 'Venus', b: Body.Venus, c: 0xfffbea }, { n: 'Mars', b: Body.Mars, c: 0xffb080 }, { n: 'Jupiter', b: Body.Jupiter, c: 0xfff0d6 }, { n: 'Saturn', b: Body.Saturn, c: 0xf6e2b0 }];
for (const o of BODIES) o.lit = 1;
function place() {
  T = MakeTime(new Date(now())); turnSky(); const s = GeoVector(Body.Sun, T, true), sd = au(s);
  for (const o of BODIES) { const g = o.b === Body.Moon ? GeoMoon(T) : o.b === Body.Sun ? s : GeoVector(o.b, T, true); o.j = vec(g); o.km = au(g); o.min = minutes(o.km);
    if (o.b === Body.Moon) { const u = BOSTON, f = 6371 / KM_PER_AU, up = V(0, 1, 0).applyMatrix3(E3.clone().transpose()); o.j.addScaledVector(up, -f); }     // seen from the ground, not from the middle of the Earth
    o.w = wd(o.j); o.late = o.b === Body.Sun ? 0 : Math.max(0, o.min + minutes(vec(s).distanceTo(vec(g))) - minutes(sd)); o.on = sunAt(now() - o.late * 6e4);
    if (o.b !== Body.Sun && o.b !== Body.Moon) o.mag = Illumination(o.b, T).mag; }
  BODIES[0].sunDir = vec(s).sub(vec(BODIES[0].j)).normalize().applyMatrix3(E3);
}
const body = n => BODIES.find(o => o.n === n);

/* ---------- the sky itself ---------- */
const NOISE = `float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return .5*ns(p)+.27*ns(p*2.1+3.)+.15*ns(p*4.3+7.)+.08*ns(p*8.9+1.);}`;
const SKY = { uSun: { value: V(0, 1, 0) }, uAlt: { value: 0 }, uOn: { value: 1 }, uInv: { value: new THREE.Matrix3() }, uDark: { value: 0 }, uPx: { value: .001 } };
const dome = new THREE.Mesh(new THREE.SphereGeometry(300, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: SKY, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `precision highp float;varying vec3 d;uniform vec3 uSun;uniform float uAlt,uOn,uDark,uPx;uniform mat3 uInv;${NOISE}
  void main(){vec3 v=normalize(d);float h=max(v.y,0.),c=dot(v,uSun);
  vec3 night=mix(vec3(.066,.078,.125),vec3(.020,.030,.066),pow(h,.45))+vec3(.105,.060,.022)*exp(-h*9.);
  float day=smoothstep(-6.,12.,uAlt),tw=smoothstep(-15.,-3.,uAlt)*(1.-smoothstep(1.,16.,uAlt));
  vec3 blue=mix(vec3(.70,.80,.88),vec3(.20,.40,.68),pow(h,.45))*mix(.45,1.,smoothstep(-1.,12.,uAlt));
  vec2 az=normalize(uSun.xz+1e-5);float near=.5+.5*dot(normalize(v.xz+1e-5),az);
  vec3 glow=mix(vec3(.95,.47,.20),vec3(.62,.40,.52),smoothstep(.0,.35,h))*exp(-h*3.6)*pow(near,2.2)+vec3(.10,.16,.32)*exp(-h*1.2);
  vec3 lit=mix(night,blue,day);lit+=glow*tw*.85;
  lit+=vec3(1.,.93,.78)*(.55*pow(max(c,0.),420.)+.16*pow(max(c,0.),24.))*smoothstep(-3.,4.,uAlt);
  float r=acos(clamp(c,-1.,1.));lit=mix(lit,vec3(1.6,1.55,1.4),1.-smoothstep(.00465,.00465+uPx*1.5,r));
  vec3 col=mix(night,lit,uOn);
  vec3 e=uInv*v,np=vec3(-.8677,-.1981,.4560),gc=vec3(-.0549,-.8734,-.4838);float b=asin(clamp(dot(e,np),-1.,1.)),l=.5+.5*dot(e,gc);
  if(uDark>.01&&abs(b)<.42){float m=exp(-pow(b/.17,2.))*(.35+.9*l*l),n=fb(e*7.);m*=smoothstep(.18,.75,n)*(1.-.75*exp(-pow((b-.02*sin(l*9.))/.045,2.))*smoothstep(.42,.62,fb(e*11.+4.)));
  col+=vec3(.15,.155,.185)*m*uDark*smoothstep(0.,.35,h);}
  col+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/200.;gl_FragColor=vec4(col,1.);}` })); dome.renderOrder = -10; dome.frustumCulled = false; scene.add(dome);

/* ---------- stars and planets ---------- */
const bv = t => { t = clamp(t, -.35, 1.9); const c = t < .4 ? [.68 + .8 * (t + .35) * .56, .78 + .28 * (t + .35), 1] : [1, 1 - .30 * (t - .4), 1 - .62 * (t - .4)]; return c.map(x => clamp(x, 0, 1)); };
const PT = { uLim: { value: 6.5 }, uDpr: { value: renderer.getPixelRatio() }, uZ: { value: 1 }, uT: { value: 0 }, uTw: { value: calm ? 0 : .13 } };
const ptMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: PT,
  vertexShader: `attribute float mag;attribute vec3 col;uniform float uLim,uDpr,uZ,uT,uTw;varying vec3 c;varying float a;void main(){vec4 w=modelMatrix*vec4(position,1.);float alt=normalize(w.xyz).y;
  a=(1.-smoothstep(uLim-1.2,uLim+.3,mag))*smoothstep(-.01,.16,alt);float s=clamp(6.4-mag,.4,10.);a*=clamp(.40+.17*s,0.,1.);a*=1.-uTw*(1.-.7*alt)*(.5+.5*sin(uT*(1.7+fract(mag*77.)*1.6)+position.x*90.));
  c=col;gl_PointSize=uDpr*(2.6+1.75*s)*(1.+.35*log(1./uZ));gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: 'varying vec3 c;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;float k=exp(-r*r*16.)+.20*exp(-r*r*4.)*(1.-r);if(r>1.)discard;vec3 q=mix(c,vec3(1.),exp(-r*r*26.)*.7);gl_FragColor=vec4(q*k*a,1.);}' });
const FAR = 200, field = new THREE.Group(); field.matrixAutoUpdate = false; scene.add(field);
let stars = [], sky = null; const lines = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x9fb4d8, transparent: true, opacity: 0, depthWrite: false, toneMapped: false })); lines.frustumCulled = false; field.add(lines);
const pg = new THREE.BufferGeometry(), PLAN = BODIES.slice(2); pg.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(15), 3)); pg.setAttribute('mag', new THREE.Float32BufferAttribute(new Float32Array(5).fill(9), 1)); pg.setAttribute('col', new THREE.Float32BufferAttribute(PLAN.flatMap(o => new THREE.Color(o.c).convertLinearToSRGB().toArray()), 3));
const planets = new THREE.Points(pg, ptMat()); planets.frustumCulled = false; scene.add(planets);

/* the galaxy in Andromeda: a smudge, which is what it looks like */
const M31 = { ra: 10.68, dec: 41.27 }, smudge = new THREE.Mesh(new THREE.PlaneGeometry(13, 5), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { a: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform float a;void main(){float r=length(u);gl_FragColor=vec4(vec3(.86,.88,1.)*(.30*exp(-r*r*7.)+.45*exp(-dot(u*vec2(2.6,1.),u*vec2(2.6,1.))*30.))*a*(1.-smoothstep(.8,1.,r)),1.);}' }));
{ const p = eq(M31.ra, M31.dec), n = V(0, 0, 1), up = n.addScaledVector(p, -n.dot(p)).normalize(), x = V(0, 0, 0).crossVectors(up, p), th = 125 * RAD, ax = x.clone().multiplyScalar(Math.cos(th)).addScaledVector(up, Math.sin(th)), ay = V(0, 0, 0).crossVectors(p, ax); smudge.matrixAutoUpdate = false; smudge.matrix.makeBasis(ax, ay, p).setPosition(p.clone().multiplyScalar(FAR)); field.add(smudge); }

/* ---------- the moon: a real ball lit from where the sun really is. The seas are the real ones, put in by hand from a list of where they are ---------- */
const SEAS = [[33, -16, 19], [28, 17, 12], [8.5, 31, 14], [17, 59, 8], [-8, 51, 13], [-15, 35, 6], [-21, -17, 12], [-24, -39, 7], [20, -57, 17], [4, -50, 15], [-8, -46, 11], [56, -20, 8], [57, 5, 8], [55, 30, 7], [13, 3, 5], [-10, -23, 7], [3, -28, 11], [2, -2, 5], [13, 87, 6]], RAYS = [[-43, -11, 1], [10, -20, .8], [8, -38, .6], [24, -47, .7], [16, 47, .4]];
const sel = ([a, o]) => V(Math.cos(a * RAD) * Math.cos(o * RAD), Math.cos(a * RAD) * Math.sin(o * RAD), Math.sin(a * RAD));
const MU = { uS: { value: V(1, 0, 0) }, uM: { value: new THREE.Matrix3() }, uA: { value: 1 }, uD: { value: 1 }, sea: { value: SEAS.map(s => { const v = sel(s); return new THREE.Vector4(v.x, v.y, v.z, s[2] * RAD); }) }, ray: { value: RAYS.map(s => { const v = sel(s); return new THREE.Vector4(v.x, v.y, v.z, s[2]); }) } };
const MR = 100, moon = new THREE.Mesh(new THREE.SphereGeometry(MR * Math.tan(.2590 * RAD), 48, 32), new THREE.ShaderMaterial({ transparent: true, uniforms: MU, vertexShader: 'varying vec3 n;void main(){n=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `precision highp float;varying vec3 n;uniform vec3 uS;uniform mat3 uM;uniform float uA,uD;uniform vec4 sea[${SEAS.length}];uniform vec4 ray[${RAYS.length}];${NOISE}
  void main(){vec3 w=normalize(n),p=uM*w;vec3 q=p+.30*(vec3(fb(p*3.6),fb(p*3.6+9.),fb(p*3.6+20.))-.5);q=normalize(q);float m=0.;
  for(int i=0;i<${SEAS.length};i++){float a=acos(clamp(dot(q,sea[i].xyz),-1.,1.));m+=exp(-pow(a/sea[i].w,2.)*1.15);}m=smoothstep(.22,.62,m+.22*(fb(p*9.)-.5));
  float alb=mix(.86,.50,m*(.80+.35*fb(p*13.)))+.14*(fb(p*18.)-.5);
  for(int i=0;i<${RAYS.length};i++){vec3 c=ray[i].xyz;float a=acos(clamp(dot(p,c),-1.,1.));vec3 t=normalize(cross(c,vec3(0,0,1))),u=cross(c,t);float th=atan(dot(p,u),dot(p,t));alb+=ray[i].w*(.20*exp(-a*a*900.)+.13*exp(-a*3.2)*smoothstep(.52,.72,ns(vec3(cos(th)*5.,sin(th)*5.,float(i)*7.+a*1.5))));}
  alb=mix(.93,alb,uD);float l=dot(w,uS);l=smoothstep(-.015,.10,l)*(.72+.28*sqrt(max(l,0.)));gl_FragColor=vec4(vec3(1.,.975,.92)*alb,l*uA);}` })); moon.renderOrder = -5; scene.add(moon);
const halo = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, toneMapped: false, map: (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(220,225,255,.5)'); q.addColorStop(.12, 'rgba(200,212,255,.2)'); q.addColorStop(.4, 'rgba(180,200,255,.05)'); q.addColorStop(1, 'rgba(180,200,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })() })); halo.renderOrder = -6; scene.add(halo);

/* ---------- the roof: tar and gravel, a brick parapet, a chimney, the hatch you came up by, somewhere to sit ---------- */
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function ct(w, h, draw, rx = 1, ry = 1) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t; }
const brick = (g, w, h) => { g.fillStyle = '#8d7c6b'; g.fillRect(0, 0, w, h); const R = 8, C = 4, bh = h / R, bw = w / C; for (let r = 0; r < R; r++) for (let c = -1; c <= C; c++) { const k = ((c + C) % C) * 31 + r * 17, u = (Math.sin(k * 12.9898) * 43758.5453) % 1, x = (c + (r % 2) / 2) * bw; g.fillStyle = `hsl(${10 + u * 8},${38 + u * 10}%,${31 + u * 8}%)`; g.fillRect(x + 3, r * bh + 3, bw - 6, bh - 6); } for (let i = 0; i < 2600; i++) { g.fillStyle = rnd() < .5 ? 'rgba(30,14,8,.16)' : 'rgba(220,180,150,.10)'; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 3, 1 + rnd() * 2); } };
const gravel = ct(1024, 1024, (g, w, h) => { g.fillStyle = '#4b4844'; g.fillRect(0, 0, w, h); for (let i = 0; i < 15000; i++) { const l = 26 + rnd() * 40; g.fillStyle = `hsla(${24 + rnd() * 20},${4 + rnd() * 9}%,${l}%,.75)`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 1 + rnd() * 3.4, 1 + rnd() * 2.6, rnd() * 3, 0, 7); g.fill(); } }, 3, 3);
const M = (o) => new THREE.MeshStandardMaterial({ roughness: .9, ...o }), put = (geo, m, x, y, z, ry = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.y = ry; o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
const RX = 3.6, RZ = 3.2, PH = .62, stone = M({ color: 0xb3a796 });
put(new THREE.PlaneGeometry(RX * 2, RZ * 2).rotateX(-Math.PI / 2), M({ map: gravel }), 0, 0, 0).castShadow = false;
for (const [x, z, ry, l] of [[0, -RZ, 0, RX * 2 + .3], [0, RZ, 0, RX * 2 + .3], [-RX, 0, Math.PI / 2, RZ * 2], [RX, 0, Math.PI / 2, RZ * 2]]) { put(new THREE.BoxGeometry(l, PH, .22), M({ map: ct(512, 512, brick, l / .92, PH / .64) }), x, PH / 2, z, ry); put(new THREE.BoxGeometry(l + .06, .07, .32), stone, x, PH + .035, z, ry); }
for (const [t, x, z, ry] of [['N', 0, -RZ + .14, 0], ['S', 0, RZ - .14, Math.PI], ['E', RX - .14, 0, -Math.PI / 2], ['W', -RX + .14, 0, Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(.3, .3), M({ transparent: true, map: ct(128, 128, (g) => { g.fillStyle = 'rgba(236,226,200,.9)'; g.font = '110px "Special Elite", Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 64, 70); }) })); m.position.set(x, .33, z); m.rotation.y = ry; m.receiveShadow = true; scene.add(m); }
{ const cx = -2.5, cz = -2.35; put(new THREE.BoxGeometry(.95, 1.75, .6), M({ map: ct(512, 512, brick, 1, 2.7) }), cx, .875, cz); put(new THREE.BoxGeometry(1.07, .1, .72), stone, cx, 1.8, cz);
  const pot = new THREE.LatheGeometry([[.10, 0], [.115, .03], [.095, .06], [.08, .34], [.10, .36], [.10, .4], [.075, .4], [.07, .2]].map(p => new THREE.Vector2(...p)), 28); for (const x of [-.27, 0, .27]) put(pot, M({ color: 0xa85a36, side: THREE.DoubleSide }), cx + x, 1.85, cz); }
const HXX = 1.75, HZZ = 1.5, wm = M({ color: 0x3c5546, roughness: .5 }); for (const [w, d, x, z] of [[.86, .07, 0, -.39], [.86, .07, 0, .39], [.07, .72, -.395, 0], [.07, .72, .395, 0]]) put(new THREE.BoxGeometry(w, .26, d), wm, HXX + x, .13, HZZ + z);
{ const p = put(new THREE.PlaneGeometry(.72, .72).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffce86 }), HXX, .06, HZZ); p.castShadow = false; for (const s of [-.2, .2]) put(new THREE.CylinderGeometry(.018, .018, .7, 10), M({ color: 0x9a6238 }), HXX + .3, .42, HZZ + s); for (const y of [.3, .6]) put(new THREE.CylinderGeometry(.014, .014, .4, 10).rotateX(Math.PI / 2), M({ color: 0x9a6238 }), HXX + .3, y, HZZ);
  const lid = put(new THREE.BoxGeometry(.86, .05, .86), wm, HXX + .56, .62, HZZ); lid.rotation.z = 1.15; }
const warm = new THREE.PointLight(0xffb866, 1.5, 4.5, 1.5); warm.position.set(HXX, .55, HZZ); scene.add(warm);
const hemi = new THREE.HemisphereLight(0xbfd4ff, 0x55504a, 1), key = new THREE.DirectionalLight(0xffffff, 1); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.normalBias = .03; Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 40 }); scene.add(hemi, key, key.target);

const under = put(new THREE.CircleGeometry(74, 64).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x1c1512 }), 0, -3.2, 0); under.castShadow = under.receiveShadow = false;
/* the roofs all round: nobody's in particular. Some people are still up */
function town(R, H, dens, hue, lum, s0) { seed = s0; const W = 4096, HH = 256, a = document.createElement('canvas'), b = document.createElement('canvas'); a.width = b.width = W; a.height = b.height = HH; const g = a.getContext('2d'), q = b.getContext('2d'); let x = 0;
  while (x < W) { const w = Math.min(W - x, 70 + rnd() * 130), h = HH * (.30 + rnd() * rnd() * .55), y = HH - h, l = lum + rnd() * 9; g.fillStyle = `hsl(${hue + rnd() * 14},${16 + rnd() * 16}%,${l}%)`; if (rnd() < .28) { g.beginPath(); g.moveTo(x, HH); g.lineTo(x, y + 18); g.lineTo(x + w / 2, y - 12); g.lineTo(x + w, y + 18); g.lineTo(x + w, HH); g.fill(); } else { g.fillRect(x, y, w + 1, h); g.fillStyle = `hsl(${hue},12%,${l + 12}%)`; g.fillRect(x, y, w, 4); }
    for (let c = rnd() * 3 | 0; c--;) { const cx = x + 6 + rnd() * (w - 26); g.fillStyle = `hsl(${hue},22%,${l - 4}%)`; g.fillRect(cx, y - 16, 14, 34); g.fillRect(cx + 2, y - 21, 4, 6); g.fillRect(cx + 8, y - 21, 4, 6); }
    const n = Math.max(1, Math.floor(w / 26)); for (let r = 0; r < 8; r++) for (let c = 0; c < n; c++) { const wx = x + (c + .5) * w / n - 4, wy = y + 30 + r * 27; if (wy > HH - 8) break; g.fillStyle = 'rgba(12,14,20,.55)'; g.fillRect(wx, wy, 8, 13); if (rnd() < dens) { q.fillStyle = `hsla(${34 + rnd() * 12},85%,${60 + rnd() * 16}%,${.55 + rnd() * .45})`; q.fillRect(wx, wy, 8, 13); } }
    x += w; }
  const mk = (c, m) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; const o = new THREE.Mesh(new THREE.CylinderGeometry(R, R, H, 96, 1, true), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, transparent: true, ...m })); o.position.y = H / 2 - H * .34; scene.add(o); return o; };
  return [mk(a, { alphaTest: .4 }), mk(b, { blending: THREE.AdditiveBlending, depthWrite: false })]; }
const far = town(70, 15, .10, 16, 24, 91), close = town(46, 10.5, .13, 8, 17, 23); far[1].renderOrder = 1; close[0].renderOrder = 2; close[1].renderOrder = 3;

/* ---------- the note each light makes: the later it is, the lower ---------- */
let ac = null, out = null, mute = false; const PENT = [0, 3, 5, 7, 10];
function wake() { if (ac) { if (ac.state === 'suspended') ac.resume(); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; ac = new AC(); out = ac.createGain(); out.gain.value = mute ? 0 : 1; out.connect(ac.destination);
  const n = ac.sampleRate * 3 | 0, ir = ac.createBuffer(2, n, ac.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { y += .4 * ((Math.random() * 2 - 1) - y); d[i] = y * Math.pow(1 - i / n, 3); } } const cv = ac.createConvolver(), g = ac.createGain(); cv.buffer = ir; g.gain.value = .5; cv.connect(g); g.connect(out); out.wet = cv; }
function ring(sec) { if (!ac || mute) return; const k = clamp((14 - Math.log10(Math.max(1, sec))) / 14, 0, 1), i = Math.round(k * 17), f = 98 * Math.pow(2, Math.floor(i / 5) + PENT[i % 5] / 12), t = ac.currentTime + .02, g = ac.createGain(), L = 1.6 + 2.6 * (1 - k);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.15, t + .015); g.gain.exponentialRampToValueAtTime(.0005, t + L); g.connect(out); g.connect(out.wet); [[1, 1], [2, .35], [3.01, .14], [4.2, .05]].forEach(([m, a]) => { const o = ac.createOscillator(), q = ac.createGain(); o.frequency.value = f * m; q.gain.value = a; o.connect(q); q.connect(g); o.start(t); o.stop(t + L + .1); }); }

/* ---------- words ---------- */
const card = $('rf-card'), spot = $('rf-spot'); let sel1 = null, listAt = null, sayT = 0;
const fmt = (t, o) => new Date(t).toLocaleString('en-US', { timeZone: 'America/New_York', ...o }).replace(/\s?([AP])M/, (_, p) => ' ' + p.toLowerCase() + '.m.'), clock = t => fmt(t, { hour: 'numeric', minute: '2-digit' });
function show(h, p, keep) { card.innerHTML = ''; const b = document.createElement('b'); b.textContent = h; if (h) card.append(b); for (const x of p) if (x) { const e = document.createElement('p'); e.textContent = x.replace(/\.\.(?= |$)/g, '.'); card.append(e); } card.classList.add('on'); clearTimeout(sayT); if (!keep) sayT = setTimeout(() => { if (sel1) tell(); else card.classList.remove('on'); }, 9000); }
const HAPPENED = [[1054, 'people in China wrote down a new star where the Crab Nebula is now'], [1215, 'Magna Carta was sealed'], [1455, 'Gutenberg was printing Bibles'], [1543, 'Copernicus’s book came out, with the sun in the middle'], [1572, 'Tycho Brahe saw a new star in Cassiopeia and measured it'], [1610, 'Galileo found four moons going round Jupiter'], [1630, 'Boston was founded'], [1676, 'Ole Rømer worked out, from Jupiter’s moons, that light takes time to get anywhere'], [1716, 'Boston Light was lit for the first time'], [1758, 'Halley’s comet came back, as he’d said it would. A farmer spotted it on Christmas Day'], [1781, 'William Herschel found Uranus from his garden'], [1838, 'Friedrich Bessel measured how far away a star is, which nobody had managed before'], [1846, 'Neptune was found, three weeks before the first public ether operation in Boston'], [1850, 'the first photograph of a star was taken, at Harvard'], [1876, 'Alexander Graham Bell got the telephone to work, in Boston'], [1897, 'the Boston subway opened'], [1912, 'Henrietta Leavitt, at Harvard, worked out how to measure the distance to the far stars'], [1925, 'Cecilia Payne, at Harvard, worked out what stars are made of'], [1930, 'Pluto was found'], [1957, 'Sputnik went up'], [1969, 'two people walked on the moon'], [1977, 'the two Voyagers were launched'], [1990, 'the Hubble telescope was launched'], [2004, 'the Red Sox won the World Series, after eighty-six years'], [2012, 'Curiosity landed on Mars'], [2015, 'New Horizons flew past Pluto'], [2018, 'a probe was sent off to fly through the edge of the sun']];
const ALSO = { Sirius: 'It’s the brightest star there is, from here.', Vega: 'In 1850 it was the first star, after the sun, to have its photograph taken. That was at Harvard.', Polaris: 'The rest of the sky goes round this one. Let the night run and you can watch it.', Betelgeuse: 'It’s going to blow up some day. If it already had, this light wouldn’t know.', Algol: 'It dims for a few hours every three days, when a fainter star goes in front of it.', Alcyone: 'It’s the brightest of the Pleiades. The rest of them are all about as late.', Mizar: 'There’s a fainter one right beside it, called Alcor. People used it to test their eyes.', Deneb: 'It’s one of the farthest you can see this easily, so it must be tremendously bright.', Capella: 'It’s two big stars, really, too close together to tell apart by eye.', Castor: 'It looks like one star and it’s six.' };
const con = c => sky.con[c] || '', yearOf = ly => { const y = new Date(now()).getFullYear() - ly; if (ly < 20) return 'in ' + Math.round(y); if (ly < 200) return 'in about ' + Math.round(y); const r = ly < 700 ? 10 : 100, q = Math.round(y / r) * r; return q > 0 ? (q < 1000 ? 'around the year ' : 'around ') + q : 'around ' + (Math.abs(q) || 1) + ' B.C.'; };
const COUNT = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'], many = (n, w) => (COUNT[n] || n) + ' ' + w + (n === 1 ? '' : 's');
const span = m => m < 1 ? (m * 60 < 9.5 ? (m * 60).toFixed(1) + ' seconds' : Math.round(m * 60) + ' seconds') : m < 90 ? many(Math.round(m), 'minute') : (Math.round(m / 6) / 10) + ' hours';
function words(o) { const up = altOf(o.dir()), hid = up < 0 ? 'It’s below the horizon now.' : '';
  if (o.b) { const b = o.b; if (b.n === 'The Sun') return ['The Sun', b.on ? [`This light set out ${span(b.min)} ago, at ${clock(now() - b.min * 6e4)}.`, hid] : ['It’s out. You did that.', 'It’s still there. You can light it again.']];
    if (!b.on) return [b.n, [b.n === 'The Moon' ? 'It’s still up there. It never had any light of its own.' : 'It’s gone dark. It never had any light of its own.', hid]];
    const l = [`This light left ${b.n === 'The Moon' ? 'the moon' : b.n} ${span(b.min)} ago${b.min > 1 ? ', at ' + clock(now() - b.min * 6e4) : ''}. It was the sun’s before that.`]; if (!sun[sun.length - 1].on && b.late) { const left = b.late - (now() - sun[sun.length - 1].t) / 6e4; l.push(`The sun’s out, and it won’t show here for another ${span(Math.max(.01, left))}.`); } return [b.n, l.concat(hid)]; }
  if (o.m31) return ['The galaxy in Andromeda', ['This light set out about two and a half million years ago. There wasn’t anybody like us yet.', 'It’s the oldest light most people can see without a telescope. It looks like a smudge because it’s about a trillion stars.', hid]];
  const s = o.s, ly = s[4], n = s[6], numbered = /^H[RI]P? /.test(n), l = [];
  if (!ly) l.push('It’s too far off for anybody to have measured properly, so I can’t tell you when this light set out.'); else l.push(`This light set out ${yearOf(ly)}.` + (ly > 700 ? ' It’s hard to measure that far, so that’s rough.' : ''));
  if (ALSO[n]) l.push(ALSO[n]); else if (ly) { const y = new Date(now()).getFullYear() - ly, h = HAPPENED.map(e => [Math.abs(e[0] - y), e]).sort((a, b) => a[0] - b[0])[0]; if (h[0] <= Math.max(1.5, ly * .03)) l.push(`${h[0] < 1 && ly < 200 ? 'That year' : 'Around then'}, ${h[1][1]}${h[0] < 1 && ly < 200 ? '' : ' (' + h[1][0] + ')'}.`); }
  if (hid) l.push(hid); return [numbered ? 'No name, only a number: ' + n : n + ', in ' + con(s[5]), l]; }
function tell() { if (!sel1) return; const [h, l] = words(sel1); if (sel1.s && PT.uLim.value < sel1.s[2] && altOf(sel1.dir()) > 0) l.push('It’s up there now, behind the daylight. You can put the sun out.'); if (sel1.m31 && PT.uLim.value < 4) l.push('You’d need it darker to see it.'); show(h, l, true); }

/* ---------- picking things out ---------- */
const thing = { star: s => ({ s, sec: s[4] ? s[4] * 3.156e7 : 1e14, dir: () => wd(eq(s[0], s[1])) }), body: b => ({ b, sec: b.min * 60, dir: () => b.w }), m31: () => ({ m31: 1, sec: 7.9e13, dir: () => wd(eq(M31.ra, M31.dec)) }) };
const same = (a, b) => a && b && (a.s ? a.s === b.s : a.b ? a.b === b.b : a.m31 && b.m31);
function pick(o, turn) { sel1 = o; if (turn) { const d = o.dir(); aim(d); tZoom = o.b && o.b.n === 'The Moon' ? .09 : o.m31 ? .3 : Math.max(tZoom, .8); } listAt = o.sec; tell(); ring(o.sec);
  const c = o.s && o.s[5], L = c && sky.lines[c], p = []; if (L) for (const l of L) for (let i = 1; i < l.length; i++) p.push(...eq(...l[i - 1]).multiplyScalar(FAR * .99).toArray(), ...eq(...l[i]).multiplyScalar(FAR * .99).toArray()); lines.geometry.dispose(); lines.geometry = new THREE.BufferGeometry(); lines.geometry.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); lineA = 0; }
let lineA = 0;
function upNow() { const o = BODIES.map(thing.body).concat(stars.filter(s => s[7] && s[2] < 2.75 && s[4] && !/ B$/.test(s[6])).map(thing.star), [thing.m31()]); return o.filter(x => altOf(x.dir()) > 7).sort((a, b) => a.sec - b.sec); }
function next(d) { const l = upNow(); if (!l.length) return; let i = sel1 ? l.findIndex(o => same(o, sel1)) : -1; if (i >= 0) i += d; else if (listAt == null) i = 0; else { i = l.findIndex(o => o.sec > listAt); if (i < 0) i = l.length; if (d < 0) i--; }
  if (i < 0) return show('', ['That’s the newest light up there.']); if (i >= l.length) return show('', ['That’s the oldest light up there, as far as you can see without a telescope.']); pick(l[i], true); }

/* ---------- looking ---------- */
let yaw = 0, pitch = .42, tYaw = 0, tPitch = .42, zoom = 1, tZoom = 1, down = null, pinch = null; const pts = new Map();
function aim(d) { let w = Math.atan2(-d.x, -d.z); while (w - tYaw > Math.PI) w -= 2 * Math.PI; while (w - tYaw < -Math.PI) w += 2 * Math.PI; tYaw = w; tPitch = clamp(Math.asin(clamp(d.y, -1, 1)), -1.2, 1.56); }
stage.addEventListener('pointerdown', e => { wake(); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); stage.setPointerCapture(e.pointerId); if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), z: tZoom }; down = null; return; } down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() }; });
stage.addEventListener('pointermove', e => { if (pts.has(e.pointerId)) pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pinch && pts.size >= 2) { const [a, b] = [...pts.values()]; tZoom = clamp(pinch.z * pinch.d / Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)), .03, 1.15); return; }
  if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy)); if (down.moved < 5) return; tYaw = down.yaw + dx * .0042 * tZoom / Math.max(.35, Math.cos(tPitch)); tPitch = clamp(down.pitch + dy * .0036 * tZoom, -1.2, 1.56); });
const lift = e => { pts.delete(e.pointerId); if (pts.size < 2) pinch = null; }; stage.addEventListener('pointerup', e => { lift(e); if (down && down.moved < 8 && performance.now() - down.t < 600) tapAt(e.clientX, e.clientY); down = null; }); stage.addEventListener('pointercancel', e => { lift(e); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); tZoom = clamp(tZoom * Math.exp(e.deltaY * .0012), .03, 1.15); }, { passive: false });
addEventListener('keydown', e => { const k = { ArrowLeft: [.12, 0], ArrowRight: [-.12, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1] }[e.key]; if (k) { tYaw += k[0] * tZoom; tPitch = clamp(tPitch + k[1] * tZoom, -1.2, 1.56); } else if (e.key === 'Escape') { sel1 = null; card.classList.remove('on'); } });
const ray = new THREE.Raycaster(), v2 = new THREE.Vector2(), hatchBox = new THREE.Box3(V(HXX - .5, 0, HZZ - .5), V(HXX + 1, 1.1, HZZ + .5));
function tapAt(cx, cy) { const r = stage.getBoundingClientRect(); v2.set((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1); ray.setFromCamera(v2, cam); if (ray.ray.intersectsBox(hatchBox)) { show('', ['Back down…']); setTimeout(() => { location.href = 'assets/nightshift/kept/009/night-shift.html'; }, 450); return; }
  const d = ray.ray.direction, lim = 30 * cam.fov / r.height * RAD, all = BODIES.filter(b => b.w.y > 0).map(b => [thing.body(b), b.mag === undefined ? -8 : b.mag]).concat([[thing.m31(), 3]], stars.map(s => [s, s[2]])); let best = null, bs = 1e9; const inv = E3.clone().transpose(), de = d.clone().applyMatrix3(inv);
  for (const [o, mag] of all) { const isS = Array.isArray(o), a = isS ? de.angleTo(o.v) : d.angleTo(o.dir()); if (a > lim * (mag < 1.5 ? 1.5 : 1)) continue; if (mag > Math.max(PT.uLim.value + .3, 1.6)) continue; const sc = a / lim + mag * .13; if (sc < bs) { bs = sc; best = isS ? thing.star(o) : o; } }
  if (best && d.y > -.02) pick(best, false); else { sel1 = null; card.classList.remove('on'); } }

/* ---------- the buttons ---------- */
const sb = $('rf-sun'), rb = $('rf-run'), cb = $('rf-clock'), nb = $('rf-sound');
$('rf-new').onclick = () => { wake(); next(-1); }; $('rf-old').onclick = () => { wake(); next(1); };
const isOn = () => sun[sun.length - 1].on;
sb.onclick = () => { wake(); const to = !isOn(); sun.push({ t: now(), on: to }); sb.textContent = to ? 'Put the sun out' : 'Light the sun'; sel1 = null; place(); const up = BODIES.filter(b => b.w.y > .03), day = up.find(b => b.n === 'The Sun'), m = up.find(b => b.n === 'The Moon'), ps = up.filter(b => b.mag !== undefined).sort((a, b) => a.late - b.late);
  if (!to) show('', [day ? 'These were here all day.' : 'It was already down, from here.', m ? `The moon goes ${span(m.late)} later. It was only borrowing.` : '', ps.length ? ps.map(p => `${p.n} won’t find out for ${span(p.late)}.`).join(' ') : '']); else show('', ['Lit.', ps.length ? 'The planets will get it when they get it.' : '']); };
const rl = () => { rb.textContent = running ? 'Stop here' : 'Let the night run'; rb.setAttribute('aria-pressed', String(running)); }; rb.onclick = () => { wake(); running = !running; if (!running && sel1) tell(); rl(); };
cb.onclick = () => { if (!shift && !running) return show('', ['Boston, right now.' + (wx ? ' ' + wx : '')]); shift = 0; running = false; const o = isOn(); sun = [{ t: -Infinity, on: o }]; rl(); place(); if (sel1) tell(); };
nb.onclick = () => { mute = !mute; nb.textContent = mute ? 'Sound is off' : 'Sound is on'; nb.setAttribute('aria-pressed', String(!mute)); wake(); if (out) out.gain.value = mute ? 0 : 1; };
let wx = ''; (async () => { try { const c = (await (await fetch('https://api.open-meteo.com/v1/forecast?latitude=42.36&longitude=-71.06&current=temperature_2m,cloud_cover&temperature_unit=fahrenheit')).json()).current; if (c.cloud_cover > 60) wx = `It’s cloudy there, and ${Math.round(c.temperature_2m)} degrees. I’ve left the clouds out.`; else wx = `It’s ${Math.round(c.temperature_2m)} degrees, and clear enough that you could check.`; } catch (e) {} })();

/* ---------- each frame ---------- */
let sunV = 1, moonV = 1, tick = 9, talk = 0; const C = new THREE.Color(), tmp = V(0, 0, 0), LIMS = [[-90, 6.5], [-18, 6.5], [-12, 5], [-8, 3], [-4, 0], [0, -3.4], [90, -4.2]];
const limAt = a => { for (let i = 1; i < LIMS.length; i++) if (a <= LIMS[i][0]) { const [x0, y0] = LIMS[i - 1], [x1, y1] = LIMS[i]; return y0 + (y1 - y0) * (a - x0) / (x1 - x0); } return -4.2; };
function step(dt, t) {
  if (running) shift += dt * 12e5; if (running || (tick += dt) > .5) { tick = 0; place(); const s = fmt(now(), { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }); if (cb.textContent !== s) cb.textContent = s; } if (running && sel1 && (talk += dt) > .5) { talk = 0; tell(); }
  const S = body('The Sun'), Mo = BODIES[0], ease = calm ? 1 : 1 - Math.exp(-dt * 2.2); sunV += ((S.on ? 1 : 0) - sunV) * ease; if (Math.abs(sunV - (S.on ? 1 : 0)) < .002) sunV = S.on ? 1 : 0; moonV += ((Mo.on ? 1 : 0) - moonV) * ease;
  const alt = altOf(S.w), day = smooth(alt, -6, 12) * sunV, dusk = smooth(alt, -14, 0) * sunV, lim = limAt(alt) * sunV + 6.5 * (1 - sunV); PT.uLim.value = lim; PT.uT.value = t;
  field.matrix.copy(E2W); field.matrixWorldNeedsUpdate = true; SKY.uSun.value.copy(S.w); SKY.uAlt.value = alt; SKY.uOn.value = sunV; SKY.uInv.value.copy(E3).transpose(); SKY.uDark.value = smooth(lim, 4.2, 6.4) * (1 - .55 * moonV * smooth(Mo.w.y, 0, .4)); smudge.material.uniforms.a.value = smooth(lim, 4, 6.4) * smooth(wd(eq(M31.ra, M31.dec)).y, 0, .3);
  // the moon, the right way up for Boston
  moon.position.copy(Mo.w).multiplyScalar(MR).add(cam.position); moon.scale.setScalar(.00257 / Mo.km); { const X = Mo.w.clone().negate(), Z = V(0, -.39777, .91748).applyMatrix3(E3); Z.addScaledVector(X, -Z.dot(X)).normalize(); const Y = V(0, 0, 0).crossVectors(Z, X); MU.uM.value.set(X.x, X.y, X.z, Y.x, Y.y, Y.z, Z.x, Z.y, Z.z); MU.uS.value.copy(Mo.sunDir); }
  const phase = .5 - .5 * Mo.sunDir.dot(Mo.w); MU.uD.value = 1 - smooth(zoom, .12, .55); MU.uA.value = moonV * (1 - .45 * day); moon.visible = halo.visible = moonV > .004 && Mo.w.y > -.02; halo.position.copy(moon.position); halo.scale.setScalar(26 * Math.sqrt(zoom)); halo.material.opacity = .75 * phase * moonV * (1 - smooth(alt, -9, 0) * sunV);
  PLAN.forEach((o, i) => { o.lit += ((o.on ? 1 : 0) - o.lit) * ease; pg.attributes.position.setXYZ(i, ...tmp.copy(o.w).multiplyScalar(FAR * .98).toArray()); pg.attributes.mag.setX(i, o.mag + 14 * (1 - o.lit)); }); pg.attributes.position.needsUpdate = pg.attributes.mag.needsUpdate = true;
  // what lights the roof
  const mUp = smooth(Mo.w.y, 0, .3) * phase * phase * moonV; if (day > .02 && alt > -1) { key.position.copy(S.w).multiplyScalar(20); key.color.setRGB(1, .72 + .22 * smooth(alt, 0, 25), .42 + .42 * smooth(alt, 0, 25)); key.intensity = 3.2 * smooth(alt, -1, 14) * sunV; } else { key.position.copy(Mo.w.y > 0 ? Mo.w : tmp.set(0, 1, 0)).multiplyScalar(20); key.color.setHex(0xb8ccff); key.intensity = 1.3 * mUp; }
  hemi.intensity = .42 + .16 * mUp + 1.5 * day + .35 * dusk; warm.intensity = 1.6 * (1 - .75 * day);
  const k = .16 + .10 * mUp + .20 * dusk + .74 * day; C.setRGB(k * (.86 + .16 * day), k * (.92 + .06 * day), k * (1.08 - .10 * day)); close[0].material.color.copy(C); under.material.color.setRGB(.085, .062, .052).multiplyScalar(k); far[0].material.color.copy(C).multiplyScalar(1.25).lerp(tmp2.setRGB(.55, .66, .76), .30 * day); close[1].material.opacity = far[1].material.opacity = 1 - .93 * day;
  // the constellation, the ring, the view
  lineA += ((sel1 && sel1.s && lim > 1 ? .42 : 0) - lineA) * (calm ? 1 : Math.min(1, dt * 2.5)); lines.material.opacity = lineA; lines.visible = lineA > .005;
  const e = calm ? 1 : 1 - Math.exp(-dt * 6); if (running && sel1 && !down) { const d = sel1.dir(); if (d.y > .03) aim(d); } yaw += (tYaw - yaw) * e; pitch += (tPitch - pitch) * e; zoom += (tZoom - zoom) * e; cam.rotation.set(pitch, yaw, 0); const f = base * zoom; if (Math.abs(cam.fov - f) > .002) { cam.fov = f; cam.updateProjectionMatrix(); } PT.uZ.value = zoom; SKY.uPx.value = cam.fov * RAD / stage.clientHeight; cam.updateMatrixWorld();
  let on = false; if (sel1) { const d = sel1.dir(); tmp.copy(d).multiplyScalar(100).add(cam.position).project(cam); if (tmp.z < 1 && Math.abs(tmp.x) < 1 && Math.abs(tmp.y) < 1 && d.y > -.05) { on = true; const big = sel1.b && (sel1.b.n === 'The Moon' || sel1.b.n === 'The Sun') ? stage.clientHeight * .6 / cam.fov : 0; spot.style.width = spot.style.height = Math.max(30, big + 14) + 'px'; spot.style.transform = `translate(${(tmp.x * .5 + .5) * stage.clientWidth}px,${(-tmp.y * .5 + .5) * stage.clientHeight}px) translate(-50%,-50%)`; } } spot.classList.toggle('on', on);
  if (!window.RF.quiet) renderer.render(scene, cam);
}
const tmp2 = new THREE.Color();
window.RF = { step, next, tapAt, cam, look: (az, al, z = 1) => { yaw = tYaw = -az * RAD; pitch = tPitch = al * RAD; zoom = tZoom = z; }, settle: () => { yaw = tYaw; pitch = tPitch; zoom = tZoom; }, up: () => upNow().map(o => { const d = o.dir(); return [o.s ? o.s[6] : o.b ? o.b.n : 'M31', Math.round((Math.atan2(d.x, -d.z) / RAD + 360) % 360), Math.round(altOf(d)), ...words(o)[1]]; }), bodies: () => BODIES.map(b => [b.n, +b.min.toFixed(3), +b.late.toFixed(3), b.on, +altOf(b.w).toFixed(2), b.mag]), info: () => renderer.info.render, hold: Q.has('hold') };

(async () => {
  sky = await (await fetch('assets/nightshift/kept/009/roof/sky.json?v=1')).json(); stars = sky.stars; const P = [], Mg = [], Co = []; for (const s of stars) { s.v = eq(s[0], s[1]); P.push(s.v.x * FAR, s.v.y * FAR, s.v.z * FAR); Mg.push(s[2]); Co.push(...bv(s[3])); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('mag', new THREE.Float32BufferAttribute(Mg, 1)); g.setAttribute('col', new THREE.Float32BufferAttribute(Co, 3)); const pt = new THREE.Points(g, ptMat()); pt.frustumCulled = false; field.add(pt);
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); await Promise.all([['chair', -.75, -1.75, 2.9], ['stool', .1, -1.95, .4]].map(([n, x, z, ry]) => L.loadAsync('assets/nightshift/kept/009/models/' + n + '.glb').then(({ scene: o }) => { o.position.set(x, 0, z); o.rotation.y = ry; o.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; if (m.material.name === 'wood') m.material = M({ color: 0x9a6238, roughness: .6 }); } }); scene.add(o); }).catch(() => {})));
  // face the moon if it's up, the sun if it's day, and otherwise south
  place(); const m = BODIES[0], s = BODIES[1], d = m.w.y > .1 ? m.w : s.w.y > .05 ? s.w : V(0, .3, 1); aim(d); tYaw += cam.aspect < .8 ? .12 : .3; tPitch = clamp(tPitch, .2, .62); yaw = tYaw; pitch = tPitch;
  document.documentElement.classList.add('rf-ready'); window.RF.ready = window.READY = true; if (!Q.has('hold')) show('', [s.w.y > .02 ? 'This is the sky over Boston, right now. The stars are out. You just can’t see them for the sun.' : 'This is the sky over Boston, right now. Touch anything in it.']);
  let last = performance.now(); const f = t => { const dt = Math.min(.1, (t - last) / 1000); last = t; if (window.RF.hold) return; step(dt, t / 1000); requestAnimationFrame(f); }; requestAnimationFrame(f);
})().catch(e => { console.error(e); $('rf-hint').textContent = 'The hatch is stuck. Try it again.'; });

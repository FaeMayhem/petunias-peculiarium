/* Where the snail is (24 Dec 2026). It goes once round the room every night, from four in the afternoon until seven in the morning by
   Boston winter time (it doesn't put its clock forward in the spring), and sleeps on the wall by the board the rest of the time.
   Nothing is stored: everybody who looks at the same moment sees it in the same place. It really is about as fast as a garden snail. */
export const START = Date.parse('2026-12-24T21:00:00Z'), DAY = 864e5, AWAKE = 54000, MEAL = 3600, BITES = 6;   // seconds up, seconds eating, bites a night
export const LEN = .066;                                                                                       // a snail, stretched out, in metres

/* The way round, face by face: [face, [[along, up], ...]]. Floor points are [x, z]; left and right wall points are [z, y]; back wall points are [x, y].
   It keeps clear of the coats, the clock, the ladder, the cupboard and the doors. The room is 4 x 3.6 x 2.7, with 0,0,0 in the middle of the floor. */
const WAY = [
  ['left', [[-1.27, 1.36], [-1.25, 1.62], [-1.19, 1.86], [-1.06, 2.0], [-.952, 2.02], [-.86, 2.03], [-.79, 2.12], [-.80, 2.28], [-.97, 2.40], [-1.3, 2.44], [-1.55, 2.38], [-1.8, 2.40]]],
  ['back', [[-2, 2.40], [-1.7, 2.41], [-1.2, 2.50], [-.7, 2.40], [-.1, 2.36], [.35, 2.47], [.8, 2.50], [1.3, 2.38], [1.7, 2.42], [2, 2.45]]],
  ['right', [[-1.8, 2.45], [-1.45, 2.47], [-1.0, 2.36], [-.62, 2.38], [-.3, 2.34], [-.06, 2.12], [.07, 1.75], [.06, 1.35], [.085, 1.0], [.07, .6], [.075, .25], [.07, 0]]],
  ['floor', [[2, .07], [1.8, .10], [1.5, .42], [1.05, .62], [.62, .98], [.15, 1.08], [-.35, 1.22], [-.85, 1.0], [-1.12, .55], [-1.02, .12], [-1.25, -.35], [-1.35, -.8], [-1.62, -1.1], [-2, -1.16]]],
  ['left', [[-1.16, 0], [-1.17, .3], [-1.22, .7], [-1.25, 1.02], [-1.27, 1.36]]]];
const FACE = { left: { n: [1, 0, 0], at: (a, b) => [-2, b, a] }, right: { n: [-1, 0, 0], at: (a, b) => [2, b, a] }, back: { n: [0, 0, 1], at: (a, b) => [a, b, -1.8] }, floor: { n: [0, 1, 0], at: (a, b) => [a, 0, b] } };
/* what sticks out of the walls: skirting, matchboard, the rail, and the board with its frame and its notes */
function relief(f, a, y) { if (f === 'floor') return 0; let h = y < .13 ? .025 : y < 1.0 ? .009 : y < 1.08 ? .05 : 0;
  if (f === 'left' && a > -1.016 && a < .776 && y > 1.085 && y < 2.236) h = a > -.97 && a < .73 && y > 1.13 && y < 2.19 ? .021 : .037; return h; }
const STEP = .004; let P = [], N = [], T = [], F = [], D = [0], H = [];
{ for (const [f, q] of WAY) { const g = (i, k) => q[Math.max(0, Math.min(q.length - 1, i))][k];
    for (let i = 0; i < q.length - 1; i++) { const n = Math.max(1, Math.round(Math.hypot(g(i + 1, 0) - g(i, 0), g(i + 1, 1) - g(i, 1)) / STEP));
      for (let j = 0; j < n; j++) { const u = j / n, c = k => { const [p0, p1, p2, p3] = [g(i - 1, k), g(i, k), g(i + 1, k), g(i + 2, k)]; return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3); };
        const a = c(0), b = c(1), h = relief(f, a, b), w = FACE[f].at(a, b), m = FACE[f].n; P.push(w.map((v, k) => v + m[k] * h)); H.push([h, w]); N.push(m); F.push(f); } } }
}
const n = P.length, unit = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); };
const soften = (A, r) => { const s = [0, 0, 0], o = []; for (let j = -r; j <= r; j++) for (let k = 0; k < 3; k++) s[k] += A[(j + n) % n][k]; for (let i = 0; i < n; i++) { o.push(s.map(v => v / (2 * r + 1))); for (let k = 0; k < 3; k++) s[k] += A[(i + r + 1) % n][k] - A[(i - r + n) % n][k]; } return o; };
export const SURFACE = P, FACING = N;                            // where the trail lies: right on the wall, corners and all
{ let p = H.map(([, w], i) => { let h = 0; for (let j = -6; j <= 6; j++) { const k = (i + j + n) % n; if (F[k] === F[i]) h = Math.max(h, H[k][0]); } return w.map((v, k) => v + N[i][k] * h); }); for (let i = 0; i < 2; i++) p = soften(p, 4); let m = N; for (let i = 0; i < 2; i++) m = soften(m, 5);          // the snail itself bends round corners, and bridges what's too small to climb into
  const t = p.map((_, i) => unit(p[(i + 1) % n].map((v, k) => v - p[(i - 1 + n) % n][k]))); T = t;
  N = m.map((v, i) => { const d = v[0] * t[i][0] + v[1] * t[i][1] + v[2] * t[i][2]; return unit(v.map((x, k) => x - d * t[i][k])); }); P = p;
  for (let i = 1; i <= n; i++) D.push(D[i - 1] + Math.hypot(...P[i % n].map((v, k) => v - P[i - 1][k]))); }
export const LONG = D[n];
const find = d => { let a = 0, b = n; while (b - a > 1) { const c = (a + b) >> 1; D[c] <= d ? a = c : b = c; } return a; };
export const indexAt = d => find(((d % LONG) + LONG) % LONG);
/* the place, the way it's facing and which way is up, d metres along */
export function at(d) { d = ((d % LONG) + LONG) % LONG; const i = find(d), j = (i + 1) % n, u = (d - D[i]) / (D[i + 1] - D[i] || 1), mix = A => A[i].map((v, k) => v + (A[j][k] - v) * u); return { p: mix(P), t: mix(T), n: mix(N), face: F[i] }; }

/* Four minutes going and one minute stopped to look about, and an hour at the note. */
const going = x => Math.floor(x / 300) * 240 + Math.min(240, x % 300);
export const SPEED = LONG / going(AWAKE - MEAL);
const EDGE = (() => { for (let i = 0; i < n; i++) if (F[i] === 'left' && P[i][2] > -.921) return D[i]; })() - LEN * .5 + .002;      // where it is when its mouth gets to the edge of the note
const MEALTIME = (() => { let a = 0, b = AWAKE; while (b - a > .5) { const c = (a + b) / 2; going(c) * SPEED < EDGE ? a = c : b = c; } return Math.ceil(b); })();
export function when(ms) { const u = ms - START, night = Math.floor(u / DAY), x = (u - night * DAY) / 1000, up = night >= 0 && x < AWAKE, eating = up && x >= MEALTIME && x < MEALTIME + MEAL;
  const w = Math.min(x, AWAKE), m = w < MEALTIME ? w : eating ? MEALTIME : w - MEAL, d = night < 0 ? 0 : going(m) * SPEED;
  const part = night < 0 ? 0 : x < MEALTIME ? 0 : Math.min(1, (x - MEALTIME) / MEAL);
  // up: is it awake; out: how far out of its shell, 0 to 1; trail: how much of last night's trail is left
  return { night, up, eating, d, looking: up && !eating && m % 300 >= 240, out: up ? Math.max(0, Math.min(1, x / 90, (AWAKE - x) / 90)) : 0, bites: night < 0 ? 0 : night * BITES + Math.floor(part * BITES + 1e-6),
    trail: night < 0 ? 0 : up ? 1 : Math.max(0, 1 - (x - AWAKE) / (86400 - AWAKE)) }; }

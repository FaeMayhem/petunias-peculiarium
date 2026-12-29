/* The arithmetic of the bells (24 Dec 2026). Twelve bells can be rung in 479,001,600 different orders. This is plain changes, the oldest way
   of going through them all: one pair of neighbours changes places each time, and no order ever comes round twice.
   Nothing is stored and nobody has to remember where they'd got to. The row for any moment is worked out from the clock.
   At this pace (two rows in five seconds, as twelve bells are really rung) it takes 13,860 days exactly. */
export const N = 12, ROWS = 479001600, START = Date.parse('2026-12-24T20:30:00Z'), PULL = 5, BLOW = .2, END = START + ROWS / 2 * PULL * 1000;
/* Row k as a list of bells in the order they strike; 1 is the smallest. Row 0 is rounds, 1 to 12. The treble goes in and out among the
   others, and each time it gets to an end and waits, the next bell up takes one step of a slower journey of the same kind. */
export function row(k, n = N) {
  let f = 1; for (let i = 2; i <= n; i++) f *= i;
  if (k < 0 || k >= f) k = 0; const at = []; for (let s = n; s >= 1; s--) { const q = Math.floor(k / s); at[s] = q % 2 ? s - 1 - k % s : k % s; k = q; }
  const r = []; for (let s = 1; s <= n; s++) r.splice(at[s], 0, n + 1 - s); return r;
}
export const rowAt = t => Math.floor((t - START) / 1000 / PULL) * 2 + ((t - START) / 1000 % PULL >= 2.6 - 1e-9 ? 1 : 0);
/* When row k's p'th blow falls (p from 0), in ms. There's one blow's rest before every other row: ringers leave it, and you can hear it. */
export const blow = (k, p) => START + (Math.floor(k / 2) * PULL + (k % 2 ? 2.6 : .2) + p * BLOW) * 1000;
/* Bell b makes a move of its own once in every so many rows. In between it's only moved by quicker ones. The twelfth never does. */
export const every = b => { let p = 1; for (let i = 0; i < b - 1; i++) p *= N - i; return b < N ? p : Infinity; };
export function nextMove(b, k) { const e = every(b); if (e === Infinity) return -1; let q = (Math.floor(Math.max(0, k) / e) + 1) * e; if (q % (e * (N + 1 - b)) === 0) q += e; return q < ROWS ? q : -1; }
/* Where a bell's rope is at a moment: 0 at rest in the hand, a dip as it's pulled, 1 when the bell has swung right over and taken it up.
   Even rows send it up and odd rows bring it down again. */
const KEY = [[0, 0], [.1, -.05], [.28, -.36], [.4, -.16], [.56, .42], [.76, .9], [.9, .99], [1, 1]];
const curve = f => { let i = 1; while (i < KEY.length - 1 && KEY[i][0] < f) i++; const p = j => KEY[Math.min(KEY.length - 1, Math.max(0, j))], a = p(i - 1), b = p(i), h = b[0] - a[0], u = (f - a[0]) / h, m = j => (p(j + 1)[1] - p(j - 1)[1]) / ((p(j + 1)[0] - p(j - 1)[0]) || 1);
  const u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * a[1] + (u3 - 2 * u2 + u) * h * m(i - 1) + (3 * u2 - 2 * u3) * b[1] + (u3 - u2) * h * m(i); };
let memo = [], memoK = -9;
export function pull(t, b) { if (t < START - 2000 || t > END + 2000) return 0; const k0 = rowAt(t);
  if (memoK !== k0) { memoK = k0; memo = []; for (let k = k0 - 1; k <= k0 + 1; k++) memo.push(k >= 0 && k < ROWS ? row(k) : null); }
  for (let j = 2; j >= 0; j--) { const k = k0 - 1 + j, r = memo[j]; if (!r) continue; const f = (t - (blow(k, r.indexOf(b)) - 1150)) / 1850; if (f < 0) continue; const g = Math.min(1, f); return k % 2 ? curve(1 - g) : curve(g); }
  return k0 <= 0 ? 0 : k0 % 2 ? 1 : 0; }

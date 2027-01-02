"""The two automatons' hearts, from real recordings (2 Jan 2027; Marie downloaded them, all Creative Commons 0 on Freesound).

    python3 tools/heart_clips.py <folder with the originals> <folder to write to>      writes nancy.mp3, verdigris.mp3 and hearts.json

Nancy (receptionist, the surgery): 831630, a real heart through a home-made stethoscope, a little quicker than it was (80 a minute).
Madame Verdigris (fortune teller, the astrology room): 213181, another real heart, each beat lifted out and set down slower (50 a minute), with one tick of an old alarm clock (171043) let go just before the first sound and one just before the second.
A heart is nearly all under 120 Hz, which a phone's speaker can't play. So each carries a little of its own overtones, made from the beat itself by bending it gently, between 130 and 700 Hz.
Both are loops, with half a second of their own other end at each side, as in weather_clips.py."""
import sys, os, glob, json, subprocess
import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks, resample
SR = 48000; PAD = .5; SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); INFO = {}
def load(n): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', glob.glob(os.path.join(SRC, '*%d*' % n))[0], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32).astype(float)
band = lambda a, lo, hi, n=3: sosfiltfilt(butter(n, [lo, hi], 'band', fs=SR, output='sos'), a)
env = lambda a, hz=12: np.sqrt(sosfiltfilt(butter(2, hz, fs=SR, output='sos'), a * a).clip(0))
rms = lambda a: float(np.sqrt((a * a).mean()))
def body(a, more=1.):
    """the heart itself, quiet between its sounds, with overtones a small speaker can play"""
    x = band(a, 32, 260); x /= np.quantile(np.abs(x), .995); e = env(x); x = x * (e / (e + .07)) ** 1.5
    y = np.tanh(2.6 * x + .5) - np.tanh(.5); h = band(y, 130, 700); h *= .6 * more / np.quantile(np.abs(h), .995); return .5 * x + h
def firsts(a):
    """where each beat's first sound begins: of two sounds close together, the one after the longer wait"""
    e = env(band(a, 30, 200)); p, _ = find_peaks(e, height=.25 * np.quantile(e, .99), distance=int(.2 * SR)); g = np.diff(p); return np.array([p[i] for i in range(1, len(p) - 1) if g[i - 1] > g[i]])
def save(name, loop, kb=80):
    p = int(PAD * SR); loop = np.tanh(loop * 1.05) * .92; a = np.concatenate([loop[-p:], loop, loop[:p]])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '%dk' % kb, os.path.join(OUT, name + '.mp3')], input=a.astype(np.float32).tobytes(), check=True)
    INFO[name] = {'loop': [PAD / 2, PAD / 2 + len(loop) / SR]}; print('%-9s %5.1f s  peak %.2f  above 250 Hz %.4f' % (name, len(loop) / SR, np.abs(loop).max(), rms(band(np.tile(loop, 2), 250, 8000))))

# Nancy
a = load(831630); a = resample(a, int(len(a) / 1.13)); f = firsts(a); d = np.diff(f) / SR; print('Nancy beats', len(f), 'every', np.round(d, 2))
ok = np.abs(d - np.median(d)) < .2 * np.median(d); q_ = env(band(a, 30, 260)); cut = [q_[k - int(.08 * SR):k + int(.66 * SR)] for k in f[:-1]]; mid = np.median(cut, 0); bad = [float(np.abs(c_ - mid).mean() / mid.mean()) for c_ in cut]      # the cleanest run of ten beats: nearest to the usual beat, no breath or rub
best = min(((i, i + 10) for i in range(len(f) - 10) if ok[i:i + 10].all()), key=lambda q: np.mean(bad[q[0]:q[1]]) + .5 * max(bad[q[0]:q[1]])); i, j = f[best[0]] - int(.12 * SR), f[best[1]] - int(.12 * SR)
b = body(a); x = int(.06 * SR); L = b[i:j].copy(); w = np.linspace(0, 1, x); L[:x] = L[:x] * w + b[j:j + x] * (1 - w); save('nancy', L); print('   ', best[1] - best[0], 'beats,', round(60 * (best[1] - best[0]) / ((j - i) / SR)), 'a minute')

# Madame Verdigris
a = load(213181); f = firsts(np.concatenate([np.zeros(SR // 2), a])) - SR // 2; pk = find_peaks(env(band(a, 30, 200)), height=.25 * np.quantile(env(band(a, 30, 200)), .99), distance=int(.2 * SR))[0]; print('MV sounds at', np.round(pk / SR, 2), 'firsts', np.round(f / SR, 2))
b = body(a, .9); c = load(171043); t = band(c, 900, 12000); te = env(t, 90); tp = find_peaks(te, height=.4 * np.quantile(te, .995), distance=int(.12 * SR))[0]; tp = tp[(tp > SR) & (tp < len(t) - SR)]
h = te[tp]; good = tp[np.abs(h / np.median(h) - 1) < .25]; gap = int(1.2 * SR); beats = [k for k in f if k > .1 * SR and k + .72 * SR < len(b)]; n = 10; V = np.zeros(n * gap + SR); rn = np.random.default_rng(4)
def tick(k, g):
    s = t[k - int(.012 * SR):k + int(.075 * SR)].copy(); m = len(s); s[:200] *= np.linspace(0, 1, 200); q = int(.05 * SR); s[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 2; return s * g / np.abs(s).max()
for k in range(n):
    s0 = beats[k % len(beats)]; u = b[s0 - int(.1 * SR):s0 + int(.62 * SR)].copy(); m = int(.05 * SR); u[:m] *= np.linspace(0, 1, m); u[-3 * m:] *= np.linspace(1, 0, 3 * m); at = int((.14 + k * 1.2) * SR); V[at:at + len(u)] += u
    sec = [p for p in pk if .15 * SR < p - s0 < .45 * SR]; sec = (sec[0] - s0) if sec else int(.29 * SR)
    for off, g, par in ((0, .17, 0), (sec, .1, 1)):
        q = good[par::2]; s = tick(int(q[rn.integers(len(q))]), g * rn.uniform(.9, 1.08)); z = at + int(.1 * SR) + off - int(.055 * SR); V[z:z + len(s)] += s
L = V[:n * gap]; L[:SR] += V[n * gap:]; save('verdigris', L); print('   ', len(beats), 'different beats, ticks', len(good))
json.dump(INFO, open(os.path.join(OUT, 'hearts.json'), 'w'), indent=1)

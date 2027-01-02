"""The weather at the windows, from real recordings (2 Jan 2027, Marie: "this needs to sound like rain and wind... somewhat realistic"; she downloaded them).

    python3 tools/weather_clips.py <folder with the originals> [clip ...]      (all of them, or only the clips named) writes assets/house3d/weather/*.mp3 and clips.json

All are Creative Commons 0 on Freesound (the number is the start of each file's name); the originals are in Drive, Petunia's Peculiarium, Sound effects.
Loops are crossfaded into themselves and carry half a second of their own other end at each side, so the page can loop between two inner points and no encoder's padding is ever heard.
A phone's speaker gives almost nothing under 250 Hz, so every clip is levelled by what is left above that: a loop's loudness there is .1 (root mean square, 1 is full), a thunderclap's loudest half second .25."""
import sys, os, glob, json, subprocess
import numpy as np
SR = 48000; SRC = sys.argv[1]; ONLY = sys.argv[2:]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/house3d/weather'); os.makedirs(OUT, exist_ok=True); PAD = .5; INFO = json.load(open(os.path.join(OUT, 'clips.json'))) if ONLY else {}
LOOPS = {  # name: (number, from, loop length, crossfade, take away below this many Hz)
    'street': (630424, 20, 24, 3, 120),      # pouring rain, heard at an open window
    'sill': (394940, 16, 22, 3, 120),        # drops, close, on a window sill
    'glass': (869851, 10, 20, 3, 100),       # gentle rain on a pane
    'driven': (866354, 18.3, 9, 1.8, 100),   # a storm throwing it at a shut window
    'gust': (574556, 58, 34, 4, 50),         # small gusts, heard from inside
    'howl': (117610, 6, 44, 4, 50)}          # wind howling through a bedroom window
SHOTS = {'near': (505113, 12.4), 'mid': (397952, 15), 'far': (367702, 26),
         'strike1': (437243, 12.3), 'strike2': (840628, 11), 'strike3': (347853, 14)}      # thunder: number, how long to keep from its beginning (a bird flies off 13 s into the near one)


def load(num, hp):
    f = glob.glob(os.path.join(SRC, '*%d*' % num))[0]; ch = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'json', f]))['streams'][0]['channels']
    mono = 'pan=mono|c0=.5*c0+.5*c1' if ch >= 2 else 'anull'
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-af', '%s,highpass=f=%d' % (mono, hp), '-ar', str(SR), '-f', 'f32le', '-']), np.float32).astype(np.float64)
def phone(a): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'highpass=f=250,highpass=f=250', '-f', 'f32le', '-'], input=a.astype(np.float32).tobytes(), stdout=subprocess.PIPE).stdout, np.float32).astype(np.float64)
rms = lambda a: float(np.sqrt((a ** 2).mean())); win = lambda a, s: np.sqrt(np.convolve(a ** 2, np.ones(int(s * SR)) / int(s * SR), 'same'))
def soft(a, top=.9): k = np.abs(a) > top * .7; b = a.copy(); b[k] = np.sign(a[k]) * (top * .7 + top * .3 * np.tanh((np.abs(a[k]) - top * .7) / (top * .3))); return b
def save(name, a, kb):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '%dk' % (80 if kb > 72 else 64), os.path.join(OUT, name + '.mp3')], input=a.astype(np.float32).tobytes(), check=True)


for name, (num, t0, L, X, hp) in LOOPS.items():
    if ONLY and name not in ONLY: continue
    a = load(num, hp); n, x = int(L * SR), int(X * SR); a = a[int(t0 * SR):int(t0 * SR) + n + x]; assert len(a) == n + x, (name, len(a) / SR)
    if name in ('sill', 'driven'): e = win(a, 4 if name == 'sill' else 2); a = a * (rms(a) / np.maximum(e, 1e-5)) ** .8      # these grow or fade as they go: evened out, slowly
    r = np.sin(np.linspace(0, np.pi / 2, x)); b = a[:n].copy(); b[:x] = a[:x] * r + a[n:] * r[::-1]
    b *= .1 / rms(phone(np.tile(b, 2))[n:]); b = soft(b); p = int(PAD * SR); save(name, np.concatenate([b[-p:], b, b[:p]]), 72)
    h = phone(b); g = np.array([rms(h[i:i + 480]) for i in range(0, n - 480, 480)]); INFO[name] = {'loop': [PAD / 2, PAD / 2 + L], 'from': num}
    print('%-7s %4.0f s  peak %.2f  grain %.1f dB  swell %.1f dB' % (name, L, np.abs(b).max(), 20 * np.log10(np.quantile(g, .9) / np.quantile(g, .2)), 20 * np.log10(np.quantile(win(h, 1)[SR:-SR], .95) / np.quantile(win(h, 1)[SR:-SR], .1))))
for name, (num, L) in SHOTS.items():
    if ONLY and name not in ONLY: continue
    a = load(num, 45); e = win(a, .05); i = max(0, int(np.argmax(e > .12 * e.max())) - int(.06 * SR)); a = a[i:i + int(L * SR)]; f = int(.012 * SR); a[:f] *= np.linspace(0, 1, f); q = int(min(6, L * .4) * SR); a[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 2
    a = soft(a * .25 / win(phone(a), .5).max()); save(name, a, 80); INFO[name] = {'from': num}; print('%-7s %4.1f s  peak %.2f  began at %.2f' % (name, len(a) / SR, np.abs(a).max(), i / SR))
json.dump(INFO, open(os.path.join(OUT, 'clips.json'), 'w'), indent=1)
if ONLY and 'cloth' not in ONLY: sys.exit()
a = load(448975, 60); e = win(phone(a), .12); cuts = []                       # the velvet: six single flaps of a rug, each its own piece of one clip
for i in np.argsort(-e):
    if len(cuts) == 6: break
    if .3 * SR < i < len(a) - .6 * SR and all(abs(i - c) > .9 * SR for c in cuts): cuts.append(int(i))
out = []
for c in sorted(cuts): s = a[c - int(.22 * SR):c + int(.5 * SR)].copy(); w = np.ones(len(s)); k = int(.1 * SR); w[:k] = np.linspace(0, 1, k); m = int(.3 * SR); w[-m:] = np.cos(np.linspace(0, np.pi / 2, m)) ** 2; s *= w; s *= .12 / win(phone(s), .2).max(); out += [soft(s), np.zeros(int(.28 * SR))]
save('cloth', np.concatenate(out), 64); INFO['cloth'] = {'pieces': 6, 'each': 1.0, 'from': 448975}; json.dump(INFO, open(os.path.join(OUT, 'clips.json'), 'w'), indent=1); print('cloth   6 flaps')
os.system('ls -la %s | awk \'{print $5,$9}\'' % OUT)

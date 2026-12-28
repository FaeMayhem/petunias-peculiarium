"""Kumar Method scene render: plates + red IM Fell captions -> 30s vertical video (28 Dec 2026).
Usage: python3 render_scenes.py <audio.mp3>   (the mastered petunia-kumar-30s.mp3 from Drive)
Needs plates/ from make_plates.py and IM Fell English + IM Fell English SC installed
(fontconfig; woff2 from @fontsource converts with fontTools). Scene durations match
that audio exactly -- change both together or not at all."""
import subprocess, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, 'plates', n)
W = os.path.join(HERE, 'work'); os.makedirs(W, exist_ok=True)
AUDIO = sys.argv[1]
FT = os.path.expanduser('~/.fonts/imfell.ttf'); FSC = os.path.expanduser('~/.fonts/imfell-sc.ttf')
RED = '0xD81F26'

def cap(name, text):
    p = os.path.join(W, name + '.txt'); open(p, 'w').write(text); return p

def dt(tf, a, b, sz, y, font):
    return (f"drawtext=fontfile={font}:textfile={tf}:fontsize={sz}:fontcolor={RED}:borderw=5:"
            f"bordercolor=black@0.85:shadowx=0:shadowy=6:shadowcolor=black@0.5:"
            f"x=(w-text_w)/2:y={y}:line_spacing=14:enable='between(t,{a},{b})'")

# (duration, plate, kind, [(caption, from, to, fontsize, y, font)])
SC = [
 (5.88, 'K-front.png',    'line', [('My name is\nPetunia Pickman.', 0, 2.95, 88, 1400, FT),
                                   ('I am a Victorian\nanatomist.', 2.95, 5.88, 88, 1400, FT)]),
 (1.00, 'K-front.png',    'stab', [('Anatomist.', 0, 1.0, 160, 1340, FSC)]),
 (3.56, 'K-quarterR.png', 'line', [('I am 203 years old.', 0, 3.56, 88, 1400, FT)]),
 (1.00, 'K-front.png',    'stab', [('203.', 0, 1.0, 300, 1280, FSC)]),
 (3.24, 'K-quarterL.png', 'line', [('I am going to\nsteal your jobs.', 0, 3.24, 88, 1400, FT)]),
 (1.00, 'K-back.png',     'stab', [('Your jobs.', 0, 1.0, 160, 1340, FSC)]),
 (6.36, 'K-quarterR.png', 'line2',[('Wellness girls have\na morning routine.', 0, 3.3, 84, 1400, FT),
                                   ('I have a bone saw.', 3.3, 6.36, 96, 1400, FT)]),
 (1.00, 'K-front.png',    'stab', [('A bone saw.', 0, 1.0, 150, 1340, FSC)]),
 (1.96, 'K-back.png',     'line', [('You have been warned.', 0, 1.96, 80, 1430, FT)]),
 (2.30, None,             'card', [('You have\nbeen warned.', 0, 2.3, 175, '(h-text_h)/2', FSC)]),
 (2.92, 'K-wide.png',     'outro',[('please follow me anyway.', 0, 2.92, 74, 1620, FT)]),
]

files = []
for i, (dur, plate, kind, caps) in enumerate(SC):
    n = int(round(dur * 30)); out = os.path.join(W, f'{i:02d}.mp4'); tmp = out + '.t.mp4'
    texts = ','.join(dt(cap(f'c{i}_{j}', t), a, b, sz, y, font)
                     for j, (t, a, b, sz, y, font) in enumerate(caps))
    if kind == 'card':
        cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i',
               f'color=black:s=1080x1920:r=30:d={dur}', '-vf', texts,
               '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', tmp]
    else:
        Z = {'line':  "zoompan=z='min(1.0+0.0013*on,1.16)':x='iw/2-(iw/zoom)/2':y='ih/2.6-(ih/zoom)/2.6'",
             'line2': "zoompan=z='min(1.05+0.0013*on,1.2)':x='iw/2-(iw/zoom)/2':y='ih/2.8-(ih/zoom)/2.8'",
             'stab':  "zoompan=z='max(1.22-0.008*on,1.08)':x='iw/2-(iw/zoom)/2':y='ih/3-(ih/zoom)/3'",
             'outro': "zoompan=z='max(1.12-0.0012*on,1.0)':x='iw/2-(iw/zoom)/2':y='ih/2-(ih/zoom)/2'"}[kind]
        vf = f"{Z}:d={n}:s=1080x1920:fps=30"
        if kind == 'stab': vf += ",drawbox=t=fill:color=white@0.55:enable='lt(t,0.1)'"
        vf += ',' + texts
        if kind == 'outro': vf += f",fade=t=out:st={dur-0.7}:d=0.7"
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', P(plate), '-vf', vf,
               '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
               '-r', '30', '-frames:v', str(n), tmp]
    subprocess.run(cmd, check=True); os.rename(tmp, out); files.append(out)
    print(i, kind, 'ok')

cc = os.path.join(W, 'concat.txt')
open(cc, 'w').write('\n'.join(f"file '{os.path.basename(f)}'" for f in files))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', cc,
                '-c', 'copy', os.path.join(W, 'silent.mp4')], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(W, 'silent.mp4'), '-i', AUDIO,
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-shortest', os.path.join(HERE, 'petunia-kumar-video.mp4')], check=True)
print('petunia-kumar-video.mp4 done')

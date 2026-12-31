"""python3 tools/glb_small.py file.glb ...   makes a 3D model light for phones: its pictures as JPEG, its shapes packed by gltfpack (PEC_GLTFPACK, or the one in /home/claude/scratch/three170)."""
import sys, json, struct, io, os, subprocess
from PIL import Image
for f in sys.argv[1:]:
    b = open(f, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l]); body = b[28 + l:]; new = {im['bufferView']: im for im in j.get('images', []) if 'bufferView' in im}; out = b''
    for n, v in enumerate(j['bufferViews']):
        d = body[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        if n in new:
            im = Image.open(io.BytesIO(d))
            if im.mode in ('RGB', 'L') or im.getextrema()[-1][0] == 255: q = io.BytesIO(); im.convert('RGB').save(q, 'JPEG', quality=86); d = q.getvalue(); new[n]['mimeType'] = 'image/jpeg'
        out += b'\0' * (-len(out) % 4); v['byteOffset'] = len(out); v['byteLength'] = len(d); out += d
    out += b'\0' * (-len(out) % 4); j['buffers'][0]['byteLength'] = len(out); t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4); tmp = f + '.tmp.glb'
    open(tmp, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + out)
    subprocess.run([os.environ.get('PEC_GLTFPACK', '/home/claude/scratch/three170/node_modules/.bin/gltfpack'), '-i', tmp, '-o', f, '-cc', '-kn', '-km', '-kv'], check=True); os.remove(tmp); print(f, len(b) // 1024, '->', os.path.getsize(f) // 1024, 'KB')

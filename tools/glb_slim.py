#!/usr/bin/env python3
"""Smaller pictures inside a turntable model: python3 tools/glb_slim.py <most pixels across> a.glb b.glb ...   (opaque ones become JPEG)"""
import sys, json, struct, io
from PIL import Image
most = int(sys.argv[1])
for f in sys.argv[2:]:
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]; views = j['bufferViews']; parts = [data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in views]
    for i in j.get('images', []):
        im = Image.open(io.BytesIO(parts[i['bufferView']])); im.load(); out = io.BytesIO()
        if 'A' in im.getbands() and im.getchannel('A').getextrema()[0] == 255: im = im.convert('RGB')
        if max(im.size) > most: im = im.resize([max(1, round(s * most / max(im.size))) for s in im.size], Image.LANCZOS)
        if 'A' in im.getbands(): im.save(out, 'PNG', optimize=True); i['mimeType'] = 'image/png'
        else: im.convert('RGB').save(out, 'JPEG', quality=88, subsampling=0); i['mimeType'] = 'image/jpeg'
        if len(out.getvalue()) < len(parts[i['bufferView']]): parts[i['bufferView']] = out.getvalue()
        else: i['mimeType'] = 'image/png' if parts[i['bufferView']][:4] == b'\x89PNG' else 'image/jpeg'
    body = b''
    for v, p in zip(views, parts): v['byteOffset'] = len(body); v['byteLength'] = len(p); body += p + b'\0' * (-len(p) % 4)
    j['buffers'] = [{'byteLength': len(body)}]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(f, 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(t) + len(body)) + struct.pack('<II', len(t), 0x4e4f534a) + t + struct.pack('<II', len(body), 0x4e4942) + body); print(f, len(b) // 1000, '->', (28 + len(t) + len(body)) // 1000, 'KB')

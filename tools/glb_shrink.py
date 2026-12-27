"""Shrink the pictures inside a .glb (27 Dec 2026). The props exporter bakes one 512px PNG per textured material, and a prop
   with many materials comes out at several MB of mostly repeated wood grain. This re-encodes every image as a small JPEG
   (or PNG where it has transparency) and rewrites the binary buffer. Geometry is untouched.
     python3 tools/glb_shrink.py assets/3d/foo.glb [more.glb ...] [--px 256] [--q 78]"""
import sys, json, struct, io
from PIL import Image

def shrink(path, px=256, q=78):
    b = open(path, 'rb').read()
    assert b[:4] == b'glTF'
    jl = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + jl])
    bl = struct.unpack('<I', b[20 + jl:24 + jl])[0]; bin_ = b[28 + jl:28 + jl + bl]
    bvs = j['bufferViews']; imgs = j.get('images', [])
    if not imgs: return
    # which buffer views belong to images (replaced), which are everything else (copied as they are)
    img_bv = {im['bufferView'] for im in imgs if 'bufferView' in im}
    out = bytearray(); newbv = []
    def put(data):
        while len(out) % 4: out.append(0)
        off = len(out); out.extend(data); return off
    for i, bv in enumerate(bvs):
        if i in img_bv: newbv.append(None); continue
        nb = json.loads(json.dumps(bv))
        mo = (bv.get('extensions') or {}).get('EXT_meshopt_compression')
        if mo:   # a meshopt view: the bytes live where the extension says, not at the view's own offset (which has none)
            d = bin_[mo.get('byteOffset', 0):][:mo['byteLength']]
            nb['extensions']['EXT_meshopt_compression']['byteOffset'] = put(d)
        else:
            d = bin_[bv.get('byteOffset', 0):][:bv['byteLength']]
            nb['byteOffset'] = put(d)
        newbv.append(nb)
    before = sum(bvs[i]['byteLength'] for i in img_bv); after = 0
    for im in imgs:
        bv = bvs[im['bufferView']]; d = bin_[bv.get('byteOffset', 0):][:bv['byteLength']]
        pic = Image.open(io.BytesIO(d)); pic.load()
        alpha = pic.mode in ('RGBA', 'LA') and pic.getchannel('A').getextrema()[0] < 255
        if max(pic.size) > px: pic = pic.resize((px, max(1, pic.size[1] * px // pic.size[0])) if pic.size[0] >= pic.size[1] else (max(1, pic.size[0] * px // pic.size[1]), px), Image.LANCZOS)
        buf = io.BytesIO()
        if alpha: pic.save(buf, 'PNG', optimize=True); im['mimeType'] = 'image/png'
        else: pic.convert('RGB').save(buf, 'JPEG', quality=q); im['mimeType'] = 'image/jpeg'
        nd = buf.getvalue(); after += len(nd)
        newbv[im['bufferView']] = { 'buffer': 0, 'byteOffset': put(nd), 'byteLength': len(nd) }
    while len(out) % 4: out.append(0)
    j['bufferViews'] = newbv; j['buffers'][0]['byteLength'] = len(out)
    js = json.dumps(j, separators=(',', ':')).encode()
    while len(js) % 4: js += b' '
    glb = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out)
    open(path, 'wb').write(glb)
    print('%s: images %d KB -> %d KB, file %d KB' % (path, before // 1024, after // 1024, len(glb) // 1024))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    px = int(sys.argv[sys.argv.index('--px') + 1]) if '--px' in sys.argv else 256
    q = int(sys.argv[sys.argv.index('--q') + 1]) if '--q' in sys.argv else 78
    for p in args: shrink(p, px, q)

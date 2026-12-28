# Celandine Cunning, ghost sticker: same body and face set as Petunia and Atticus.
# Her signature: a plant-dyed walnut-brown kerchief knotted at the side with a sprig of celandine
# tucked in, honey hair escaping underneath, and a moss-green fringed shawl pinned with a gold brooch.
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/vid/celandine'
os.makedirs(OUT, exist_ok=True)

BODY = '''  <!-- body -->
  <path d="M60 36C38 36 26 54 26 76v52c6-6 10-6 14 0s10 6 14 0 10-6 14 0 10 6 14 0 8-6 12 0V76C94 54 82 36 60 36z" fill="#f4f0e4" stroke="#2a211b" stroke-width="3" stroke-linejoin="round"/>
  <path d="M36 62c4-9 11-14 18-15" fill="none" stroke="#fff" stroke-width="3" opacity=".8"/>
'''
FACES = {
 'normal': '<ellipse cx="47" cy="78" rx="6" ry="9" fill="#1b1512"/><ellipse cx="73" cy="78" rx="6" ry="9" fill="#1b1512"/><ellipse cx="60" cy="98" rx="5" ry="6" fill="#1b1512"/>',
 'happy': '<path d="M40 80q7-10 14 0M66 80q7-10 14 0" fill="none" stroke="#1b1512" stroke-width="3.6" stroke-linecap="round"/><path d="M51 94q9 10 18 0z" fill="#1b1512" stroke="#1b1512" stroke-width="2" stroke-linejoin="round"/><ellipse cx="38" cy="92" rx="5" ry="3" fill="#f3b0a8" opacity=".8"/><ellipse cx="82" cy="92" rx="5" ry="3" fill="#f3b0a8" opacity=".8"/>',
 'wink': '<ellipse cx="47" cy="78" rx="6" ry="9" fill="#1b1512"/><path d="M66 78q7-6 14 0" fill="none" stroke="#1b1512" stroke-width="3.4" stroke-linecap="round"/><path d="M52 95q8 7 16 0" fill="none" stroke="#1b1512" stroke-width="3" stroke-linecap="round"/>',
 'cross': '<path d="M39 66l14 6M81 66l-14 6" stroke="#1b1512" stroke-width="3.4" stroke-linecap="round"/><ellipse cx="47" cy="79" rx="5" ry="6.5" fill="#1b1512"/><ellipse cx="73" cy="79" rx="5" ry="6.5" fill="#1b1512"/><path d="M51 100q9-7 18 0" fill="none" stroke="#1b1512" stroke-width="3.2" stroke-linecap="round"/>',
 'surprised': '<circle cx="47" cy="78" r="9" fill="#fff" stroke="#1b1512" stroke-width="2.4"/><circle cx="73" cy="78" r="9" fill="#fff" stroke="#1b1512" stroke-width="2.4"/><circle cx="47" cy="78" r="4" fill="#1b1512"/><circle cx="73" cy="78" r="4" fill="#1b1512"/><ellipse cx="60" cy="99" rx="6.5" ry="8.5" fill="#1b1512"/>',
 'sleepy': '<path d="M40 78q7 5 14 0M66 78q7 5 14 0" fill="none" stroke="#1b1512" stroke-width="3" stroke-linecap="round"/><ellipse cx="60" cy="98" rx="3.5" ry="2.5" fill="#1b1512"/>',
 'curious': '<ellipse cx="47" cy="78" rx="6" ry="9" fill="#1b1512"/><ellipse cx="73" cy="77" rx="6" ry="9" fill="#1b1512"/><path d="M64 64q9-6 18-1" fill="none" stroke="#1b1512" stroke-width="3.2" stroke-linecap="round"/><path d="M54 98q6 4 12 0" fill="none" stroke="#1b1512" stroke-width="3" stroke-linecap="round"/>',
}

DRESS = '''  <!-- a moss-green fringed shawl, crossed and pinned with a gold brooch -->
  <g stroke="#2e4220" stroke-width="2" stroke-linejoin="round">
    <path d="M26 108c10 6 22 8 34 8s24-2 34-8l-4 12c-10 4-20 6-30 6s-20-2-30-6z" fill="#4f6b32"/>
    <path d="M32 112c8-2 14 2 18 8M88 112c-8-2-14 2-18 8" fill="none" stroke="#3a5226" stroke-width="1.6"/>
  </g>
  <g stroke="#6f8e4a" stroke-width="1.4" stroke-linecap="round" fill="none">
    <path d="M34 122l-1 5M40 124l-1 5M46 125l0 5M52 126l0 5M58 126l0 5M64 126l0 5M70 125l0 5M76 124l1 5M82 122l1 5"/>
  </g>
  <!-- a little string of pearls -->
  <path d="M30 100c8 8 20 12 30 12s22-4 30-12" fill="none" stroke="#9a8a70" stroke-width="1.2"/>
  <g fill="#f6f1e6" stroke="#9a8a70" stroke-width=".6"><circle cx="31" cy="101" r="2"/><circle cx="36" cy="105" r="2"/><circle cx="42" cy="108.5" r="2"/><circle cx="48" cy="110.5" r="2"/><circle cx="54" cy="111.6" r="2"/><circle cx="60" cy="112" r="2.3"/><circle cx="66" cy="111.6" r="2"/><circle cx="72" cy="110.5" r="2"/><circle cx="78" cy="108.5" r="2"/><circle cx="84" cy="105" r="2"/><circle cx="89" cy="101" r="2"/></g>
  <g transform="translate(60 118)"><circle r="3.6" fill="#d9a93a" stroke="#6b4a10" stroke-width="1"/><circle r="1.3" fill="#f6e3a0"/></g>
  <!-- honey hair escaping at the sides -->
  <g fill="#7a5420" stroke="#4a3010" stroke-width="1.4" stroke-linejoin="round">
    <path d="M28 60c-4 6-4 14 0 20 2-6 2-12 6-18z"/>
    <path d="M92 58c4 6 5 14 2 20-2-6-3-12-7-18z"/>
    <path d="M34 50c-2 4-2 8 0 12 2-4 4-8 2-12z"/>
  </g>
  <!-- a plant-dyed walnut-brown kerchief, knotted at the side -->
  <g stroke="#3b2612" stroke-width="2" stroke-linejoin="round">
    <path d="M26 58c6-18 18-28 34-28s28 10 34 28c-10-6-22-8-34-8s-24 2-34 8z" fill="#6b4a2a"/>
    <path d="M32 50c8-8 18-12 28-12s20 4 28 12" fill="none" stroke="#8a6238" stroke-width="1.6"/>
    <path d="M40 40c6-4 13-6 20-6" fill="none" stroke="#a27a48" stroke-width="1.4" opacity=".8"/>
    <!-- the knot and its two tails -->
    <path d="M28 58c4-3 8-1 12 1 4-2 8-2 12 0 4-2 8-2 12 0 4-2 8-2 12 0 4-2 8-2 12 0 4-2 8-4 12-1" fill="none" stroke="#8a6238" stroke-width="1.6"/>
    <path d="M92 56c5-1 8 2 8 6-3 2-7 1-9-2z" fill="#6b4a2a"/>
    <path d="M97 60c2 8 0 16-4 22 0-8-1-14-3-20z" fill="#5d3f22"/>
    <path d="M99 60c6 4 8 12 6 20-3-6-6-12-10-16z" fill="#7a5630"/>
  </g>
  <!-- a sprig of celandine tucked in the kerchief -->
  <g stroke="#2f4a1e" stroke-width="1.4" stroke-linecap="round" fill="none">
    <path d="M34 44c-4-5-6-11-4-18M34 44c-6-2-10-5-13-10"/>
  </g>
  <path d="M23 36c-4-1-8 1-9 5 4 2 8 0 9-5z" fill="#5f8a3a" stroke="#2f4a1e" stroke-width="1.2" stroke-linejoin="round"/>
  <path d="M32 32c-5 0-8-3-8-7 4-1 8 2 8 7z" fill="#5f8a3a" stroke="#2f4a1e" stroke-width="1.2" stroke-linejoin="round"/>
  <g fill="#e8c23a" stroke="#9a7a14" stroke-width="1">
    <g transform="translate(30 25)"><ellipse rx="3.2" ry="5" transform="rotate(0)"/><ellipse rx="3.2" ry="5" transform="rotate(90)"/><circle r="1.8" fill="#f7e49a"/></g>
    <g transform="translate(20 33)"><ellipse rx="2.6" ry="4.2" transform="rotate(20)"/><ellipse rx="2.6" ry="4.2" transform="rotate(110)"/><circle r="1.5" fill="#f7e49a"/></g>
  </g>
'''

for name, face in FACES.items():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -20 144 170">\n{BODY}  {face}\n{DRESS}</svg>\n'
    with open(f'{OUT}/ghost-celandine-{name}.svg', 'w') as f: f.write(svg)
    print('wrote', name)

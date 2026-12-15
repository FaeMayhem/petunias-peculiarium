# Ghost cartoons, detailed style (15 Dec 2026)

hd.py is the shared look ("the mix", 15 Dec: stage lighting, candlelight on the walls, polished floor with reflections, stronger glows, bloom):
speech bubbles, plaques, end cards, phone helpers, quiet synthesised sound (Marie: quieter dings by default).

Setup in a fresh workspace:
    pip install --break-system-packages cairocffi opencv-python-headless fonttools brotli
    mkdir -p /home/claude/g /home/claude/fonts /home/claude/vid/out
    for f in assets/stickers/ghost-{atticus,petunia}*.svg; do rsvg-convert -z 3 $f -o /home/claude/g/$(basename $f .svg).png; done
    # fonts: npm pack @fontsource/im-fell-english @fontsource/im-fell-english-sc, convert the latin-400 woff2 files
    # to fell.ttf, felli.ttf (italic), fellsc.ttf in /home/claude/fonts (fontTools: f.flavor=None; f.save)
    # atticus-hat.png: crop the top 163 px of ghost-atticus-normal.png and clear the white pixels
Copy these scripts to /home/claude/vid, then:  python3 vac.py stills 1 4 10   (check)   /   python3 vac.py   (render)
Outputs go to /home/claude/vid/out. Social versions: no music.

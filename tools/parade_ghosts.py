# Draws the newer ghost-parade characters (assets/ghosts/parade/*.svg), same body and style as the first eleven.
# Run: python3 tools/parade_ghosts.py   Then add new ids to PARADE in assets/curios.js.
import os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'ghosts', 'parade')
INK = '#1b1512'
BODY = ('<path d="M60 40C38 40 26 58 26 80v48c6-6 10-6 14 0s10 6 14 0 10-6 14 0 10 6 14 0 8-6 12 0V80C94 58 82 40 60 40z" '
        'fill="#f4f0e4" stroke="#2a211b" stroke-width="3" stroke-linejoin="round"/>'
        '<path d="M36 66c4-9 11-14 18-15" fill="none" stroke="#fff" stroke-width="3" opacity=".8"/>')
EYES = f'<ellipse cx="47" cy="82" rx="6" ry="9" fill="{INK}"/><ellipse cx="73" cy="82" rx="6" ry="9" fill="{INK}"/>'
SHUT = f'<path d="M40 84q7-9 14 0M66 84q7-9 14 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
SLEEP = f'<path d="M40 82q7 7 14 0M66 82q7 7 14 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
WINK = f'<path d="M40 84q7-9 14 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/><ellipse cx="73" cy="82" rx="6" ry="9" fill="{INK}"/>'
OH = f'<ellipse cx="60" cy="102" rx="5" ry="6" fill="{INK}"/>'
SMILE = f'<path d="M50 99q10 10 20 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
GRIN = f'<path d="M48 98q12 14 24 0z" fill="#7a1a24" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'

def svg(*parts, vb='0 0 120 150'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">' + ''.join(parts) + '</svg>'

G = {}
# Boon Island and the lighthouse: oilskin sou'wester and a lantern
G['lighthouse-keeper'] = svg(BODY, EYES, SMILE,
    '<path d="M34 54Q34 30 60 30Q86 30 86 54z" fill="#e6b422" stroke="#7a5a10" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M20 56Q60 44 100 58Q104 66 94 70Q60 56 26 66Q16 62 20 56z" fill="#e6b422" stroke="#7a5a10" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M36 50q24-8 48 0" fill="none" stroke="#fff3b0" stroke-width="2" opacity=".7"/>',
    '<path d="M98 92a8 8 0 0 1 16 0" fill="none" stroke="#5a4a2a" stroke-width="2.5"/>',
    '<rect x="96" y="96" width="20" height="5" rx="1.5" fill="#b08840" stroke="#5a4a2a" stroke-width="1.5"/>',
    '<rect x="98" y="101" width="16" height="20" rx="2" fill="#ffd36a" stroke="#5a4a2a" stroke-width="2"/>',
    '<path d="M106 104v14" stroke="#5a4a2a" stroke-width="1.5"/><circle cx="106" cy="111" r="9" fill="#ffd36a" opacity=".35"/>',
    '<rect x="96" y="121" width="20" height="5" rx="1.5" fill="#b08840" stroke="#5a4a2a" stroke-width="1.5"/>',
    '<path d="M86 110q8-2 12-4" stroke="#2a211b" stroke-width="3" stroke-linecap="round" fill="none"/>')
# Chicopee, 1919: a flat cap and a jug marked XXX
G['bootlegger'] = svg(BODY, WINK,
    f'<path d="M50 100q4-3 10 0q6-3 10 0" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/><path d="M52 104q8 5 16 0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>',
    '<path d="M30 56Q32 38 60 36Q90 36 92 54Q96 58 106 60Q98 66 88 62Q60 56 30 62z" fill="#6b6460" stroke="#2a2420" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M40 44q20-6 40 0" fill="none" stroke="#8a8480" stroke-width="2"/>',
    '<path d="M6 108q0-14 10-18h8q10 4 10 18v14q0 6-6 6H12q-6 0-6-6z" fill="#8a6a44" stroke="#3a2a1a" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M6 100q14 4 28 0" fill="none" stroke="#e9dfc4" stroke-width="7"/><rect x="15" y="82" width="10" height="9" rx="2" fill="#5a4030" stroke="#3a2a1a" stroke-width="2"/>',
    '<path d="M26 92q6-6 6-14" fill="none" stroke="#3a2a1a" stroke-width="2.5"/>',
    '<text x="20" y="117" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="10" fill="#2a1a10">XXX</text>')
# the winter receiving vaults: a slouch hat and a pickaxe, mud on the hem
G['gravedigger'] = svg(BODY, SLEEP, OH,
    '<path d="M18 58Q40 50 60 50Q80 50 102 58Q96 64 84 62Q60 58 36 62Q24 64 18 58z" fill="#3a3028" stroke="#14100c" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M36 56Q34 34 60 32Q86 34 84 56z" fill="#4a3e34" stroke="#14100c" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M38 50q22-5 44 0" fill="none" stroke="#7a2a20" stroke-width="4"/>',
    '<path d="M100 132L112 64" stroke="#6b4a2a" stroke-width="5" stroke-linecap="round"/>',
    '<path d="M94 70Q112 54 120 66Q112 60 104 70z" fill="#8a8a90" stroke="#3a3a40" stroke-width="2" stroke-linejoin="round"/>',
    '<path d="M28 126c4-4 8-3 10 0M48 128c3-3 7-3 9 0M70 127c4-4 8-3 10 1" stroke="#5a4030" stroke-width="5" stroke-linecap="round" fill="none"/>')
# Leonora Piper, Boston's famous medium: a jewelled turban, eyes shut, a crystal ball
G['medium'] = svg(BODY, SHUT,
    f'<path d="M52 102q8 4 16 0" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>',
    '<path d="M30 58Q30 32 60 30Q90 32 90 58Q76 50 60 50Q44 50 30 58z" fill="#5a2a6a" stroke="#2a1030" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M34 50q26-14 52 0M38 40q22-10 44 0" fill="none" stroke="#7a4a8a" stroke-width="3"/>',
    '<path d="M60 44l6 6-6 7-6-7z" fill="#5ac8b0" stroke="#e6c25a" stroke-width="2"/><path d="M60 44q6-16 16-18" fill="none" stroke="#e6c25a" stroke-width="2.5"/>',
    '<circle cx="60" cy="122" r="15" fill="#b8a6e8" stroke="#4a3a7a" stroke-width="2.5" opacity=".95"/>',
    '<circle cx="55" cy="117" r="4" fill="#fff" opacity=".7"/><path d="M60 122m-6 0a6 3 0 1 0 12 0a6 3 0 1 0 -12 0" fill="none" stroke="#fff" stroke-width="1.2" opacity=".6"/>',
    '<path d="M46 134h28l-4 8H50z" fill="#8a6a3a" stroke="#4a3a1a" stroke-width="2" stroke-linejoin="round"/>')
# the Molasses Flood, 1919: a work cap, braces, and dipped in molasses to the middle
G['molasses-worker'] = svg(BODY, EYES, OH,
    '<path d="M26 100V128c6-6 10-6 14 0s10 6 14 0 10-6 14 0 10 6 14 0 8-6 12 0V100c-6 4-10 10-14 4s-10 8-16 2-10 6-14 0-10 2-12-4z" fill="#5a3214" stroke="#2a1608" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M40 108c0 6 2 10 2 14M66 106c0 8 1 12 0 16" stroke="#7a4a20" stroke-width="3" stroke-linecap="round" fill="none"/>',
    # braces kept low and to the sides, clear of the face (Marie: they went over his head)
    '<path d="M33 90l2 14M87 90l-2 14" stroke="#3a5a7a" stroke-width="4" stroke-linecap="round"/><circle cx="35" cy="102" r="2.2" fill="#c9a063"/><circle cx="85" cy="102" r="2.2" fill="#c9a063"/>',
    '<path d="M32 54Q34 38 60 36Q86 38 88 54z" fill="#3a5a7a" stroke="#14283a" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M60 54h30q4 2 0 5H60z" fill="#3a5a7a" stroke="#14283a" stroke-width="2.5" stroke-linejoin="round"/>')
# Harriot Hunt, who practised medicine when Harvard wouldn't have her: a bonnet and a doctor's bag
G['doctor-hunt'] = svg(BODY, EYES, SMILE,
    '<path d="M24 76Q20 36 60 32Q100 36 96 76Q92 54 60 50Q28 54 24 76z" fill="#3a4a5a" stroke="#14202a" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M30 70Q34 44 60 42Q86 44 90 70" fill="none" stroke="#5a6a7a" stroke-width="3"/>',
    '<path d="M26 74q4 14 22 16M94 74q-4 14-22 16" fill="none" stroke="#7a2a20" stroke-width="3"/><path d="M48 90l-6 6M72 90l6 6" stroke="#7a2a20" stroke-width="3" stroke-linecap="round"/>',
    '<path d="M86 106h28v22H86z" fill="#2a1a10" stroke="#100804" stroke-width="2.5" stroke-linejoin="round"/>',
    '<path d="M92 106q0-8 8-8t8 8" fill="none" stroke="#100804" stroke-width="3"/><path d="M86 114h28" stroke="#5a3a20" stroke-width="2"/><rect x="97" y="111" width="6" height="5" fill="#c9a063"/>')
# the organ grinder, his barrel organ, and a tiny monkey ghost in a fez on top
G['organ-grinder'] = svg(BODY, EYES, SMILE,
    '<path d="M36 52Q36 34 60 34Q84 34 84 52z" fill="#2a2420" stroke="#000" stroke-width="2"/><path d="M28 54Q60 46 92 54Q92 60 86 60Q60 54 34 60Q28 60 28 54z" fill="#2a2420" stroke="#000" stroke-width="2"/>',
    '<path d="M82 44q14-14 22-8" fill="none" stroke="#b8325a" stroke-width="3"/>',
    # the barrel organ hangs at his side on a strap (Marie: the monkey on top looked like part of his face)
    '<path d="M30 68L14 106" stroke="#5a3a20" stroke-width="3"/>',
    '<rect x="2" y="104" width="34" height="26" rx="3" fill="#8a4a24" stroke="#3a1a0c" stroke-width="2.5"/>',
    '<rect x="6" y="109" width="26" height="12" rx="2" fill="#c9a063" stroke="#6b4a20" stroke-width="1.5"/><path d="M10 110v10M15 110v10M20 110v10M25 110v10" stroke="#6b4a20" stroke-width="1.5"/>',
    '<path d="M36 116h6v-8" fill="none" stroke="#3a1a0c" stroke-width="3" stroke-linecap="round"/><circle cx="42" cy="106" r="2.5" fill="#c9a063"/>',
    # and his tiny monkey ghost sits down by his other side, in a fez, tail curling up
    '<path d="M108 136q12-4 10-18q-2-10 6-12q4 0 3 5q-1 3-4 2" fill="none" stroke="#2a211b" stroke-width="2.2" stroke-linecap="round"/>',
    '<path d="M94 142c0-12 4-18 10-18s10 6 10 18c-2-2-4-2-6 0-2-2-4-2-6 0-2-2-4-2-6 0z" fill="#f4f0e4" stroke="#2a211b" stroke-width="2"/>',
    '<circle cx="94.5" cy="131" r="3" fill="#f4f0e4" stroke="#2a211b" stroke-width="1.5"/><circle cx="113.5" cy="131" r="3" fill="#f4f0e4" stroke="#2a211b" stroke-width="1.5"/>',
    f'<circle cx="101" cy="133" r="1.6" fill="{INK}"/><circle cx="107" cy="133" r="1.6" fill="{INK}"/><path d="M101 137q3 2 6 0" fill="none" stroke="{INK}" stroke-width="1.4"/>',
    '<path d="M99 125h10l-2-6h-6z" fill="#b8325a" stroke="#5e1530" stroke-width="1.5"/><path d="M104 119q4-2 5 1" fill="none" stroke="#1b1512" stroke-width="1.2"/>', vb='0 0 128 150')
# a masquerade guest: top hat, a mask on a stick, a cape, a rose
G['masquerade'] = svg(
    '<path d="M16 132C18 96 26 70 60 66c34 4 42 30 44 66-6-6-10-6-14 0z" fill="#2a1418" stroke="#000" stroke-width="2"/>', BODY, EYES, SMILE,
    '<path d="M34 76q12-12 26-4q14-8 26 4q-6 12-14 10q-6-4-12-2q-6-2-12 2q-8 2-14-10z" fill="#c9a063" stroke="#6b4a20" stroke-width="2" stroke-linejoin="round" opacity=".95"/>',
    f'<ellipse cx="47" cy="80" rx="5" ry="4" fill="{INK}"/><ellipse cx="73" cy="80" rx="5" ry="4" fill="{INK}"/>',
    '<path d="M86 80L104 124" stroke="#6b4a20" stroke-width="3" stroke-linecap="round"/><path d="M84 72q8-12 16-6" fill="none" stroke="#b8325a" stroke-width="3"/>',
    '<rect x="40" y="16" width="40" height="30" rx="2" fill="#141010" stroke="#000" stroke-width="2"/><path d="M28 48q32-8 64 0q-2 5-6 5q-26-6-52 0q-4 0-6-5z" fill="#141010" stroke="#000" stroke-width="2"/><path d="M40 40h40" stroke="#7a2a20" stroke-width="4"/>',
    '<circle cx="30" cy="112" r="6" fill="#b8325a" stroke="#5e1530" stroke-width="1.5"/><path d="M30 118v12" stroke="#3a6a3a" stroke-width="2.5"/>')
# a ghost cat, and a ghost mouse it will never catch
G['ghost-cat'] = svg(
    # smaller than the people ghosts (Marie): the cat is drawn at 70% and sits low
    '<g transform="translate(14 46) scale(.7)">',
    '<path d="M60 52C44 52 34 64 34 82v46c5-5 8-5 12 0s8 5 12 0 8-5 12 0 8 5 12 0 8-5 12 0V82C94 64 84 52 76 50L82 32L68 46Q64 44 60 44Q54 44 50 46L38 32L44 52Q40 54 38 58" fill="#f4f0e4" stroke="#2a211b" stroke-width="3" stroke-linejoin="round" transform="translate(-6 4)"/>',
    f'<ellipse cx="48" cy="82" rx="5" ry="7" fill="{INK}"/><ellipse cx="70" cy="82" rx="5" ry="7" fill="{INK}"/>',
    f'<path d="M56 92l3 3 3-3" fill="none" stroke="#c97a8a" stroke-width="3" stroke-linejoin="round"/><path d="M59 95v3M59 98q-4 4-8 1M59 98q4 4 8 1" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>',
    f'<path d="M40 92H22M40 96L24 100M78 92h18M78 96l16 4" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>',
    '<path d="M90 120q14-14 8-32q-2-6 4-8" fill="none" stroke="#2a211b" stroke-width="3" stroke-linecap="round"/>', '</g>',
    '<path d="M98 140c0-8 3-11 7-11s7 3 7 11c-2-2-3-2-5 0-1-2-3-2-4 0-2-2-3-2-5 0z" fill="#f4f0e4" stroke="#2a211b" stroke-width="1.8"/><circle cx="101" cy="129" r="2.8" fill="#f4f0e4" stroke="#2a211b" stroke-width="1.3"/><circle cx="109" cy="129" r="2.8" fill="#f4f0e4" stroke="#2a211b" stroke-width="1.3"/>',
    f'<circle cx="102.5" cy="134" r="1.2" fill="{INK}"/><circle cx="107.5" cy="134" r="1.2" fill="{INK}"/>')
# a tightrope walker with a striped parasol, tipping on her rope
G['tightrope'] = svg(
    '<g transform="rotate(-8 60 90)">', BODY, EYES, OH,
    '<path d="M44 46q16-10 32 0" fill="none" stroke="#b8325a" stroke-width="5" stroke-linecap="round"/><circle cx="60" cy="40" r="4" fill="#e6c25a" stroke="#8a6a1c" stroke-width="1.5"/>',
    '<path d="M34 112l-6 8M86 112l6 8" stroke="#2a211b" stroke-width="3" stroke-linecap="round"/>', '</g>',
    '<path d="M86 104L100 40" stroke="#5a4030" stroke-width="2.5" stroke-linecap="round"/>',
    '<path d="M72 44Q100 10 128 44Q121 38 114 44Q107 38 100 44Q93 38 86 44Q79 38 72 44z" fill="#e9dfc4" stroke="#7a2a20" stroke-width="2" stroke-linejoin="round"/>',
    '<path d="M100 18L86 44M100 18L114 44" stroke="#b8325a" stroke-width="5" opacity=".85"/><path d="M100 18v-6" stroke="#5a4030" stroke-width="2.5"/>',
    '<path d="M0 142Q60 134 120 142" fill="none" stroke="#8a6a3a" stroke-width="3"/>', vb='0 0 130 150')
# an escape artist, wrapped in chains and a padlock, perfectly calm about it
G['escape-artist'] = svg(BODY, WINK, SMILE,
    '<g fill="none" stroke="#8a8a92" stroke-width="5" stroke-linecap="round" stroke-dasharray="7 3">'
    '<path d="M26 92Q60 112 94 92"/><path d="M26 112Q60 96 94 114"/><path d="M28 104Q60 124 92 104"/></g>',
    '<g fill="none" stroke="#4a4a52" stroke-width="1.2"><path d="M26 92Q60 112 94 92"/><path d="M26 112Q60 96 94 114"/></g>',
    '<path d="M54 104a6 6 0 0 1 12 0v4" fill="none" stroke="#6a6a72" stroke-width="3"/><rect x="51" y="107" width="18" height="15" rx="3" fill="#c9a063" stroke="#6b4a20" stroke-width="2"/><circle cx="60" cy="114" r="2" fill="#3a2a10"/><path d="M60 115v4" stroke="#3a2a10" stroke-width="2"/>',
    '<path d="M44 50q16-8 32 0" fill="none" stroke="#2a211b" stroke-width="3"/>')
# a circus strongman: curly moustache, leopard strap, barbell overhead
G['strongman'] = svg(BODY, EYES,
    f'<path d="M46 98q6-6 14-1q8-5 14 1q-2 6-6 3q-4-2-8 0q-4-2-8 0q-4 3-6-3z" fill="{INK}"/><path d="M46 98q-6 0-6-6M74 98q6 0 6-6" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>',
    # a leopard-print leotard below the face (Marie: the diagonal strap read as an eye patch)
    '<path d="M27 108Q60 116 93 108V128c-6-6-8-6-12 0s-10 6-14 0-10-6-14 0-10 6-14 0-8-6-13 0z" fill="#d8a040" stroke="#7a5a10" stroke-width="2" stroke-linejoin="round"/>',
    '<g fill="#3a2410"><circle cx="36" cy="116" r="2.5"/><circle cx="48" cy="121" r="2"/><circle cx="60" cy="117" r="2.5"/><circle cx="72" cy="122" r="2"/><circle cx="84" cy="116" r="2.5"/><circle cx="42" cy="126" r="1.8"/><circle cx="66" cy="127" r="1.8"/><circle cx="78" cy="126" r="1.8"/></g>',
    '<path d="M24 66Q22 44 18 30M96 66Q98 44 102 30" fill="none" stroke="#2a211b" stroke-width="5" stroke-linecap="round"/>',
    '<path d="M6 28h108" stroke="#3a3a40" stroke-width="5" stroke-linecap="round"/><circle cx="10" cy="28" r="10" fill="#2a2a30" stroke="#000" stroke-width="2"/><circle cx="110" cy="28" r="10" fill="#2a2a30" stroke="#000" stroke-width="2"/>',
    '<text x="110" y="32" text-anchor="middle" font-family="Georgia,serif" font-size="8" font-weight="700" fill="#e9dfc4">1000</text>')

if __name__ == '__main__':
    for k, v in G.items():
        open(os.path.join(OUT, k + '.svg'), 'w').write(v)
    print(' '.join(G))

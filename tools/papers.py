"""A wallpaper for every room (31 Dec 2026, Marie: "I do like the idea of more variety in the wallpapers rather than just repetition").

Twelve finished 3D rooms wore one small pattern in twelve colours. Here each has its own, drawn in code, with a frieze above the picture rail as a
Victorian decorator would have hung it. It paints over the walls' part of a room's finished colour map and nothing else: no Blender, no new light, the
mesh and every other surface stay as they are. The paper keeps the old one's average colour or close to it, because the light in the room was baked with it.

    python3 tools/papers.py tile <room|all>          the paper itself, flat, to look at (PEC_OUT for the folder)
    python3 tools/papers.py paint <room|all>         assets/<room>-baked/alb-shell.webp, painted (from the file as it is on main: git show BASE:...)

Where the walls lie on the map comes from the room's own room.glb (tools/glb_tris.mjs)."""
import os, sys, math, json, io, subprocess, random
import numpy as np, cv2, cairocffi as cairo
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE = os.environ.get('PEC_BASE', '7bfed355'); OUT = os.environ.get('PEC_OUT', '/home/claude/scratch/papers'); N = 1536; PI = math.pi

def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def mix(a, b, t): a, b = rgb(a) if isinstance(a, str) else a, rgb(b) if isinstance(b, str) else b; return tuple(x + (y - x) * t for x, y in zip(a, b))

class Sheet:
    """a square of paper that repeats: 1 by 1, y up. Everything drawn is drawn again a whole square off, so it runs over the edges"""
    def __init__(s, ground, w=1., h=1.):
        s.w, s.h = w, h; s.px, s.py = N, int(round(N * h / w)); s.im = cairo.ImageSurface(cairo.FORMAT_RGB24, s.px, s.py); s.c = cairo.Context(s.im); s.c.set_source_rgb(*rgb(ground)); s.c.paint()
        s.c.translate(0, s.py); s.c.scale(N / w, -N / w); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND)
    def put(s, fn, x, y, a=0., k=1., flip=False):
        """fn draws a motif round 0,0; here it is at x, y, turned a, k times as big, and over the edges"""
        for ox in (-s.w, 0, s.w):
            for oy in (-s.h, 0, s.h):
                s.c.save(); s.c.translate(x + ox, y + oy); s.c.rotate(a); s.c.scale(-k if flip else k, k); fn(s.c); s.c.restore()
    def both(s, fn, x, y, k=1.):
        s.put(fn, x, y, 0, k); s.put(fn, x, y, 0, k, True)
    def array(s):
        a = np.frombuffer(bytes(s.im.get_data()), np.uint8).reshape(s.py, s.im.get_stride() // 4, 4)[:, :s.px, 2::-1]; return a.astype(np.float32) / 255

def fill(c, col, a=1.): c.set_source_rgba(*(rgb(col) if isinstance(col, str) else col), a); c.fill()
def line(c, col, w, a=1.): c.set_source_rgba(*(rgb(col) if isinstance(col, str) else col), a); c.set_line_width(w); c.stroke()
def leaf(c, x, y, L, w, a, col, vein=None, curl=.18):
    """a pointed leaf from x, y, L long, w wide, growing towards a (radians, 0 to the right)"""
    c.save(); c.translate(x, y); c.rotate(a); c.move_to(0, 0); c.curve_to(L * .25, w * .75, L * .65, w * .6, L, L * curl); c.curve_to(L * .75, -w * .1, L * .4, -w * .55, 0, 0); fill(c, col)
    if vein: c.move_to(L * .06, 0); c.curve_to(L * .35, w * .1, L * .65, w * .1, L * .9, L * curl * .8); line(c, vein, max(.0012, w * .07))
    c.restore()
def scroll(c, x, y, r, a, turns, col, w0, w1, way=1):
    """a curl that winds in from r, getting finer, ending in a bead"""
    n = int(60 * turns); q = None
    for i in range(n + 1):
        t = i / n; rr = r * (1 - t) ** .8 * .92 + r * .08; b = a + way * turns * 2 * PI * t; p = (x + rr * math.cos(b), y + rr * math.sin(b))
        if q: c.move_to(*q); c.line_to(*p); line(c, col, w0 + (w1 - w0) * t)
        q = p
    c.arc(q[0], q[1], w0 * .75, 0, 2 * PI); fill(c, col)
def flower(c, x, y, r, n, col, heart, a0=PI / 2, wide=.55, edge=None):
    for i in range(n):
        a = a0 + 2 * PI * i / n; c.save(); c.translate(x, y); c.rotate(a); c.move_to(0, 0); c.curve_to(r * .3, r * wide, r * .95, r * wide * .9, r, 0); c.curve_to(r * .95, -r * wide * .9, r * .3, -r * wide, 0, 0)
        fill(c, col); 
        if edge: c.move_to(r * .25, 0); c.line_to(r * .75, 0); line(c, edge, r * .035)
        c.restore()
    c.arc(x, y, r * .2, 0, 2 * PI); fill(c, heart)
def star(c, x, y, r, n, col, inner=.4, a0=PI / 2):
    for i in range(2 * n):
        a = a0 + PI * i / n; rr = r if i % 2 == 0 else r * inner; (c.move_to if i == 0 else c.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); fill(c, col)
def stem(c, pts, col, w):
    c.move_to(*pts[0]); [c.curve_to(*pts[i], *pts[i + 1], *pts[i + 2]) for i in range(1, len(pts) - 2, 3)]; line(c, col, w)
def fan(c, x, y, r, n, spread, col, vein, w=.2):
    """a palmette: lobes fanned upward, the middle one longest"""
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        t = i / (n - 1) * 2 - 1; L = r * (1 - .38 * abs(t) ** 1.5); a = PI / 2 - t * spread; c.save(); c.translate(x, y); c.rotate(a); c.move_to(0, 0); c.curve_to(L * .4, L * w * .35, L * .7, L * w * 1.15, L, 0); c.curve_to(L * .7, -L * w * 1.15, L * .4, -L * w * .35, 0, 0); fill(c, col)
        c.move_to(L * .2, 0); c.line_to(L * .86, 0); line(c, vein, L * .018); c.restore()

def ground(s, col, kind='pin', k=1.):
    """what a dear paper has behind its pattern: pin dots in a diaper, a running worm, or a fine leaf"""
    n = int(round(16 * k)); m = int(round(n * s.h / s.w))
    for i in range(n):
        for j in range(m * 2):
            x, y = (i + (j % 2) / 2) / n * s.w, j / (2 * m) * s.h
            if kind == 'pin': s.put(lambda c: (c.arc(0, 0, .0045, 0, 2 * PI), fill(c, col)), x, y)
            elif kind == 'leaf': s.put(lambda c: (leaf(c, -.016, 0, .036, .014, 0, col, None, 0)), x, y, PI / 4 if j % 2 else -PI / 4)
            elif kind == 'worm': s.put(lambda c: (c.move_to(-.026, 0), c.curve_to(-.013, .024, .013, -.024, .026, 0), line(c, col, .0045)), x, y, (i * 7 + j * 3) % 8 * PI / 4)
# ------------------------------------------------------------------ the papers. Each returns a Sheet and how many metres it is wide
def parlor():
    """pomegranates in a leafy ogee, green on green with old gold"""
    g, m, l, au = '#5c6a47', '#6f7f52', '#8a955f', '#b39a55'; s = Sheet(g, 1, 1.5); ground(s, '#66754c', 'leaf')
    def vine(c):
        for k in (0, 1): c.move_to(.5, -.75 + 0); c.curve_to(.5, -.45, .04, -.42, .04, 0); c.curve_to(.04, .42, .5, .45, .5, .75)
        line(c, m, .034); c.move_to(.5, -.75); c.curve_to(.5, -.45, .04, -.42, .04, 0); c.curve_to(.04, .42, .5, .45, .5, .75); line(c, au, .005)
        for (x, y, a, L) in ((.44, -.5, 2.6, .15), (.3, -.36, 1.2, .16), (.1, -.2, 2.9, .13), (.05, .02, .5, .15), (.1, .22, 2.1, .14), (.27, .35, .3, .16), (.42, .48, 2.3, .13)): leaf(c, x, y, L, L * .42, a, l, g)
    def fruit(c):
        for sx in (-1, 1):
            c.save(); c.scale(sx, 1)
            for (a, L) in ((-1.0, .24), (-.45, .3), (.1, .3), (.62, .27)): leaf(c, .02, -.12, L, L * .4, a, m, g)
            for (a, L) in ((.95, .2), (1.2, .24)): leaf(c, .03, -.1, L * 1.1, L * .34, a, l, g)
            c.restore()
        c.move_to(0, -.17); c.curve_to(.19, -.17, .2, .1, .045, .17); c.line_to(-.045, .17); c.curve_to(-.2, .1, -.19, -.17, 0, -.17); fill(c, l)
        c.save(); c.scale(.62, .72); c.move_to(0, -.17); c.curve_to(.19, -.17, .2, .1, .045, .17); c.line_to(-.045, .17); c.curve_to(-.2, .1, -.19, -.17, 0, -.17); fill(c, g); c.restore()
        for r in range(5):
            for q in range(4 - (r % 2)): c.arc((q - (3 - (r % 2)) / 2) * .038, -.085 + r * .036, .0125, 0, 2 * PI); fill(c, au)
        for t in (-1, 0, 1): leaf(c, t * .02, .16, .085, .03, PI / 2 - t * .5, au, None, 0)
    for (x, y) in ((.5, .75), (0, 0)): s.both(vine, x, y); 
    for (x, y) in ((.5, .75), (0, 0)): s.put(fruit, x, y, 0, 1.15)
    return s, .62
def hall():
    """the grand one: palmettes, scrolls and a small lantern, crimson flock"""
    g, m, l, au = '#8f3a38', '#a84a45', '#bd5d50', '#c79a55'; s = Sheet(g, 1, 1.4); ground(s, '#9a423f', 'worm')
    def side(c):
        scroll(c, .2, -.12, .15, PI, 1.35, l, .026, .008, -1); scroll(c, .33, .16, .11, -PI * .7, 1.2, m, .022, .007, 1)
        stem(c, [(.0, -.36), (.08, -.3), (.05, -.16), (.05, -.12)], l, .024)
        for (x, y, a, L) in ((.06, -.3, -.3, .19), (.2, -.27, -.75, .16), (.36, -.1, -.2, .13), (.24, .12, 1.2, .16), (.43, .2, .8, .1), (.1, -.36, -1.1, .12)): leaf(c, x, y, L, L * .46, a, m, g)
    def mid(c):
        fan(c, 0, -.04, .43, 9, 1.35, l, g, .17); fan(c, 0, -.04, .2, 5, .9, au, g, .2)
        c.arc(0, -.05, .05, 0, 2 * PI); fill(c, au); c.arc(0, -.05, .03, 0, 2 * PI); fill(c, g)
        c.rectangle(-.032, -.32, .064, .1); fill(c, au); c.rectangle(-.02, -.31, .04, .08); fill(c, '#e2c078'); c.move_to(-.042, -.22); c.line_to(0, -.17); c.line_to(.042, -.22); c.close_path(); fill(c, au); c.rectangle(-.042, -.335, .084, .015); fill(c, au); leaf(c, 0, -.3, .05, .018, PI / 2, au, None, 0)
    for (x, y) in ((.5, .7), (0, 0)): s.both(side, x, y, 1.02); s.put(mid, x, y)
    for (x, y) in ((0, .7), (.5, 0)): s.put(lambda c: flower(c, 0, 0, .05, 6, au, g), x, y)
    return s, .78
def music():
    """the lyre and the clef: the paper made for this room on 16 December, back again"""
    g, m, l, au = '#3b6458', '#4a7a6b', '#659383', '#c0a45e'; s = Sheet(g, 1, 1.3); ground(s, '#436e61', 'pin', 1.2)
    def lyre(c):
        for sx in (-1, 1):
            c.save(); c.scale(sx, 1); c.move_to(.03, -.17); c.curve_to(.2, -.17, .19, .0, .12, .08); c.curve_to(.08, .13, .1, .2, .17, .2); line(c, l, .03); c.arc(.172, .182, .024, 0, 2 * PI); fill(c, au)
            for (x, y, a, L) in ((.05, -.24, -.2, .2), (.14, -.22, .5, .15), (.08, -.25, -.8, .15), (.24, -.17, .9, .13), (.27, -.05, 1.2, .12)): leaf(c, x, y, L, L * .4, a, m, g)
            c.restore()
        c.rectangle(-.15, .115, .3, .022); fill(c, au); c.save(); c.scale(1, .55); c.arc(0, -.31, .085, 0, 2 * PI); c.restore(); fill(c, l)
        for i in (-3, -1, 1, 3): c.move_to(i * .02, -.15); c.line_to(i * .02, .12); line(c, au, .005)
    def clef(c):
        stem(c, [(-.035, -.2), (-.06, -.255), (.045, -.26), (.03, -.18), (0, 0), (-.045, .14), (-.04, .19), (-.03, .25), (.05, .25), (.045, .17), (.04, .06), (-.115, .05), (-.115, -.055), (-.11, -.14), (.09, -.15), (.085, -.045), (.08, .035), (-.05, .03), (-.045, -.045)], l, .02); c.arc(-.035, -.2, .023, 0, 2 * PI); fill(c, l)
        for sx in (-1, 1):
            for i in range(4): leaf(c, sx * (.14 + .035 * math.sin(i * .9)), -.17 + i * .085, .085, .034, PI / 2 - sx * (.75 - i * .1), m, None, sx * .1)
    for (x, y) in ((.5, .65), (0, 0)): s.put(lyre, x, y, 0, 1.1)
    for (x, y) in ((0, .65), (.5, 0)): s.put(clef, x, y, 0, .92)
    return s, .56
def library():
    """stamped leather: gilt lozenges and quatrefoils, small and close, like the back of a good binding"""
    g, m, l, au = '#8b3b30', '#7a3029', '#a04c3b', '#c08e48'; s = Sheet(g, 1, 1.3); ground(s, '#9a4a38', 'leaf', 1.25)
    def cell(c):
        for q in range(4):
            a = q * PI / 2; c.arc(.105 * math.cos(a), .105 * math.sin(a) * 1.2, .088, 0, 2 * PI); fill(c, m)
        for q in range(4): a = q * PI / 2; leaf(c, .03 * math.cos(a), .03 * math.sin(a), .15, .055, a, l, m, 0); a += PI / 4; leaf(c, .02 * math.cos(a), .02 * math.sin(a), .1, .026, a, au, None, 0)
        flower(c, 0, 0, .042, 8, au, m)
    for x in (0, .5):
        for y in (0, .65): pass
    def grid(c): 
        for w, col in ((.022, m), (.007, au)): c.move_to(0, .65); c.line_to(.5, 0); c.line_to(1, .65); c.line_to(.5, 1.3); c.close_path(); line(c, col, w)
    s.put(grid, 0, 0)
    for (x, y) in ((.5, .65), (0, 0)): s.put(cell, x, y, 0, 1.5)
    for (x, y) in ((.25, .325), (.75, .325), (.25, .975), (.75, .975)): s.put(lambda c: (star(c, 0, 0, .042, 4, au, .45)), x, y)
    return s, .34
def map_():
    """the sea as an engraver cuts it: combed waves, a compass, a brig hull down"""
    g, m, l, au = '#45587c', '#566c93', '#8499b5', '#bfa467'; s = Sheet(g, 1, 1.2)
    for r in range(16):
        def wave(c, r=r):
            y0 = r * .075
            for d in (0, .016, .032):
                c.move_to(-.02, y0 - d + (.012 if r % 2 else -.012) * math.sin(-.02 * 8 * PI)); [c.line_to(i / 80, y0 - d + .013 * math.sin(i / 80 * 8 * PI + (PI if r % 2 else 0))) for i in range(-1, 82)]; line(c, m if d else l, .0045 if d else .006, .85 - d * 12)
            for i in range(4): scroll(c, .06 + i * .25 + (.125 if r % 2 else 0), y0 + .016, .016, 0, .8, l, .005, .003)
        wave(s.c); s.c.save(); s.c.restore()
    def rose(c):
        c.arc(0, 0, .19, 0, 2 * PI); fill(c, g); c.arc(0, 0, .182, 0, 2 * PI); line(c, au, .006); c.arc(0, 0, .15, 0, 2 * PI); line(c, l, .004)
        for i in range(32): a = i * PI / 16; c.move_to(.155 * math.cos(a), .155 * math.sin(a)); c.line_to(.176 * math.cos(a), .176 * math.sin(a)); line(c, au, .004)
        star(c, 0, 0, .125, 8, m, .35, PI / 8); star(c, 0, 0, .165, 4, au, .2)
        for i in range(4): a = PI / 2 * i + PI / 2; c.move_to(0, 0); c.line_to(.165 * math.cos(a), .165 * math.sin(a)); c.line_to(.047 * math.cos(a - PI / 4), .047 * math.sin(a - PI / 4)); c.close_path(); fill(c, '#e0cc98')
        for sx in (-1, 0, 1): leaf(c, sx * .008, .18, .07 - abs(sx) * .015, .028, PI / 2 - sx * .7, au, None, 0)
    def ship(c):
        c.save(); c.scale(1.35, .75); c.arc(0, .06, .17, 0, 2 * PI); c.restore(); fill(c, g)
        c.move_to(-.15, -.06); c.curve_to(-.12, -.115, .1, -.115, .15, -.05); c.line_to(.2, -.03); c.line_to(-.16, -.045); c.close_path(); fill(c, au)
        for x, h in ((-.06, .2), (.05, .225)):
            c.move_to(x, -.05); c.line_to(x, h); line(c, au, .006)
            for (y, w, k) in ((-.02, .062, .075), (.062, .05, .065), (.133, .036, .05)): c.move_to(x - w, y); c.curve_to(x - w * .5, y + .012, x + w * .5, y + .012, x + w, y); c.curve_to(x + w * 1.05, y + k * .6, x + w * .85, y + k, x + w * .8, y + k); c.line_to(x - w * .8, y + k); c.curve_to(x - w * .85, y + k, x - w * .95, y + k * .6, x - w, y); fill(c, '#d9d3bd')
        c.move_to(.1, .0); c.line_to(.21, -.03); c.line_to(.055, .16); c.close_path(); fill(c, '#c9c2aa')
        for i in range(5): c.move_to(-.2 + i * .1 - .04, -.115 - .01 * (i % 2)); c.curve_to(-.2 + i * .1, -.095, -.2 + i * .1, -.095, -.2 + i * .1 + .04, -.115 - .01 * (i % 2)); line(c, l, .006)
    for (x, y) in ((.25, .3), (.75, .9)): s.put(rose, x, y, 0, .95)
    for (x, y) in ((.75, .3), (.25, .9)): s.put(ship, x, y, 0, .95)
    return s, .66
def land():
    """petunias, climbing: her own flower, on a faint stripe"""
    g, m, l, au = '#66517f', '#7a6497', '#b79ac4', '#8f9a6a'; s = Sheet(g, 1, 1.4)
    for i in range(4): s.c.rectangle(i * .25 + .02, 0, .085, 1.4); fill(s.c, '#6d5888')
    def bloom(c, x, y, r, a):
        c.save(); c.translate(x, y); c.rotate(a)
        for i in range(5): b = PI / 2 + i * 2 * PI / 5; c.arc(.56 * r * math.cos(b), .56 * r * math.sin(b), r * .47, 0, 2 * PI); fill(c, l)
        for i in range(5): b = PI / 2 + (i + .5) * 2 * PI / 5; c.move_to(.35 * r * math.cos(b), .35 * r * math.sin(b)); c.line_to(.92 * r * math.cos(b), .92 * r * math.sin(b)); line(c, m, r * .045)
        star(c, 0, 0, r * .78, 5, '#8d5f9e', .32); c.arc(0, 0, r * .17, 0, 2 * PI); fill(c, '#3f2a55'); c.arc(0, 0, r * .07, 0, 2 * PI); fill(c, '#d8c46e'); c.restore()
    def climb(c):
        c.move_to(0, -.7); c.curve_to(.17, -.45, .17, -.25, 0, 0); c.curve_to(-.17, .25, -.17, .45, 0, .7); line(c, '#5f6d4e', .014)
        for (x, y, a, L) in ((.06, -.6, -.4, .13), (.12, -.42, .2, .15), (.12, -.3, 2.6, .14), (.05, -.08, 2.9, .14), (-.05, .08, 3.4, .13), (-.12, .3, 2.9, .15), (-.11, .42, .4, .14), (-.05, .6, .1, .14), (.07, -.15, .4, .12)): leaf(c, x, y, L, L * .6, a, au if (int(y * 100) % 2) else '#7d8a5e', '#566347')
        for (x, y, a) in ((.13, -.36, 1.), (-.13, .36, 2.1), (.02, .02, .8)): scroll(c, x + .05 * math.cos(a), y + .05 * math.sin(a), .035, a + PI, 1.3, '#7d8a5e', .005, .003)
        bloom(c, .15, -.52, .092, -.4); bloom(c, -.03, -.27, .1, .3); bloom(c, .1, -.02, .085, -.2); bloom(c, -.17, .17, .1, .5); bloom(c, .01, .4, .09, 0); bloom(c, -.1, .59, .075, .3)
    s.put(climb, .25, .7); s.put(climb, .75, 0, 0, 1, True)
    return s, .58
def wing():
    """moths among ferns, tobacco brown: you have left the landing"""
    g, m, l, au = '#6b5138', '#7f6446', '#a5895c', '#c9ad74'; s = Sheet(g, 1, 1.4); ground(s, '#75593e', 'worm', .9)
    def fern(c):
        q = [(0, 0), (.05, .16), (.14, .3), (.3, .37)]
        def at(t): u = 1 - t; return tuple(u ** 3 * q[0][i] + 3 * u * u * t * q[1][i] + 3 * u * t * t * q[2][i] + t ** 3 * q[3][i] for i in (0, 1))
        for i in range(1, 19):
            t = i / 19; x, y = at(t); x2, y2 = at(min(1, t + .02)); a = math.atan2(y2 - y, x2 - x); L = .115 * math.sin(PI * (t * .86 + .1)) ** .8
            for sg in (-1, 1): leaf(c, x, y, L, L * .3, a + sg * 1.15, m if sg < 0 else '#8a6e4c', None, -.12 * sg)
        c.move_to(*q[0]); c.curve_to(*q[1], *q[2], *q[3]); line(c, l, .007)
    def moth(c):
        for sx in (-1, 1):
            c.save(); c.scale(sx, 1)
            c.move_to(.01, -.01); c.curve_to(.07, -.03, .15, -.09, .1, -.155); c.curve_to(.06, -.17, .03, -.12, .01, -.06); fill(c, l)
            c.move_to(.01, .05); c.curve_to(.09, .1, .18, .135, .235, .12); c.curve_to(.225, .05, .19, -.02, .13, -.045); c.curve_to(.08, -.05, .03, -.02, .01, 0); fill(c, au)
            c.move_to(.05, .055); c.curve_to(.1, .06, .16, .05, .215, .07); line(c, g, .006); c.move_to(.06, .015); c.curve_to(.1, .0, .14, .0, .195, .02); line(c, g, .005)
            c.arc(.125, .045, .021, 0, 2 * PI); fill(c, g); c.arc(.125, .045, .011, 0, 2 * PI); fill(c, '#ead9ac'); c.arc(.075, -.1, .014, 0, 2 * PI); fill(c, g); c.arc(.075, -.1, .007, 0, 2 * PI); fill(c, '#ead9ac')
            c.move_to(.006, .075); c.curve_to(.02, .11, .05, .14, .075, .145); line(c, l, .005); c.restore()
        c.save(); c.scale(.2, 1); c.arc(0, -.01, .088, 0, 2 * PI); c.restore(); fill(c, '#d8c08a')
        for i in range(4): c.move_to(-.013, -.07 + i * .022); c.line_to(.013, -.07 + i * .022); line(c, g, .004)
    for (x, y) in ((.5, .7), (0, 0)): s.both(fern, x, y - .42, 1.12); s.put(moth, x, y + .13, 0, 1.12); s.both(lambda c: fern(c), x, y - .47, .55)
    return s, .6
def society():
    """the Society's own: a lantern crossed with a lancet, in a wreath, in a net of rope"""
    g, m, l, au = '#4a5a62', '#5b6d75', '#7e9094', '#b89d61'; s = Sheet(g, 1, 1.3)
    def net(c):
        for (x0, y0, x1, y1) in ((0, .65, .5, 0), (.5, 0, 1, .65), (1, .65, .5, 1.3), (.5, 1.3, 0, .65)):
            for i in range(26): t = (i + .5) / 26; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; a = math.atan2(y1 - y0, x1 - x0) + .7; c.move_to(x - .011 * math.cos(a), y - .011 * math.sin(a)); c.line_to(x + .011 * math.cos(a), y + .011 * math.sin(a)); line(c, m, .013)
    s.put(net, 0, 0)
    def crest(c):
        for sx in (-1, 1):
            for i in range(9): a = -PI / 2 + sx * (.25 + i * .3); x, y = .21 * math.cos(a), .21 * math.sin(a); leaf(c, x, y, .09, .036, a + sx * (PI / 2 - .45), l if i % 2 else m, g, 0); leaf(c, x, y, .075, .03, a + sx * (PI / 2 + .5), m, None, 0)
        c.save(); c.rotate(-.8); c.rectangle(-.014, -.185, .028, .13); fill(c, l); c.move_to(-.016, .05); c.curve_to(-.026, .1, -.016, .17, .004, .215); c.curve_to(.022, .16, .022, .09, .016, .05); fill(c, '#c3cdca'); c.rectangle(-.01, -.06, .02, .12); fill(c, '#a9b6b6'); c.rectangle(-.021, -.065, .042, .016); fill(c, au); c.restore()
        c.save(); c.rotate(.0); c.translate(0, -.0); c.scale(.92, .92); c.rectangle(-.045, -.09, .09, .13); fill(c, au); c.rectangle(-.03, -.078, .06, .105); fill(c, '#ddc487'); leaf(c, 0, -.07, .07, .03, PI / 2, '#b5663a', None, 0); c.move_to(-.055, .04); c.line_to(0, .09); c.line_to(.055, .04); c.close_path(); fill(c, au); c.arc(0, .105, .02, 0, 2 * PI); line(c, au, .007); c.rectangle(-.055, -.105, .11, .017); fill(c, au); c.restore()
    for (x, y) in ((.5, .65), (0, 0)): s.put(crest, x, y, 0, 1.08)
    for (x, y) in ((.25, .325), (.75, .325), (.25, .975), (.75, .975)): s.put(lambda c: flower(c, 0, 0, .036, 6, au, g), x, y)
    return s, .5
def penelope():
    """little sprigs, cheerful and plain: Penelope chose it herself, from a sample book, in ten minutes"""
    g, m, l, au = '#b39c74', '#7c8a62', '#b4685c', '#d8c08a'; s = Sheet(g, 1, 1); ground(s, '#bda780', 'pin', 1.25)
    def sprig(c):
        stem(c, [(0, -.13), (.02, -.05), (-.02, .02), (0, .09)], m, .008); stem(c, [(.0, -.06), (.03, -.02), (.07, 0), (.085, .035)], m, .006); stem(c, [(0, -.03), (-.03, .0), (-.06, .02), (-.075, .06)], m, .006)
        for (x, y, a, L) in ((0, -.11, .5, .07), (0, -.1, 2.5, .07), (.03, -.03, -.3, .05), (-.035, .0, 3.5, .05)): leaf(c, x, y, L, L * .42, a, m, None, .1)
        flower(c, 0, .105, .042, 5, l, au); flower(c, .09, .05, .032, 5, '#c98676', au); flower(c, -.08, .075, .03, 5, '#c98676', au)
    for i in range(3):
        for j in range(3): pass
    for (x, y, f) in ((.25, .25, 0), (.75, .75, 0), (.75, .25, 1), (.25, .75, 1)): s.put(sprig, x, y, 0, 1.1, bool(f))
    for (x, y) in ((0, 0), (.5, .5), (.5, 0), (0, .5)): s.put(lambda c: (star(c, 0, 0, .022, 5, au), c.arc(0, 0, .008, 0, 2 * PI), fill(c, l)), x, y)
    return s, .36
def seance():
    """peacock feathers, every one with an eye in it"""
    g, m, l, au = '#7d3a63', '#924a75', '#b0678c', '#b99a5a'; s = Sheet(g, 1, 1.2)
    def feather(c):
        c.move_to(0, -.42); c.curve_to(.2, -.2, .25, .1, 0, .235); c.curve_to(-.25, .1, -.2, -.2, 0, -.42); fill(c, mix(g, '#2a1024', .22))
        for i in range(26):
            t = i / 25; y = -.36 + t * .5; L = .05 + .165 * math.sin(PI * min(1, t * .78 + .1)); up = .1 + .06 * t
            for sx in (-1, 1): c.move_to(0, y); c.curve_to(sx * L * .4, y + up * .3, sx * L * .8, y + up * .7, sx * L, y + up); line(c, l if i % 3 == 0 else m, .0065)
        c.move_to(0, -.42); c.line_to(0, .02); line(c, au, .007)
        for (k, col) in ((1., au), (.84, '#4d6a5e'), (.6, '#2f4d6d'), (.36, '#1d1830')): c.save(); c.translate(0, .075); c.scale(k, k); c.move_to(0, -.115); c.curve_to(.13, -.07, .12, .1, 0, .115); c.curve_to(-.12, .1, -.13, -.07, 0, -.115); c.restore(); fill(c, col)
        c.arc(.014, .1, .011, 0, 2 * PI); fill(c, '#e6d8b4')
    for j in (3, 2, 1, 0, -1):
        for x in (0, .5): s.c.save(); s.c.restore(); [s_put(s, feather, x + (.25 if j % 2 else 0), j * .3 + .12, .98)]
    return s, .56
def s_put(s, fn, x, y, k):    # as put(), but only sideways, so that each row lies over the one above it, like scales
    for ox in (-1, 0, 1): s.c.save(); s.c.translate(x + ox, y); s.c.scale(k, k); fn(s.c); s.c.restore()
def astro():
    """comets, a ringed world, the moon at three ages, and a few constellations nobody has named"""
    g, m, l, au = '#33456f', '#41568a', '#7d90b8', '#c6ab69'; s = Sheet(g, 1, 1.2); r = random.Random(1871)
    for i in range(130): x, y, k = r.random(), r.random() * 1.2, r.choice((.003, .004, .0055)); s.put(lambda c: (c.arc(0, 0, k, 0, 2 * PI), fill(c, l)), x, y)
    def comet(c):
        for i in range(-4, 5): c.move_to(0, 0); c.curve_to(-.1, .02 + i * .008, -.22, .03 + i * .017, -.36 + abs(i) * .028, -.01 + i * .026); line(c, au if i % 2 == 0 else l, .0055 - abs(i) * .0006)
        star(c, 0, 0, .062, 8, au, .5); c.arc(0, 0, .024, 0, 2 * PI); fill(c, '#efe0b2')
    def moon(c, a=.045):
        c.arc(0, 0, .072, 0, 2 * PI); fill(c, au); c.arc(a, .012, .066, 0, 2 * PI); fill(c, g)
        for i in range(12): b = i * PI / 6; c.move_to(.088 * math.cos(b), .088 * math.sin(b)); c.line_to(.104 * math.cos(b), .104 * math.sin(b)); line(c, l, .0045)
    def saturn(c):
        c.rotate(.35); c.save(); c.scale(1, .28); c.arc(0, 0, .13, 0, 2 * PI); c.restore(); line(c, au, .01); c.arc(0, 0, .062, 0, 2 * PI); fill(c, l); c.save(); c.scale(1, .28); c.arc(0, 0, .13, PI, 2 * PI); c.restore(); line(c, au, .01)
        for y in (-.02, .012): c.move_to(-.055, y); c.line_to(.055, y); line(c, m, .006)
    def signs(c):
        P = [(-.13, -.05), (-.05, .03), (.03, 0), (.09, .08), (.16, .03), (.1, -.07)]; c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.move_to(*P[2]); c.line_to(*P[5]); line(c, l, .0035); [star(c, *p, .016 + .008 * (i % 2), 5, au) for i, p in enumerate(P)]
    s.put(comet, .62, .95, .25); s.put(comet, .12, .35, .25, .9); s.put(moon, .2, .8); s.put(lambda c: moon(c, .085), .7, .2); s.put(saturn, .85, .62); s.put(signs, .42, .58); s.put(signs, .9, 1.15, 2.6, .85, True); s.put(lambda c: moon(c, -.05), .38, 1.12, 0, .7)
    for (x, y, k) in ((.5, .1, .035), (.05, .62, .03), (.52, .78, .026), (.32, .2, .024), (.92, .4, .028), (.66, .44, .022)): s.put(lambda c: star(c, 0, 0, k, 4, au, .22), x, y)
    return s, .72
def occult():
    """snakes that have got hold of their own tails, round poppy heads. Not a paper for company"""
    g, m, l, au = '#4e2c50', '#62395f', '#8b5a7e', '#b08a4e'; s = Sheet(g, 1, 1.25); ground(s, '#5a345a', 'worm')
    def snake(c):
        n = 420; R = .215; P = []
        for i in range(n + 1):
            t = i / n; a = PI / 2 + .3 + t * (2 * PI - .42); rr = R + .009 * math.sin(a * 9) * min(1, 6 * t) * min(1, 6 * (1 - t)); P.append((rr * math.cos(a), rr * math.sin(a), .004 + .022 * math.sin(PI * min(1, t * .62)) ** .8, a))
        for x, y, w, a in P: c.arc(x, y, w + .005, 0, 2 * PI); fill(c, g)
        for x, y, w, a in P: c.arc(x, y, w, 0, 2 * PI); fill(c, l)
        for i in range(24, n - 8, 11): x, y, w, a = P[i]; c.save(); c.translate(x, y); c.rotate(a); c.move_to(-w * .8, 0); c.line_to(0, .0085); c.line_to(w * .8, 0); c.line_to(0, -.0085); c.close_path(); fill(c, m if i % 2 else au); c.restore()
        x, y, w, a = P[-1]; c.save(); c.translate(x, y); c.rotate(a + PI / 2 - .1); c.move_to(-.03, -.02); c.curve_to(0, -.042, .045, -.03, .07, 0); c.curve_to(.045, .03, 0, .042, -.03, .02); fill(c, l)
        for sy in (-1, 1): c.arc(.022, sy * .015, .0065, 0, 2 * PI); fill(c, au)
        c.restore()
    def poppy(c):
        stem(c, [(0, -.16), (.01, -.1), (-.01, -.05), (0, 0)], m, .011); c.arc(0, .035, .052, 0, 2 * PI); fill(c, au); c.move_to(-.045, .085); c.line_to(.045, .085); line(c, au, .017)
        for i in range(-3, 4): c.move_to(i * .013, .0); c.curve_to(i * .02, .03, i * .02, .05, i * .012, .08); line(c, '#7c5c38', .004)
        for sx in (-1, 1): c.save(); c.scale(sx, 1); leaf(c, 0, -.13, .13, .05, .6, m, g); leaf(c, 0, -.08, .09, .035, .9, l, g); c.restore()
    def key(c):
        c.arc(0, .1, .035, 0, 2 * PI); line(c, au, .011); c.move_to(0, .065); c.line_to(0, -.1); line(c, au, .011); c.rectangle(.0, -.1, .04, .014); c.rectangle(0, -.07, .03, .012); fill(c, au)
        for sx in (-1, 1): c.save(); c.scale(sx, 1); scroll(c, .1, .0, .06, PI, 1.3, m, .012, .005, -1); leaf(c, .05, -.06, .1, .035, -.6, m, None); c.restore()
    for (x, y) in ((.5, .625), (0, 0)): s.put(snake, x, y, 0, 1.12); s.put(poppy, x, y - .01, 0, 1.1)
    for (x, y) in ((0, .625), (.5, 0)): s.put(key, x, y, 0, 1.02)
    return s, .5
PAPERS = {'parlor': parlor, 'hall': hall, 'music': music, 'library': library, 'map': map_, 'land': land, 'wing': wing, 'society': society, 'penelope': penelope, 'seance': seance, 'astro': astro, 'occult': occult}

RAIL = {'parlor': 2.4, 'hall': 2.5, 'music': 2.5, 'library': 2.6, 'map': 2.86, 'land': 2.5, 'wing': 2.5, 'society': 2.5, 'penelope': 2.3, 'seance': 2.4, 'astro': 2.5, 'occult': 2.4}
FR = {'parlor': ('#525f40', '#74845a', '#93a067', '#b99f58'), 'hall': ('#7c302f', '#a84a45', '#c4685a', '#c79a55'), 'library': ('#6f2b25', '#8d3f33', '#a9543f', '#c08e48'), 'land': ('#574570', '#7d8a5e', '#b79ac4', '#cdb8d6'),
      'wing': ('#5a4330', '#80664a', '#a5895c', '#c9ad74'), 'society': ('#3e4d55', '#5b6d75', '#7e9094', '#b89d61'), 'seance': ('#682f52', '#924a75', '#b0678c', '#b99a5a'), 'occult': ('#3f2342', '#62395f', '#8b5a7e', '#b08a4e'),
      'music': ('#32564c', '#4a7a6b', '#7fa899', '#c0a45e'), 'map': ('#3a4b6c', '#566c93', '#8499b5', '#bfa467'), 'astro': ('#29395e', '#41568a', '#7d90b8', '#c6ab69'), 'penelope': ('#a48d66', '#7c8a62', '#b4685c', '#d8c08a')}
def frieze(r, h):
    """the band above the picture rail, h metres high: one repeat is 1 wide"""
    g, m, l, au = FR[r]; w = .62; H = h / w; s = Sheet(g, 1, H); k = min(1., H / .9); y0 = H * .44
    for y, c_, t in ((.035, au, .012), (.06, m, .006), (H - .035, au, .012), (H - .06, m, .006)):
        s.put(lambda c: (c.move_to(-.1, 0), c.line_to(1.1, 0), line(c, c_, t)), 0, y)
    if r == 'music':                                          # a tune, going round the room for ever
        for i in range(5): s.put(lambda c: (c.move_to(-.1, 0), c.line_to(1.1, 0), line(c, l, .005)), 0, y0 - .12 * k + i * .06 * k)
        for x, n, up in ((.08, 0, 1), (.21, 2, 1), (.33, 1, 1), (.46, 4, 0), (.59, 3, 1), (.7, 5, 0), (.81, 6, 0), (.93, 3, 1)):
            def note(c, up=up): c.save(); c.rotate(.35); c.scale(1, .72); c.arc(0, 0, .034, 0, 2 * PI); c.restore(); fill(c, au); sx = .029 if up else -.029; c.move_to(sx, .01 if up else -.01); c.line_to(sx, .2 if up else -.2); line(c, au, .008)
            s.put(note, x, y0 - .12 * k + n * .03 * k, 0, k)
    elif r == 'astro':                                        # the moon, from new to full and back
        for i in range(8):
            def ph(c, i=i):
                R_ = .05; c.arc(0, 0, R_, 0, 2 * PI); fill(c, m); f = math.cos(i / 8 * 2 * PI); c.new_path(); sg = 1 if i <= 4 else -1
                if i: c.arc(0, 0, R_, -PI / 2, PI / 2) if sg > 0 else c.arc(0, 0, R_, PI / 2, 3 * PI / 2); n = 24; [c.line_to(sg * f * R_ * math.cos(b), (sg if True else 1) * R_ * math.sin(b)) for b in [PI / 2 - q * PI / n for q in range(n + 1)]]; c.close_path(); fill(c, au)
            s.put(ph, (i + .5) / 8, y0 + .02, 0, 1.05); s.put(lambda c: star(c, 0, 0, .022, 4, l, .25), i / 8, y0 + .02 + (.09 if i % 2 else -.09) * k)
    elif r == 'map':                                          # a cable, and running surf
        for i in range(4): s.put(lambda c: (scroll(c, 0, 0, .1, PI, 1.4, l, .018, .006, -1), c.move_to(-.1, 0), c.curve_to(-.12, -.12, .1, -.15, .16, .02), line(c, m, .02)), (i + .5) / 4, y0, 0, k * .9)
        for i in range(8): s.put(lambda c: (c.arc(0, 0, .011, 0, 2 * PI), fill(c, au)), i / 8, y0 - .2 * k)
    elif r == 'penelope':
        for i in range(4): s.put(lambda c: flower(c, 0, 0, .045, 5, l, au), (i + .5) / 4, y0); s.put(lambda c: (leaf(c, -.1, 0, .09, .035, .3, m), leaf(c, .1, 0, .09, .035, PI - .3, m)), i / 4, y0)
    else:                                                     # palmettes, with flowers hung in swags between them
        def swag(c):
            for t in range(15):
                u = t / 14; x = -.5 + u; y = .16 - .36 * (1 - (2 * u - 1) ** 2); a = math.atan2(-.36 * -4 * (2 * u - 1) * -1, 1) if False else math.atan(1.44 * (2 * u - 1)); z = .05 + .05 * math.sin(PI * u)
                for sg in (-1, 1): leaf(c, x, y, z * 1.5, z * .62, a + sg * .8 + (PI if u < .5 else 0), m, g)
            for t in range(9): u = (t + .5) / 9; x = -.5 + u; y = .16 - .36 * (1 - (2 * u - 1) ** 2); flower(c, x, y, .026 + .03 * math.sin(PI * u), 5 + t % 2, l if t % 2 else au, g)
        s.put(swag, .5, y0 + .05 * k, 0, k if k < 1 else 1); s.c.save()
        s.c.restore(); s.put(lambda c: (fan(c, 0, -.12, .32, 7, 1.15, l, g, .2), fan(c, 0, -.12, .15, 5, .9, au, g, .2), c.arc(0, -.13, .035, 0, 2 * PI), fill(c, au)), 0, y0 + .06 * k, 0, k)
        for sx in (-1, 1): s.put(lambda c: scroll(c, .13, -.13, .06, PI, 1.2, au, .014, .006, 1), 0, y0 + .06 * k, 0, k, sx < 0)
    return s, w

def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def tris(room, mesh, *mats):
    f = os.path.join(OUT, '%s-%s.json' % (room, mesh)); subprocess.run(['node', os.path.join(ROOT, 'tools/glb_tris.mjs'), room, f, mesh, *mats, '*'], check=True, stdout=subprocess.DEVNULL); return json.load(open(f))
def master(room, name):
    """the map as it was before any of this, so that painting twice is the same as painting once"""
    return np.asarray(Image.open(io.BytesIO(subprocess.check_output(['git', '-C', ROOT, 'show', '%s:assets/%s-baked/%s' % (BASE, room, name)]))).convert('RGB'))
def lay(T, PX=4096, grow=7):
    """for the triangles T (rows of u, v, x, y, z): which pixels of the map they own, and where in the room each one is"""
    own = np.zeros((PX, PX), np.uint8); pos = np.zeros((PX, PX, 3), np.float32); nrm = np.zeros((PX, PX), np.uint8); best = np.full((PX, PX), 1e9, np.float32)
    for q in np.asarray(T, np.float64).reshape(-1, 3, 5):
        p = q[:, :2] * PX - .5; A = np.array([p[1] - p[0], p[2] - p[0]]).T; det = np.linalg.det(A)
        if abs(det) < 1e-6: continue
        x0, y0 = np.floor(p.min(0) - grow).astype(int).clip(0, PX - 1); x1, y1 = np.ceil(p.max(0) + grow).astype(int).clip(0, PX - 1); X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); I = np.linalg.inv(A)
        a = I[0, 0] * (X - p[0, 0]) + I[0, 1] * (Y - p[0, 1]); b = I[1, 0] * (X - p[0, 0]) + I[1, 1] * (Y - p[0, 1]); e = np.sqrt(abs(det)); L = [np.linalg.norm(p[(i + 1) % 3] - p[i]) for i in range(3)]
        out = np.maximum.reduce([-a * abs(det) / L[2], -b * abs(det) / L[0], (a + b - 1) * abs(det) / L[1]])                       # pixels outside the triangle; less than nought inside
        win = (slice(y0, y1 + 1), slice(x0, x1 + 1)); take = (out < grow) & (np.maximum(out, 0) < best[win]); best[win][take] = np.maximum(out, 0)[take]; own[win][take] = 1
        P = q[0, 2:] + a[..., None] * (q[1, 2:] - q[0, 2:]) + b[..., None] * (q[2, 2:] - q[0, 2:]); pos[win][take] = P[take]; n = np.abs(np.cross(q[1, 2:] - q[0, 2:], q[2, 2:] - q[0, 2:])); nrm[win][take] = int(np.argmax(n))
    return own, pos, nrm, best
def others(all_, mine, PX=4096):
    m = np.zeros((PX, PX), np.uint8)
    for k, T in all_.items():
        if k in mine: continue
        for q in np.asarray([[r[0], r[1]] for r in T]).reshape(-1, 3, 2): cv2.fillConvexPoly(m, np.round((q * PX - .5) * 16).astype(np.int32), 1, shift=4)
    return m
def pick(sheet, w, u, v):
    """the sheet's colour at u, v metres, in light, not in screen numbers"""
    a = lin(sheet.array()); px = a.shape[1] / w; dens = 300.; k = max(1., px / dens / 1.15); a = cv2.GaussianBlur(np.tile(a, (3, 3, 1)), (0, 0), k * .5)[a.shape[0]:2 * a.shape[0], a.shape[1]:2 * a.shape[1]].astype(np.float32)
    pad = 2; b = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode='wrap'); mx = ((u * px) % a.shape[1] + pad - .5).astype(np.float32); my = ((-v * px) % a.shape[0] + pad - .5).astype(np.float32); return cv2.remap(b, mx, my, cv2.INTER_LINEAR)
DIM = {'occult': .74, 'penelope': .92}                      # lighter or darker than the paper it replaces
def hang(old, al, mat, room_of, H, base=0.):
    """papers the surfaces of one material on a map. room_of(x, y, z) says whose paper hangs where (names, as an array)"""
    own, pos, nrm, d = lay(al[mat]); own[(others(al, (mat,)) > 0) & (d > 0)] = 0; ok = own > 0; core = ok & (d <= 0); im = old.copy()
    z = pos[..., 2]; u = np.where(nrm == 0, pos[..., 1], pos[..., 0]); who = room_of(pos[..., 0], pos[..., 1], z); lum = np.array([.2126, .7152, .0722]); note = []
    for r in np.unique(who[ok]):
        me = ok & (who == r); zz = z - base; rail = RAIL[r]; s, w = PAPERS[r](); new = pick(s, w, u + w / 2, zz - rail); f, fw = frieze(r, H - .12 - rail); new = np.where((zz > rail)[..., None], pick(f, fw, u + fw / 2, zz - rail), new)
        c = core & (who == r); c = c if c.sum() > 50 else me; k = float((lin(old[c][::5] / 255.) @ lum).mean() / max(1e-6, (new[c][::5] @ lum).mean())) * 1.12 * DIM.get(r, 1); note.append('%s %.2f' % (r, k))
        rng = np.random.default_rng(7); age = cv2.GaussianBlur(rng.normal(0, 1, (512, 512)).astype(np.float32), (0, 0), 14); age /= age.std(); stain = 1 + .05 * cv2.remap(np.tile(age, (2, 2)), ((u * 90) % 512).astype(np.float32), ((z * 90) % 512).astype(np.float32), cv2.INTER_LINEAR)
        new = srgb(new * k * (stain * (1 + .05 * rng.normal(0, 1, u.shape).astype(np.float32)))[..., None]); im[me] = np.clip(new[me] * 255 + .5, 0, 255).astype(np.uint8)
    print('   hung on', mat, ', '.join(note), flush=True); return im
def shadows(room, im, al, D):
    """the soft shadow of each picture that tools/dress.py hung (tools/dress/<room>.json), laid on the paper round it"""
    f = os.path.join(ROOT, 'tools/dress/%s.json' % room); L = json.load(open(f))['shadows'] if os.path.exists(f) else []
    if not L: return im
    own, pos, nrm, d = lay(al['wall']); own[(others(al, ('wall',)) > 0) & (d > 0)] = 0; k = np.ones(own.shape, np.float32); W, H = D[0] / 2, D[1] / 2; side = {'front': (1, H), 'back': (1, -H), 'left': (0, -W), 'right': (0, W)}; st = lambda q: 1 / (1 + np.exp(-np.clip(q, -30, 30)))
    for wall, u, z, w, h in L:
        ax, at = side[wall]; me = (own > 0) & (nrm == ax) & (np.abs(pos[..., ax] - at) < .06) & (np.abs(pos[..., 1 - ax] - u) < w / 2 + .12) & (np.abs(pos[..., 2] - z) < h / 2 + .14); U, Z = pos[..., 1 - ax][me] - u, pos[..., 2][me] - z
        for drop, soft, much in ((.006, .006, .4), (.03, .016, .34)): k[me] *= 1 - much * st((w / 2 - np.abs(U)) / soft) * st((h / 2 - np.abs(Z + drop)) / soft)
    return np.clip(im * k[..., None], 0, 255).astype(np.uint8)
def paint(room):
    D = json.load(open(os.path.join(ROOT, 'assets/%s-baked/room.json' % room)))['size']; al = tris(room, 'shell', 'wall'); im = shadows(room, hang(master(room, 'alb-shell.webp'), al, 'wall', lambda x, y, z: np.full(x.shape, room), D[2]), al, D)
    p = os.path.join(ROOT, 'assets/%s-baked/alb-shell.webp' % room); Image.fromarray(im).save(p, quality=86, method=6); print('%-9s %d kB' % (room, os.path.getsize(p) // 1000), flush=True)

def main():
    what, rooms = sys.argv[1], sys.argv[2:]; rooms = list(PAPERS) if rooms == ['all'] else rooms; os.makedirs(OUT, exist_ok=True)
    for r in rooms:
        if what == 'tile':
            for n, s in (('tile', PAPERS[r]()[0]), ('frieze', frieze(r, .72)[0])): a = np.tile(s.array(), (2, 2, 1)); Image.fromarray((a * 255).astype(np.uint8)).resize((760, int(760 * a.shape[0] / a.shape[1])), Image.LANCZOS).crop((0, 0, 760, 760)).save(os.path.join(OUT, '%s-%s.png' % (n, r)))
        else: paint(r)
if __name__ == '__main__': main()

# Lamp props for the house (16 Dec 2026): a brass gas wall sconce with a frosted tulip shade, and a kerosene table lamp.
# The flames and glow are live on the page (assets/rooms.js lights), so these are drawn unlit.
import math, cairocffi as cairo
OUT = 'assets/rooms/'
def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); c.set_line_join(cairo.LINE_JOIN_ROUND); return s, c
def lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *[v / 255 for v in col[:3]], col[3] / 255 if len(col) > 3 else 1)
    c.set_source(g)
BRASS = [(0, (120, 86, 36)), (.45, (226, 186, 100)), (.55, (240, 206, 126)), (1, (110, 78, 30))]
INK = (.12, .08, .05)

def gas():            # 120 x 220 (drawn at 2x for a 60 x 110 spot on the wall)
    s, c = surf(120, 220)
    lin(c, 40, 0, 80, 0, BRASS); c.arc(60, 150, 26, 0, 2 * math.pi); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()   # backplate
    lin(c, 0, 120, 0, 160, BRASS); c.move_to(60, 150); c.curve_to(60, 120, 60, 112, 60, 104); c.set_line_width(10); c.stroke()            # arm up
    lin(c, 40, 0, 80, 0, BRASS); c.rectangle(46, 96, 28, 12); c.fill()                                                                      # gallery
    # frosted tulip shade, open at the top
    lin(c, 22, 0, 98, 0, [(0, (200, 196, 184, 235)), (.4, (246, 242, 230, 240)), (1, (190, 184, 170, 235))])
    c.move_to(50, 100); c.curve_to(24, 90, 18, 50, 26, 22); c.line_to(94, 22); c.curve_to(102, 50, 96, 90, 70, 100); c.close_path(); c.fill_preserve()
    c.set_source_rgba(*INK, .8); c.set_line_width(2.5); c.stroke()
    c.set_source_rgba(1, 1, 1, .5); c.set_line_width(3); c.move_to(36, 30); c.curve_to(30, 50, 34, 76, 46, 90); c.stroke()
    c.set_source_rgba(.5, .45, .4, .5); c.set_line_width(2)
    for k in range(4): c.move_to(30 + k * 20, 24); c.line_to(32 + k * 18, 30); c.stroke()                                                   # crimped rim
    lin(c, 40, 0, 80, 0, BRASS); c.rectangle(54, 196, 12, 18); c.fill()                                                                     # gas tap
    c.arc(60, 214, 7, 0, 2 * math.pi); c.fill()
    s.write_to_png(OUT + 'lamp-gas.png')

def oil():            # 120 x 300 (60 x 150 on a table)
    s, c = surf(120, 300)
    # chimney
    lin(c, 40, 0, 80, 0, [(0, (230, 236, 236, 90)), (.35, (255, 255, 255, 170)), (.6, (240, 246, 246, 70)), (1, (220, 226, 226, 110))])
    c.move_to(50, 20); c.line_to(70, 20); c.curve_to(72, 60, 72, 70, 82, 96); c.curve_to(92, 120, 86, 146, 76, 150); c.line_to(44, 150)
    c.curve_to(34, 146, 28, 120, 38, 96); c.curve_to(48, 70, 48, 60, 50, 20); c.close_path(); c.fill_preserve()
    c.set_source_rgba(*INK, .55); c.set_line_width(2); c.stroke()
    # wick and burner
    c.set_source_rgb(.22, .16, .1); c.rectangle(56, 128, 8, 16); c.fill()
    lin(c, 30, 0, 90, 0, BRASS); c.rectangle(32, 148, 56, 18); c.fill(); c.rectangle(40, 166, 40, 10); c.fill()
    c.arc(92, 158, 5, 0, 2 * math.pi); c.fill()                                                                                             # wick key
    # glass font with oil in it
    lin(c, 14, 0, 106, 0, [(0, (110, 60, 40, 220)), (.4, (190, 110, 70, 230)), (.6, (220, 150, 100, 235)), (1, (100, 54, 36, 220))])
    c.move_to(36, 176); c.curve_to(6, 186, 6, 236, 40, 246); c.line_to(80, 246); c.curve_to(114, 236, 114, 186, 84, 176); c.close_path(); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    c.set_source_rgba(1, .9, .7, .45); c.set_line_width(4); c.move_to(26, 196); c.curve_to(22, 210, 24, 226, 34, 236); c.stroke()
    # brass foot
    lin(c, 20, 0, 100, 0, BRASS); c.move_to(48, 246); c.line_to(72, 246); c.line_to(76, 266); c.curve_to(100, 272, 104, 286, 100, 292)
    c.line_to(20, 292); c.curve_to(16, 286, 20, 272, 44, 266); c.close_path(); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2); c.stroke()
    s.write_to_png(OUT + 'lamp-oil.png')

if __name__ == '__main__': gas(); oil(); print('ok')

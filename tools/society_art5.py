"""Max's extra bookshelves over his bed (Marie, 11 Dec): two long shelves, crammed, a little green-and-black dragon as a bookend."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from society_art3 import *            # noqa
from PIL import Image, ImageDraw
def bedshelf():
    k = 2; im = Image.new('RGBA', (400 * k, 128 * k), (0, 0, 0, 0))
    im.alpha_composite(bookshelf(400, 21), (0, 0)); im.alpha_composite(bookshelf(400, 34), (0, 64 * k))
    d = ImageDraw.Draw(im); S = lambda *v: tuple(int(x * k) for x in v)
    # a small dragon bookend on the top shelf, right end: green with black wings
    d.polygon(S(360, 52, 394, 52, 390, 38, 372, 30, 366, 40), fill=(40, 120, 60, 255))
    d.polygon(S(372, 32, 382, 12, 388, 30), fill=(20, 20, 24, 255)); d.polygon(S(366, 36, 356, 18, 372, 30), fill=(20, 20, 24, 255))
    d.ellipse(S(386, 30, 398, 42), fill=(40, 120, 60, 255)); d.ellipse(S(392, 33, 395, 36), fill=(230, 200, 60, 255))
    return im
if __name__ == '__main__':
    save(bedshelf(), 'g-shelf-bed'); print('ok')

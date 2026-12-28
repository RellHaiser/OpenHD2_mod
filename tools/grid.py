"""grid.py PHOTO OUT x0,y0,x1,y1 [x0,y0,x1,y1 ...] [--zoom 3] [--step 20] [--flip] : pieces of a photo, enlarged, with a pixel grid (numbers = pixels of the photo) to read outlines from. One picture per piece: OUT_1.png, ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]; opt = lambda n, d: float(a.pop(a.index(n) + 1)) if n in a else d
z, s = opt('--zoom', 3), int(opt('--step', 20)); flip = '--flip' in a; a = [x for x in a if not x.startswith('--')]
im = Image.open(a[0]).convert('RGB'); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; f = ImageFont.truetype('arial.ttf', 13)
for i, b in enumerate(a[2:], 1):
    x0, y0, x1, y1 = map(int, b.split(',')); o = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.LANCZOS); d = ImageDraw.Draw(o, 'RGBA')
    for x in range(-(-x0 // s) * s, x1, s): X = (x - x0) * z; d.line((X, 0, X, o.height), fill=(255, 0, 0, 150 if x % (5 * s) == 0 else 60)); (x % (2 * s) == 0) and d.text((X + 2, 1), str(x), font=f, fill=(255, 0, 0))
    for y in range(-(-y0 // s) * s, y1, s): Y = (y - y0) * z; d.line((0, Y, o.width, Y), fill=(0, 0, 255, 150 if y % (5 * s) == 0 else 60)); d.text((2, Y + 1), str(y), font=f, fill=(0, 0, 255))
    o.save('%s_%d.png' % (a[1], i)); print(o.size)

"""grid.py PHOTO OUT.png x0 y0 x1 y1 [step] [bright] : a crop of a photo enlarged to about 1,900 pixels with a grid of its own pixel numbers, to read outlines from."""
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

p, out, *a = sys.argv[1:]
x0, y0, x1, y1 = map(int, a[:4])
st = int(a[4]) if len(a) > 4 else 50
im = Image.open(p).convert("RGB").crop((x0, y0, x1, y1))
k = 1900 / (x1 - x0)
im = im.resize((1900, int((y1 - y0) * k)), 3)
if len(a) > 5:
    im = ImageEnhance.Brightness(im).enhance(float(a[5]))
d, f = ImageDraw.Draw(im, "RGBA"), ImageFont.truetype("arial.ttf", 15)
for x in range(-(-x0 // st) * st, x1, st):
    d.line([((x - x0) * k, 0), ((x - x0) * k, im.height)], fill=(255, 0, 0, 110)); d.text(((x - x0) * k + 2, 0), str(x), fill=(255, 0, 0, 255), font=f)
for y in range(-(-y0 // st) * st, y1, st):
    d.line([(0, (y - y0) * k), (1900, (y - y0) * k)], fill=(0, 90, 255, 110)); d.text((2, (y - y0) * k + 1), str(y), fill=(0, 60, 255, 255), font=f)
im.save(out)

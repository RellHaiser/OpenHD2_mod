"""maps.py : the painted skins as .bmp (24 bit, like the guns') in pack/Maps. The inside of the sleeve (the corner of the hand's texture) is dark."""
import os
import numpy as np
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__))
for src, out in (('hand_skin', 'FPV_SKIN1'), ('fore_skin', 'FPV_SKIN2')):
    im = np.array(Image.open(A + '/work/%s.png' % src).convert('RGB'))
    if src == 'hand_skin':
        im[:24, :24] = (24, 19, 15)
    Image.fromarray(im).save(A + '/pack/Maps/%s.BMP' % out)
    print(out, im.shape)

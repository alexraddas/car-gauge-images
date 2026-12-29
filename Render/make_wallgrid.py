"""Grid of the 300ZX and Monza panels, drawn 720 x 1740 instead of 600 x 780 for the tall Lock Screen view."""
import numpy as np
from PIL import Image
Z=4
def lines(n,first,step,w):              # how much of each pixel is covered by a line
    x=(np.arange(n*Z)+.5)/Z-first; d=np.abs((x+step/2)%step-step/2); return np.clip((w/2-d)*Z+.5,0,1)
for car,step,w in(("z31",24,.8),("monza",15,2.2)):
    a=np.maximum(lines(720,60,step,w)[None,:],lines(1740,480,step,w)[:,None])
    Image.fromarray((a*255+.5).astype(np.uint8)).save("dg_%s_wallgrid.png"%car)

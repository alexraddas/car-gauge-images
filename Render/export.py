"""Copies finished renders into the app as 8-bit PNG: export.py <renderdir> <car> [...]"""
import sys,glob,os
import numpy as np
from PIL import Image
src,cars=sys.argv[1],sys.argv[2:]; dst=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../Resources/Gauge")
for c in cars:
    n=0
    for f in sorted(glob.glob(f"{src}/{c}_*.png")):
        b=os.path.basename(f)
        if "beauty" in b or "_digit_" in b: continue      # digits go through make_digits.py
        opaque=any(k in b for k in("_dial","_on.","_off."))
        Image.open(f).convert("RGB" if opaque else "RGBA").save(f"{dst}/{b}",optimize=True); n+=1
    print(c,n)

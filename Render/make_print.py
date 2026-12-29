"""Builds the dial print mask (white ink on black) to the measured proportions of the
R-Sport tach. Geometry is in 'art px' (400 px dial, centre 200,200).
Lettering outlines and font: github.com/whitfijs-jw/Volvo240-DigitalDash (MIT)."""
import sys, math, re, subprocess, os
from xml.etree import ElementTree as E
from PIL import Image, ImageDraw, ImageFont
svg, font, out = sys.argv[1:4]
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
U=2.15/200                 # Blender units per art px
PW,PH=4.10,5.33            # plate size, pivot at centre
PX=800                     # mask px per unit
W,H=int(PW*PX),int(PH*PX)
k=U*PX
def P(x,y): return (W/2+(x-200)*k, H/2+(y-200)*k)
img=Image.new("L",(W,H),0); d=ImageDraw.Draw(img)
def ang(v): return 342.7+(v-10)*10/3
def quad(a,r0,r1,w):
    t=math.radians(a); ux,uy=math.sin(t),-math.cos(t); vx,vy=-uy,ux
    d.polygon([P(200+ux*r+vx*s*w/2,200+uy*r+vy*s*w/2) for r,s in((r0,-1),(r1,-1),(r1,1),(r0,1))],fill=255)
for v in [4]+list(range(10,81,10)): quad(ang(v),152.5,179.5,6.6)
for v in range(6,80,2):
    if v%10: quad(ang(v),173,178.6,5.8)
def text(s,x0,y0,x1,y1):
    f=ImageFont.truetype(font,900); b=f.getbbox(s)
    t=Image.new("L",(b[2]-b[0],b[3]-b[1]),0); ImageDraw.Draw(t).text((-b[0],-b[1]),s,font=f,fill=255)
    t=t.crop(t.getbbox()); a,b_=P(x0,y0); c,e=P(x1,y1)
    t=t.resize((round(c-a),round(e-b_)),Image.LANCZOS); img.paste(255,(round(a),round(b_)),t)
for s,x0,y0,x1,y1 in [("10",147,60,177,87),("20",217,60,262,87),("30",274,106,320,133),("40",306,174,348,201),
  ("50",286,241,332,268),("60",241,300,287,327),("70",171,321,215,348),("80",94,289,140,316),("4",106,81,125,108),
  ("UPM",181,107,223,124),("100",194,128,223,142),("RPM",181,144,223,161)]: text(s,x0,y0,x1,y1)
# small multiplication sign
for a in (1,-1):
    p=[(181.5,133.5-3.4*a),(188.5,133.5+3.4*a)]
    d.line([P(*p[0]),P(*p[1])],fill=255,width=int(2.0*k))
# VOLVO wordmark: moved in from the real dial (x 21-111) so the scale can fill the screen
r=E.parse(svg).getroot(); N="{http://www.w3.org/2000/svg}path"
ds=[p.get("d") for i in ("path2842","path2844","path2846","path2848","path2850") for p in r.iter(N) if p.get("id")==i]
open("_v.html","w").write('<body style="margin:0;background:#000"><svg id=s width=2400 height=500>%s</svg><script>const s=document.getElementById("s");let b=s.getBBox();s.setAttribute("viewBox",[b.x-5,b.y-5,b.width+10,b.height+10].join(" "));s.setAttribute("preserveAspectRatio","xMidYMid")</script>'%"".join('<path fill="#fff" fill-rule="evenodd" d="%s"/>'%x for x in ds))
subprocess.run([CH,"--headless=new","--disable-gpu","--hide-scrollbars","--window-size=2400,500","--virtual-time-budget=1500","--screenshot="+os.path.abspath("_v.png"),"file://"+os.path.abspath("_v.html")],stderr=subprocess.DEVNULL)
t=Image.open("_v.png").convert("L"); t=t.crop(t.point(lambda v:255*(v>100)).getbbox())
a,b=P(65,165.5); c,e=P(155,177.5); t=t.resize((round(c-a),round(e-b)),Image.LANCZOS); img.paste(255,(round(a),round(b)),t)
os.remove("_v.html"); os.remove("_v.png")
img.save(out); print(img.size)

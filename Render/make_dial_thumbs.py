"""Pictures of the VW dials and the ones in sets/ for the phone app's list, drawn the way the watch draws them: make_dial_thumbs.py [out dir] [dial ...]
Uses the finished images in Resources/Gauge."""
import os,sys,math
from PIL import Image
from cars import K
from cars import DIALS
from vw import VW,FIRST
H=os.path.dirname(os.path.abspath(__file__)); G=H+"/../Resources/Gauge/"; OUT=sys.argv[1] if len(sys.argv)>1 else H+"/../Phone/Thumbs"
W,T=844,1028
def put(img,sp,cx,cy,deg,wu,hu,oy,u):       # sprite wu x hu units, its centre oy units above the turning point, turned clockwise
    t=math.radians(deg); c,s=math.cos(t),math.sin(t); kx,ky=sp.width/(wu*u),sp.height/(hu*u)
    m=(c*kx,s*kx,sp.width/2-kx*(c*cx+s*cy),-s*ky,c*ky,sp.height/2+oy*u*ky-ky*(-s*cx+c*cy))
    img.alpha_composite(sp.transform(img.size,Image.AFFINE,m,Image.BICUBIC))
only=sys.argv[2:]
for id,C,kind,first in [(i,v[2],v[3]["kind"],FIRST) for i,v in VW.items()]+[(i,d["look"],d["kind"],d["look"]["first"]) for i,d in DIALS.items()]:
    if only and id not in only: continue
    for m in("day","night"):
        d=Image.open(f"{G}{id}_{m}_dial.png").convert("RGBA").resize((W,round(W*1.3)),Image.LANCZOS); y=(d.height-T)//2; im=d.crop((0,y,W,y+T))
        u=W/(C["view"]*K); cx,cy=W/2,T/2; S=lambda n:Image.open(f"{G}{C['family']}_{m}_{n}.png").convert("RGBA")
        if C["sub"]:
            k=K*u; b=S("sub_14").resize((round(k),round(.6*k)),Image.LANCZOS); im.alpha_composite(b,(round(cx-k/2),round(cy+.5*k)))
        if kind=="clock":
            for n,a in(("hour",304.5),("minute",54)): i=round(a/10)%36; put(im,S(f"{n}_{i:02d}"),cx,cy,a,1.8*K,1.8*K,0,u)      # 10:09
        else:
            a=C["a0"]+C["stops"][2]+.5*(C["stops"][3]-C["stops"][2]); i=round((a-first)/5); put(im,S(f"needle_{i:02d}"),cx,cy,a,1.7,3.7,.70,u)
        im.convert("RGB").resize((422,514),Image.LANCZOS).save(f"{OUT}/{id}_{m}.jpg",quality=88)
print(len(only) or len(VW)+len(DIALS),"dials")

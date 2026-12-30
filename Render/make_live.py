"""Compact tall images and their measurements for a wallpaper that an app draws, such as on Android:
make_live.py <render_live.sh output> [car ...]     writes ../Android/<car>/*.webp and ../Android/gauges.json"""
import sys,os,glob,json,fcntl
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from cars import CARS,DIALS,K,LOOK,needle_angle
from vw import VW
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=sys.argv[1]; OUT=os.path.join(HERE,"../Android"); W,H=1320,2868; JS=f"{OUT}/gauges.json"
DIG="digifiz audi z31 orca tundra monza incas vector".split(); cars=sys.argv[2:] or ["volvo"]+[c for c in CARS if c!="starter" and c not in VW and c not in DIALS]+DIG
def fade(img,vw,vy):    # night: the light dies away above the dial, where the clock goes. Same as make_wallpaper.py
    y=vy+(H/2-np.arange(H)-.5)/(W/vw); t=np.clip((y-1.95)/(3.2-1.95),0,1); return img*(1-(t*t*(3-2*t))*.97)[:,None,None]
def save(job):
    f,out,kind,vw,vy=job
    if os.path.exists(out) and os.path.getmtime(out)>=os.path.getmtime(f): return     # already converted
    im=Image.open(f)
    if kind=="full":
        im=im.convert("RGB")
        if "night" in os.path.basename(f): im=Image.fromarray((np.clip(fade(np.asarray(im,np.float32),vw,vy),0,255)+.5).astype(np.uint8))
        im.save(out,"WEBP",quality=93,method=6)
    else: im.convert("RGBA").save(out,"WEBP",quality=90,alpha_quality=75,method=6)
os.makedirs(OUT,exist_ok=True); book={}
r1=lambda *v:[round(x,2) for x in v]
for car in cars:
    os.makedirs(f"{OUT}/{car}",exist_ok=True); digital=car in DIG; pre="" if car=="volvo" else car+"_"; vy=.93; rest,top,idle,limit=LOOK[car]
    if digital: vw=2.2*1.78/.95; vy=.73; unit=W/vw
    else: vw=3.95 if car=="volvo" else CARS[car]["view"]*K; vx=.2085 if car=="volvo" else 0; unit=W/vw
    files=[f for m in("day","night") for f in sorted(glob.glob(f"{SRC}/{pre}{m}_*.png"))]
    jobs=[(f,f"{OUT}/{car}/{os.path.basename(f)[len(pre):-4]}.webp","full" if f.endswith(("_dial.png","_on.png","_off.png")) else "part",vw,vy) for f in files]
    with ThreadPoolExecutor(6) as ex: list(ex.map(save,jobs))
    g=dict(kind="digital" if digital else "needle",canvas=[W,H],rest=rest,top=top,idle=idle,limiter=limit)
    if digital:
        w=W*.95; g["panel"]=dict(x=round((W-w)/2,2),y=round(H/2+.73*unit-.65*w,2),width=round(w,2)); g["segments"]=f"Resources/Gauge/{car}.json"
    else:
        at=lambda x,y:r1(W/2+(x-vx)*unit,H/2+(y+vy)*unit)       # x right, y down, in scene units from the middle of the dial
        C=CARS.get(car,{}); p=C.get("pivot",(0,0)); first=309.36 if car=="volvo" else C["a0"]; n=len(glob.glob(f"{SRC}/{pre}day_needle_*.png"))
        w,h=Image.open(f"{SRC}/{pre}day_needle_00.png").size
        g["needle"]=dict(pivot=at(p[0]*K,p[1]*K),image=[w,h],image_pivot=r1(w/2,h/2+.70*unit),first=first,every=5,count=n)
        vals=sorted({rest,*range(0 if car!="volvo" else 10,top+1,10)}|({4} if car=="volvo" else set())); g["scale"]=[[v,round(needle_angle(car,v),2)] for v in vals]
        s=C.get("sub")
        if s and s["aim"] is None:
            q=s.get("crop",(0,.80,1.0,.60)); a=at((q[0]-q[2]/2)*K,(q[1]-q[3]/2)*K); g["small"]=dict(shows="battery",left_top=a,image=list(Image.open(f"{SRC}/{pre}day_sub_00.png").size),count=21)
        if C.get("clock"): z=C["clock"]["pivot"]; g["clock"]=dict(pivot=at(z[0]*K,z[1]*K),image=list(Image.open(f"{SRC}/{pre}day_hour_00.png").size),every=10,count=36)
    book[car]=g; print(car,len(jobs),"images, %.1f MB"%(sum(os.path.getsize(j[1]) for j in jobs)/1e6),flush=True)
with open(JS,"a+") as f:         # locked, so several cars can be converted at the same time
    fcntl.flock(f,fcntl.LOCK_EX); f.seek(0); t=f.read(); old=json.loads(t) if t.strip() else {}; old.update(book); f.seek(0); f.truncate()
    f.write("{\n"+",\n".join(f' "{c}": {json.dumps(old[c])}' for c in sorted(old))+"\n}\n")

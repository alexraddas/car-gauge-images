"""Lock Screen wallpapers for one car, all three movements by day and night:
make_wallpaper.py <car> <render dir> <work dir> <livephoto tool> [out dir]      (needs the WALL=1 renders; the Volvo's are named without a car)
Writes <out>/<car>_<sweep|rev|limiter>_<day|night>.heic/.mov

On an iPhone 18 Pro Max (iOS 27) the Lock Screen played only the stretch just before the still. It looks like a count of
frames, about 12, not a time: a 0.2 s rev showed whole at 60 fps (12 frames), only its second half at 120 fps (24 frames),
and whole again as 0.4 s at 30 fps, which looked best. So every movement is 12 frames long and ends on the still."""
import sys,os,math,json,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from cars import CARS,K
CAR,SRC,WORK,TOOL=sys.argv[1:5]; OUT=sys.argv[5] if len(sys.argv)>5 else os.path.join(HERE,"../Phone/Wallpapers"); GAUGE=os.path.join(HERE,"../Resources/Gauge")
W,H=1320,2868; SMALL=(884,1920); FPS,COUNT,KEY,MOVE=30,90,45,12; VY=.93
# rest and top of the scale, idle, rev limiter; in hundreds of rpm
LOOK=dict(starter=(0,80,9,70),volvo=(2.2,80,9,65),e30=(0,80,9,73),mk2=(0,80,9,71),delta=(0,90,9,67),p911=(0,70,9,65),f40=(0,100,10,78),r32=(0,100,9,80),saab=(0,70,9,60),
 countach=(0,90,10,76),bmw2002=(0,80,9,66),tr250=(0,100,9,72),alfa=(3,80,9,62),miata=(0,80,9,71),rx7=(0,80,9,71),
 digifiz=(0,80,9,74),audi=(0,70,9,67),z31=(0,70,9,64),orca=(0,70,10,66),tundra=(0,60,9,57),monza=(0,66,9,62),incas=(0,70,9,67),vector=(0,80,9,70))
if CAR not in LOOK: sys.exit(f"Add {CAR} to LOOK in make_wallpaper.py first: rest, top, idle and limiter, in hundreds of rpm")
REST,TOP,IDLE,LIMIT=LOOK[CAR]; DIGITAL=CAR not in CARS and CAR!="volvo"
def fade(img,vw,vy):    # night: let the light die away above the dial, where the clock goes
    y=vy+(H/2-np.arange(H)-.5)/(W/vw); t=np.clip((y-1.95)/(3.2-1.95),0,1); return img*(1-(t*t*(3-2*t))*.97)[:,None,None].astype(np.float32)
def load(f): return np.asarray(Image.open(f).convert("RGB"),np.float32)/255
def picture(a): return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))

if not DIGITAL:
    if CAR=="volvo": A0,STEP,VW,VX,PIV=309.36,None,3.95,.2085,(0,0); pre=""
    else: C=CARS[CAR]; A0,VW,VX=C["a0"],C["view"]*K,0; PIV=(C.get("pivot",(0,0))[0]*K,-C.get("pivot",(0,0))[1]*K); pre=CAR+"_"
    PXU=W/VW
    def angle(v):
        if CAR=="volvo": return (v-4)*10/3+322.7
        if CAR=="miata": return A0+float(np.interp(v,range(0,90,10),[0,20.1,56.8,93.5,126.3,162.3,201.9,232.2,264.1]))
        first={"bmw2002":235.0,"saab":240.0,"rx7":243.85}.get(CAR); full=A0+C["step"]*v/10      # some scales start cramped
        return first+(A0+C["step"]-first)*v/10 if first and v<10 else full
    SWING=abs(angle(50)-angle(40))/10; PEAK=REST+106/SWING if CAR!="volvo" else 34
    class Look:
        def __init__(s,mode):
            s.mode=mode; s.dial=load(f"{SRC}/{pre}{mode}_dial.png"); s.sp={}
            if mode=="night": s.dial=fade(s.dial,VW,VY)
            s.small=np.asarray(picture(s.dial).resize(SMALL,Image.LANCZOS),np.float32)/255
        def sprite(s,i):
            if i not in s.sp:
                a=np.asarray(Image.open(f"{SRC}/{pre}{s.mode}_needle_{i:02d}.png").convert("RGBA"),np.float32)/255
                a[...,:3]*=a[...,3:]; s.sp[i]=a          # premultiplied, so frames can be averaged
            return s.sp[i]
        def needle(s,v,size):       # the two nearest renders, turned about the pivot. A render's centre is .70 above the pivot
            d=angle(v); x=max(0,(d-A0)/5); i=int(x); f=x-i; b=s.sprite(i)*(1-f)+(s.sprite(i+1)*f if f>1e-6 else 0)
            h,w=b.shape[:2]; t=math.radians(d); c,q=math.cos(t),math.sin(t); gx,gy=W/size[0],H/size[1]
            px,py=(PIV[0]-VX)*PXU+W/2,H/2-(PIV[1]-VY)*PXU; m=(c*gx,q*gy,w/2-c*px-q*py,-q*gx,c*gy,h/2+.70*PXU+q*px-c*py)
            return np.stack([np.asarray(Image.fromarray(b[...,k]).transform(size,Image.AFFINE,m,Image.BICUBIC)) for k in range(4)],-1)
        def still(s,v): n=s.needle(v,(W,H)); return picture(s.dial*(1-n[...,3:])+n[...,:3])
        def moving(s,value,t,shutter):      # averaged over the time the frame is on screen
            a=[value(t+(j/8-.5)*shutter/FPS) for j in range(9)]; n=int(min(48,max(6,sum(abs(angle(p)-angle(q)) for p,q in zip(a,a[1:]))*1.2)))
            m=sum(s.needle(value(t+((j+.5)/n-.5)*shutter/FPS),SMALL) for j in range(n))/n; return picture(s.small*(1-m[...,3:])+m[...,:3])
else:
    PEAK=38; PW=round(W*.95); X0=(W-PW)/2; PXU=PW/(2.2*1.78); Y0=H/2+.73*PXU-.65*PW      # panel: 95 % of the width, as in gauge_scene_digital.py
    D=json.load(open(f"{GAUGE}/{CAR}.json")); SEG={"0":(0,1,2,3,4,5),"1":(1,2),"2":(0,1,6,4,3),"3":(0,1,6,2,3),"4":(5,6,1,2),"5":(0,5,6,2,3),"6":(0,5,6,4,3,2),"7":(0,1,2),"8":range(7),"9":(0,1,2,3,5,6)," ":()}
    TIME,FUEL,MILES="1009",72,"184213"      # a wallpaper can't know these
    class Look:
        def __init__(s,mode):
            s.mode=mode; s.off,s.on=(load(f"{SRC}/{CAR}_{mode}_{x}.png") for x in("off","on"))
            if mode=="night": s.off,s.on=fade(s.off,W/PXU,.73),fade(s.on,W/PXU,.73)
        def still(s,v):
            v+=.001; sp=v*.6 if CAR=="orca" else v; Q=2; y0=int(Y0); h=int(1.3*PW)+2; mask=Image.new("L",(W*Q,h*Q)); dr=ImageDraw.Draw(mask); strips=[]
            at=lambda p:[((X0+x*PW)*Q,(Y0-y0+y*PW)*Q) for x,y in p]; add=lambda p:dr.polygon(at(p),fill=255)
            def write(txt,cells,pad=" "):
                for c,cell in zip(txt.rjust(len(cells),pad),cells):
                    for i in SEG[c]: add(cell[i])
            if CAR=="digifiz":
                for p in D["rev"][:round(v*.8)]: add(p)
                write(str(int(v)),D["speed"]); write(TIME,D["clock"]); write(str(FUEL),D["fuel"]); write(MILES,D["odo"])
                for p in D["colon"]+(D["light"] if s.mode=="night" else []): add(p)
                halo=(1,.86,.42,.22)
            else:
                halo=D["halo"]; num={"seconds":v,"minutes":sp,"battery":FUEL,"revs":int(v)*100}
                txt={"seconds":str(int(v)),"minutes":str(round(sp*3.75)) if CAR=="orca" else str(int(sp)),"battery":str(FUEL),"revs":str(int(v)*100),"time":TIME,"date":MILES}
                for f in D["fields"]:
                    k,src=f["kind"],f["source"]
                    if k=="digits": write(txt[src],f["digits"],"0" if f["pad"] else " ")
                    elif k=="bars":
                        for a,p in zip(f["at"],f["shapes"]):
                            if a<=num[src]+.001: add(p)
                    elif k=="pick": add(f["shapes"][max([i for i,a in enumerate(f["at"]) if a<=num[src]+.001] or [0])])
                    elif k=="when":
                        if src=="night" and s.mode=="night": add(f["shapes"][0])
                    elif k=="wedge":
                        (px,py),r_=f["shapes"][0][0],f["radius"]; m=f["zero"]+f["turn"]*v-90
                        add([(px,py)]+[(px+r_*math.cos(math.radians(m+f["spread"]*(i/24-.5))),py+r_*math.sin(math.radians(m+f["spread"]*(i/24-.5)))) for i in range(25)])
                    elif k=="strip":
                        n=num.get(src)
                        if f.get("digit") is not None:
                            c=txt[src].rjust(f["of"])[f["digit"]]
                            if c==" ": continue
                            n=int(c)
                        strips.append((f,n))
            m=mask.resize((W,h),Image.LANCZOS); out=s.off.copy(); box=out[y0:y0+h]
            if s.mode=="night": g=np.asarray(m.filter(ImageFilter.GaussianBlur(.012*PW)),np.float32)[...,None]/255*halo[3]; box[:]=box*(1-g)+np.float32(halo[:3])*g
            a=np.asarray(m,np.float32)[...,None]/255; box[:]=box*(1-a)+s.on[y0:y0+h]*a; out=picture(out)
            for f,n in strips:
                w,l=round(f["size"][0]*PW),round(f["size"][1]*PW); im=Image.open(f"{GAUGE}/{CAR}_{s.mode}_{f['image']}.png").convert("RGBA").resize((w,l),Image.LANCZOS)
                lay=Image.new("RGBA",(W,H)); lay.paste(im,(round(X0+f["x"]*PW),round(Y0+(f["anchor"]-f["origin"]-n*f["unit"])*PW))); c=Image.new("L",(W,H)); dc=ImageDraw.Draw(c)
                for p in f["clip"]: dc.polygon([(X0+x*PW,Y0+y*PW) for x,y in p],fill=255)
                out.paste(lay,(0,0),Image.composite(lay.getchannel("A"),Image.new("L",(W,H)),c))
            return out
        def moving(s,value,t,shutter): return s.still(value(t)).resize(SMALL,Image.LANCZOS)      # segments switch, they don't smear

def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def movement(style):
    start,end,top,turn={"sweep":(REST,REST,TOP,.45),"rev":(REST,IDLE,PEAK,.38),"limiter":(LIMIT,LIMIT,LIMIT,0)}[style]
    if DIGITAL: turn=round(turn*MOVE)/MOVE          # so one frame shows the very top
    def value(t):
        x=min(max((t*FPS-(KEY-MOVE))/MOVE,0),1)
        if style=="limiter":        # three uneven bounces of 4 frames: the spark cuts, the needle drops and is kicked back
            k=min(int(x*3+1e-6),2); u=x*3-k; d=(11,7,9)[k]; return LIMIT-d*(ease(u/.5) if u<.5 else 1-ease((u-.5)/.5))
        return start+(top-start)*ease(x/turn) if x<turn else top-(top-end)*ease((x-turn)/(1-turn))
    return start,end,value
os.makedirs(f"{WORK}/frames",exist_ok=True); os.makedirs(OUT,exist_ok=True); sheet=[]
for mode in("day","night"):
    look=Look(mode)
    for style in("sweep","rev","limiter"):
        start,end,value=movement(style); name=lambda n:f"{WORK}/frames/{n:03d}.png"
        for n in range(COUNT):
            if os.path.exists(name(n)): os.remove(name(n))
        s=look.still(end); s.save(f"{WORK}/still.png",compress_level=1); s.resize(SMALL,Image.LANCZOS).save(name(KEY),compress_level=1)
        if start==end: os.link(name(KEY),name(0))
        else: look.still(start).resize(SMALL,Image.LANCZOS).save(name(0),compress_level=1)
        for n in range(1,COUNT):
            if n<=KEY-MOVE: os.link(name(0),name(n))
            elif n>KEY: os.link(name(KEY),name(n))
            elif n<KEY: look.moving(value,n/FPS,.45 if style=="sweep" else .8).save(name(n),compress_level=1)
        sheet.append([Image.open(name(n)).resize((147,319),Image.LANCZOS) for n in range(KEY-MOVE,KEY+1)])
        subprocess.run([TOOL,f"{WORK}/frames",f"{WORK}/still.png",str(KEY),str(FPS),f"{OUT}/{CAR}_{style}_{mode}"],check=True,stdout=subprocess.DEVNULL)
o=Image.new("RGB",(13*150,6*322),"#888")
for r,row in enumerate(sheet):
    for c,im in enumerate(row): o.paste(im,(c*150,r*322))
o.save(f"{WORK}/../sheet_{CAR}.png"); print(CAR,"done")

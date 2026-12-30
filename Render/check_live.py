"""Rebuilds the iPhone stills from nothing but the files in ../Android and compares: check_live.py [sheet.png] [car ...]"""
import sys,os,json,subprocess,tempfile,datetime
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,"../Android"); B=json.load(open(A+"/gauges.json")); sheet=sys.argv[1] if len(sys.argv)>1 else None; cars=sys.argv[2:] or list(B)
def arr(f): a=np.asarray(Image.open(f).convert("RGBA"),np.float32)/255; return np.concatenate([a[...,:3]*a[...,3:],a[...,3:]],-1)
def put(base,im,pivot,ip,deg):      # draw a premultiplied image with its point ip on pivot, turned clockwise
    t=np.radians(deg); c,s=np.cos(t),np.sin(t); (px,py),(ix,iy)=pivot,ip; m=(c,s,ix-c*px-s*py,-s,c,iy+s*px-c*py)
    n=np.stack([np.asarray(Image.fromarray(im[...,k]).transform((base.shape[1],base.shape[0]),Image.AFFINE,m,Image.BICUBIC)) for k in range(4)],-1); return base*(1-n[...,3:])+n[...,:3]
def turned(base,car,mode,name,spec,ip,deg,first):
    x=((deg-first)%360)/spec["every"]; i=int(x); f=x-i; j=i+1 if name=="needle" else (i+1)%spec["count"]; L=lambda k:arr(f"{A}/{car}/{mode}_{name}_{k:02d}.webp")
    return put(base,L(i)*(1-f)+(L(j)*f if f>1e-3 else 0),spec["pivot"],ip,deg)
def build(car,mode):
    g=B[car]; d=arr(f"{A}/{car}/{mode}_dial.webp")[...,:3]
    if "small" in g: s=g["small"]; w,h=s["image"]; d=put(d,arr(f"{A}/{car}/{mode}_sub_14.webp"),s["left_top"],(0,0),0)
    if "clock" in g:
        k=g["clock"]; w=k["image"][0]/2
        for n,deg in(("hour",304.5),("minute",54)): d=turned(d,car,mode,n,k,(w,w),deg,0)
    v=g["idle"]; T=g["scale"]; return turned(d,car,mode,"needle",g["needle"],g["needle"]["image_pivot"],float(np.interp(v,[t[0] for t in T],[t[1] for t in T])),g["needle"]["first"])
def one(cm):
    car,mode=cm
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["sips","-s","format","png",f"{HERE}/../Phone/Wallpapers/{car}_rev_{mode}.heic","--out",t+"/a.png"],check=True,stdout=subprocess.DEVNULL); ref=np.asarray(Image.open(t+"/a.png").convert("RGB"),np.float32)/255
    if B[car]["kind"]=="needle": mine=build(car,mode); d=abs(mine-ref).max(-1)
    else: off,on=(arr(f"{A}/{car}/{mode}_{x}.webp")[...,:3] for x in("off","on")); mine=on; d=np.minimum(abs(off-ref).max(-1),abs(on-ref).max(-1))
    return car,mode,d.mean()*255,(d>.12).mean()*100,Image.fromarray((np.clip(mine,0,1)*255).astype(np.uint8)).resize((165,358),Image.LANCZOS)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,[(c,m) for c in cars for m in("day","night")]))
for c,m,a,b,_ in R: print(f"{'ok     ' if a<2.5 and b<.5 else 'DIFFERS'} {c} {m}: average {a:.2f} of 255, clearly different {b:.2f} %")
if sheet:
    o=Image.new("RGB",(11*169,-(-len(R)//11)*362),"#777")
    for i,r in enumerate(R): o.paste(r[4],(i%11*169,i//11*362))
    o.save(sheet)

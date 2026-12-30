"""Packs the rendered counter digits for the app: make_digits.py <renderdir>
One sheet per dial and light, <dial>_<day|night>_digits.png: a column for every wheel, a row for every digit.
counters.json says where each wheel sits, in parts of the dial picture's width and height."""
import sys,json,os
from PIL import Image
from vw import VW
from cars import K,DIALS
H=os.path.dirname(os.path.abspath(__file__)); G=H+"/../Resources/Gauge/"; src=sys.argv[1]; C=G+"counters.json"; out=json.load(open(C)) if os.path.exists(C) else {}; new=0
for c,view in [(c,v[2]["view"]) for c,v in VW.items()]+[(c,d["look"]["view"]) for c,d in DIALS.items()]:
    f=f"{H}/wheels_{c}.json"
    if not os.path.exists(f) or not os.path.exists(f"{src}/{c}_day_digit_0.png"): continue      # dials not rendered this time keep what they have
    lay=json.load(open(f)); W=844; T=Image.open(f"{G}{c}_day_dial.png").height; u=W/(view*K)*K; box=[]; top=[]; X=0      # u: pixels per dial radius
    for k in lay:
        n=[]
        for x,y,w,h in k:
            i=.005; b=[round(W/2+(x-w/2+i)*u),round(T/2+(y-h/2+i)*u),round(W/2+(x+w/2-i)*u),round(T/2+(y+h/2-i)*u)]; n.append(dict(x=b[0]/W,y=b[1]/T,w=(b[2]-b[0])/W,h=(b[3]-b[1])/T,sheet=X,pw=b[2]-b[0],ph=b[3]-b[1])); box.append((X,b)); X+=b[2]-b[0]
        top.append(n)
    R=max(b[3]-b[1] for _,b in box)
    for m in("day","night"):
        s=Image.new("RGB",(X,R*10))
        for d in range(10):
            im=Image.open(f"{src}/{c}_{m}_digit_{d}.png").convert("RGB"); assert im.size==(W,T),im.size
            for x0,b in box: s.paste(im.crop(b),(x0,R*d))
        s.save(f"{G}{c}_{m}_digits.png",optimize=True)
    out[c]=dict(row=R,odometer=top[0],trip=top[1] if len(top)>1 else []); new+=1
json.dump(out,open(G+"counters.json","w")); print(new,"dials packed,",len(out),"in all")

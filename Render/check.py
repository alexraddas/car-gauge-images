"""Is the picture set complete? check.py [car ...]   (default: every car that has wallpapers, and the VW dials)"""
import sys,os,glob,json,re
from PIL import Image
from cars import CARS,DIALS
from vw import VW,COUNT
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); G,P,T=R+"/Resources/Gauge/",R+"/Phone/Wallpapers/",R+"/Phone/Thumbs/"
cars=sys.argv[1:] or sorted({os.path.basename(f).split("_")[0] for f in glob.glob(P+"*.mov")})+list(VW)+list(DIALS); bad=0
for c in cars:
    miss=[]; pre="" if c=="volvo" else c+"_"; need=lambda f:os.path.exists(f) and os.path.getsize(f)>0 or miss.append(os.path.relpath(f,R))
    for m in("day","night"):
        need(T+f"{c}_{m}.jpg")
        if c in VW or c in DIALS:         # no wallpapers, and needles shared with its family
            C=VW[c][2] if c in VW else DIALS[c]["look"]; kind=VW[c][3]["kind"] if c in VW else DIALS[c]["kind"]; fam=C["family"]; need(G+f"{c}_{m}_dial.png")
            for what,n in([("hour",36),("minute",36)] if kind=="clock" else [("needle",COUNT if c in VW else C["count"])])+([("sub",21)] if C["sub"] else []):
                for i in range(n): need(G+f"{fam}_{m}_{what}_{i:02d}.png")
            continue
        for s in("sweep","rev","limiter"): need(P+f"{c}_{s}_{m}.heic"); need(P+f"{c}_{s}_{m}.mov")
        if c=="volvo" or c in CARS:
            need(G+f"{pre}{m}_dial.png"); n=sorted(int(re.search(r"(\d+)\.png",f)[1]) for f in glob.glob(G+f"{pre}{m}_needle_*.png"))
            if not n or n!=list(range(n[-1]+1)): miss.append(f"{m}: needle images with a gap, or none")
        else:
            for s in("off","on"): need(G+f"{c}_{m}_{s}.png")
            need(G+c+".json")
            if c!="digifiz" and os.path.exists(G+c+".json"):
                for f in json.load(open(G+c+".json"))["fields"]:
                    if f["kind"]=="strip": need(G+f"{c}_{m}_{f['image']}.png")
    for f in glob.glob(G+f"{pre}*_dial.png" if pre else G+"[dn]*_dial.png")+glob.glob(G+f"{c}_*_o[nf]*.png"):
        if Image.open(f).size!=(844,1097): miss.append(os.path.basename(f)+" is not 844 x 1097")
    print(("ok      " if not miss else "PROBLEM ")+c,*sorted(set(miss)),sep="\n        " if miss else " "); bad+=bool(miss)
sys.exit(1 if bad else 0)

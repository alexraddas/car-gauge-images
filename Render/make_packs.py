"""Makes the files the apps download, and the list of them: make_packs.py [--publish]
One .gauge file per gauge, per set of shared needles, per thumbnail and per wallpaper, in Resources/Packs, plus gauges.json.
The gauges in STARTER are also copied to Resources/BuiltIn, so that the app has something to show without internet.
Run pack_app.py first. --publish uploads what is new to the "gauges" release of this repo (needs the gh command).

A .gauge file: "GPK1", the length of the index (4 bytes, little endian), the index as JSON {name: [offset, length]}, the files."""
import os,sys,json,glob,hashlib,struct,shutil,subprocess,time
from vw import VW,FIRST
from cars import DIALS
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.normpath(H+"/.."); A=R+"/Resources/GaugeApp/"; OUT=R+"/Resources/Packs/"; TAG="gauges"
STARTER=["volvo","delta","tr250","digifiz","orca","vector","mk2_s160m","v240_clock"]
CARS="volvo e30 mk2 delta p911 f40 r32 saab digifiz countach bmw2002 tr250 alfa miata rx7 audi z31 orca tundra monza incas vector".split()     # drawn by code in the app
PAGES={"mk2":"Volkswagen Golf Mk2","mk1":"Volkswagen Golf Mk1 and Rabbit","volvo":"Volvo 240","subaru":"Subaru WRX and STI","datsun":"Datsun 240Z and 510","gtr":"Nissan GT‑R","ae86":"Toyota AE86","delorean":"DeLorean"}
PAGE={"v240":"volvo","nis_240z":"datsun","nis_510":"datsun","nis":"gtr","sub":"subaru"}      # longest match first; otherwise the first part of the id
def page(i): return next((p for k,p in sorted(PAGE.items(),key=lambda q:-len(q[0])) if i.startswith(k+"_")),i.split("_")[0])

def row(i,l,pg,c,kind,first):
    w=f"{H}/wheels_{i}.json"
    return dict(id=i,label=l,page=pg,needles=c["family"]+"_",first=first,view=round(c["view"],2),stops=[] if kind=="clock" else [round(c["a0"]+a,2) for a in c["stops"]],
                fuel=bool(c.get("sub")),kind=kind,counters=len(json.load(open(w))) if kind=="speed" and os.path.exists(w) else 0)
dials=[row(i,l,"mk2" if i.startswith("mk2") else "mk1",c,p["kind"],FIRST) for i,(l,f,c,p) in VW.items()]
dials+=[row(i,d["label"],page(i),d["look"],{"speedo":"speed"}.get(d["kind"],d["kind"]),d["look"]["first"]) for i,d in DIALS.items()]

# which file belongs to which part
parts={p:{} for p in CARS+[d["id"] for d in dials]+sorted({d["needles"][:-1] for d in dials})}
names=sorted(parts,key=len,reverse=True)
for f in sorted(glob.glob(A+"*")):
    b=os.path.basename(f); stem=b.rsplit(".",1)[0]
    if b=="counters.json": continue
    p="volvo" if stem.startswith(("day_","night_")) else next((n for n in names if stem==n or stem.startswith(n+"_")),None)
    if p is None: raise SystemExit(f"no gauge for {b}")
    parts[p][b]=open(f,"rb").read()
for c,v in json.load(open(A+"counters.json")).items(): parts[c][c+"_counters.json"]=json.dumps(v,separators=(",",":")).encode()
empty=[p for p,v in parts.items() if not v]
if empty: raise SystemExit(f"nothing to pack for {empty}")
for f in sorted(glob.glob(R+"/Phone/Thumbs/*_day.jpg")):
    i=os.path.basename(f)[:-8]; parts["thumb_"+i]={f"{i}_{m}.jpg":open(R+f"/Phone/Thumbs/{i}_{m}.jpg","rb").read() for m in("day","night")}
for f in sorted(glob.glob(R+"/Phone/Wallpapers/*.mov")):
    n=os.path.basename(f)[:-4]; parts["wall_"+n]={n+e:open(R+f"/Phone/Wallpapers/{n}{e}","rb").read() for e in(".heic",".mov")}

os.makedirs(OUT,exist_ok=True); listed={}
for p,files in parts.items():
    index={}; o=0
    for n,b in files.items(): index[n]=[o,len(b)]; o+=len(b)
    j=json.dumps(index,separators=(",",":")).encode(); blob=b"GPK1"+struct.pack("<I",len(j))+j+b"".join(files.values()); h=hashlib.sha256(blob).hexdigest()
    n=f"{p}-{h[:8]}.gauge"; listed[p]=dict(file=n,size=len(blob),sha256=h)
    if not os.path.exists(OUT+n): open(OUT+n,"wb").write(blob)
keep={v["file"] for v in listed.values()}
for f in glob.glob(OUT+"*.gauge"):
    if os.path.basename(f) not in keep: os.remove(f)
cat=dict(format=1,starter=STARTER,pages=PAGES,dials=dials,parts=listed)
old=json.load(open(OUT+"gauges.json")) if os.path.exists(OUT+"gauges.json") else {}
same={k:v for k,v in old.items() if k!="edition"}==json.loads(json.dumps(cat)); cat["edition"]=old["edition"] if same else int(time.time())      # the newest edition wins in the apps
json.dump(cat,open(OUT+"gauges.json","w"),separators=(",",":"),ensure_ascii=False)
D={d["id"]:d for d in dials}; mine={p for i in STARTER for p in([i]+([D[i]["needles"][:-1]] if i in D else []))}
for d,files in((R+"/Resources/BuiltIn/",[listed[p]["file"] for p in sorted(mine)]),(R+"/Resources/Catalog/",["gauges.json"])):
    shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    for f in files: shutil.copy(OUT+f,d)
mb=lambda ks:sum(listed[k]["size"] for k in ks)/1e6
g=[k for k in listed if not k.startswith(("thumb_","wall_"))]; print(f"{len(listed)} files: gauges {mb(g):.0f} MB, thumbnails {mb([k for k in listed if k.startswith('thumb_')]):.0f} MB, wallpapers {mb([k for k in listed if k.startswith('wall_')]):.0f} MB; built in {mb(mine):.1f} MB; list {os.path.getsize(OUT+'gauges.json')/1e3:.0f} kB, edition {cat['edition']}")

if "--publish" in sys.argv:
    gh=lambda *a,**k:subprocess.run(["gh",*a],cwd=R,text=True,**k)
    r=gh("release","view",TAG,"--json","assets","--jq",".assets[].name",capture_output=True)
    if r.returncode: gh("release","create",TAG,"--title","Gauge downloads","--latest=false","--notes","Files the watch and phone apps download when a gauge is switched on. Made by Render/make_packs.py; its first lines explain the format. For the full-size images, see Resources/Gauge in the repo.",check=True)
    have=set(r.stdout.split()); new=[OUT+f for f in sorted(keep-have)]; print(len(new),"to upload")
    for i in range(0,len(new),25): gh("release","upload",TAG,*new[i:i+25],check=True)
    gh("release","upload",TAG,OUT+"gauges.json","--clobber",check=True)      # last, so the list never names a file that isn't there yet
    print("published")

"""Joins the dash's gauges to the watch app's own ones: make_library.py <dash render folder> <watch pictures> [--publish <public folder>]
<dash render folder> holds library.json (render/library.py there), <watch pictures> is what render/watch_pictures.py made.
Run make_packs.py first: its files and its list stay as they are, for apps that are not updated. This adds a .gauge file per new gauge, needle set and thumbnail,
and library.json: every car by make and model, with its gauges. New files go to releases of their own, because a release holds 1000 files at most."""
import os,sys,json,glob,hashlib,struct,shutil,subprocess,tempfile,time,re
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.normpath(H+"/.."); DASH,PIC=[os.path.abspath(p) for p in sys.argv[1:3]]; OUT=R+"/Resources/Library/"; HE=OUT+"heic/"
OLD=json.load(open(R+"/Resources/Packs/gauges.json")); LIB=json.load(open(DASH+"/library.json")); NEW=json.load(open(PIC+"/watch.json")); os.makedirs(HE,exist_ok=True); known={d["id"]:d for d in OLD["dials"]}
# what an earlier run put in the library and this run does not bring again stays as it is; files brought again for such a gauge or needle set take the place of the old ones
PREV=json.load(open(OUT+"library.json")) if os.path.exists(OUT+"library.json") else dict(dials=[],parts={}); PD={d["id"]:d for d in PREV["dials"] if d["id"] not in known and d["id"] in PREV["parts"] and d["id"] not in NEW}
drawn={p for p in OLD["parts"] if not p.startswith(("thumb_","wall_"))}
# the app's own rev counter of a car stands in for the dash's
OWN={c["watch"][0]:c for c in LIB["cars"] if c["watch"]}
def rows(c):
    ds=c.get("old") or c["dials"]; own=[w for w in c["watch"]]
    if own and not c.get("old"): t=next((i for i in ds if LIB["dials"][i]["kind"]=="tach"),None); ds=[i for i in ds if i!=t or i in known]
    return own+ds
cars=[dict(id=c["id"],make=c["make"],model=c["model"],years=c["years"],gauges=[i for i in rows(c) if i in known or i in NEW or i in PD or i in drawn]) for c in LIB["cars"] if not c.get("screen")]; cars=[c for c in cars if c["gauges"]]
use={i for c in cars for i in c["gauges"]}; assert not {d for d in known}-use,{d for d in known}-use
def short(i):                    # what tells a gauge apart on its car's page
    q=LIB["dials"].get(i)
    if not q: return None
    sc=json.load(open(DASH+"/dials.json"))[i]["scale"] if i not in short.s else short.s[i]
    return "Clock" if q["kind"]=="clock" else f"{round(sc[-1][0]*1000):,} rpm" if q["kind"]=="tach" else f"{round(sc[-1][0])} {q['unit']}"
short.s={i:d["scale"] for i,d in json.load(open(DASH+"/dials.json")).items()}
SH={}
for c in cars:
    n={i:short(i) for i in c["gauges"]}
    for i,s in n.items():
        if s is None: continue
        if list(n.values()).count(s)>1 or (i in known and len(n)>4):     # two alike: use the full name, without the words that every gauge of the car has
            L=[LIB["dials"][j]["label"].split() for j in n if j in LIB["dials"]]; w=LIB["dials"][i]["label"].split(); k=0
            while len(L)>1 and k<len(w)-1 and all(len(x)>k and x[k]==w[k] for x in L): k+=1
            s=" ".join(w[k:])
        SH.setdefault(i,s[:1].upper()+s[1:])
dials=[]
for i in dict.fromkeys(j for c in cars for j in c["gauges"]):
    if i in known: dials.append({**known[i],"short":SH.get(i)}); continue
    if i in PD: dials.append({**PD[i],"page":LIB["dials"].get(i,PD[i])["page"],"short":SH.get(i)}); continue      # its car may have been corrected
    if i not in NEW: continue                          # drawn by code in the app
    q=NEW[i]; w=q.get("wheels"); clock=q["kind"]=="clock"
    d=dict(id=i,label=q["label"],page=q["page"],needles="" if clock else q["needles"]+"_",first=q.get("first",0),view=q["view"],stops=q.get("stops",[]),fuel="sub" in q,kind=q["kind"],counters=0 if not w else (len(w["odometer"])>0)+(len(w["trip"])>0),short=SH.get(i),at=q["clock"] if clock else q["at"])
    if not clock: d["box"]=q["box"]
    if "sub" in q: d["sub"]=q["sub"]
    if "clock" in q and not clock: d["clock"]=q["clock"]
    dials.append(d)
fresh=[d["id"] for d in dials if d["id"] in NEW and d["id"] not in known]; sets={d["needles"][:-1] for d in dials if d["id"] in fresh and d["needles"]}
# pictures: PNG to HEIC, only what is new or changed
have={}
for b in os.listdir(PIC):
    if b.endswith(".png"): have.setdefault(re.sub(r"_(day|night)_[a-z]+(_\d\d)?\.png$","",b),[]).append(b)
again=sorted(i for i in PD if i in have and "tag" in PREV["parts"][i]); sets=sorted(sets|{p for p in have if p.startswith("n_") and p in PREV["parts"]}); assert all(s in have for s in sets),[s for s in sets if s not in have]
tool=os.path.join(tempfile.gettempdir(),"gauge_heic")
if not os.path.exists(tool) or os.path.getmtime(tool)<os.path.getmtime(H+"/heic.swift"): subprocess.run(["swiftc","-O","-o",tool,H+"/heic.swift"],check=True)
jobs=[(PIC+"/"+b,HE+b[:-4]+".heic") for p in fresh+again+sets for b in have[p]]; jobs=[(a,b) for a,b in jobs if not os.path.exists(b) or os.path.getmtime(b)<os.path.getmtime(a)]
if jobs:
    r=subprocess.run([tool,"0.82","0.88"],input="".join(f"{a}\t{b}\n" for a,b in jobs),text=True,capture_output=True); print(r.stdout.strip()[-200:]); assert "failed 0" in r.stdout
# thumbnails as the watch would show the gauge, a little past the middle of its scale
NP=lambda n:next(f for f in(f"{PIC}/{n}.png",f"{PIC}/../wpold/{n}.png") if os.path.exists(f))       # needle pictures of a set that is not brought again lie in a folder beside
def thumb(i):
    q=NEW.get(i) or {**PD[i],"needles":PD[i]["needles"][:-1],**({"clock":PD[i]["at"]} if PD[i]["kind"]=="clock" else {})}; u=844/q["view"]; out={}
    for l in("day","night"):
        if not os.path.exists(f"{PIC}/{i}_{l}_dial.png"): continue
        a=Image.open(f"{PIC}/{i}_{l}_dial.png").convert("RGB")
        def lay(f,deg,x,y,w,up,down):
            t=Image.open(f).convert("RGBa"); W,H_=round(w*u),round((up+down)*u); t=t.resize((W,H_),Image.LANCZOS); s=2*round(max(up,down)*u)+4; c=Image.new("RGBa",(s,s)); c.paste(t,(s//2-W//2,s//2-round(up*u))); c=c.rotate(-deg,Image.BICUBIC).convert("RGBA"); a.paste(c.convert("RGB"),(round(422+x*u-s/2),round(548.5+y*u-s/2)),c.getchannel("A"))
        if "sub" in q: b=q["sub"]; t=Image.open(f"{PIC}/{i}_{l}_sub_14.png").convert("RGBA"); a.paste(t.convert("RGB"),(round(422+b[0]*u),round(548.5+b[1]*u)),t.getchannel("A"))
        if "clock" in q:
            for h,g in(("hour",304),("minute",54)): lay(f"{PIC}/{i}_{l}_{h}_{round(g/10)%36:02d}.png",g,*q["clock"],1.8,.9,.9)
        if q.get("stops"): s=q["stops"]; g=(s[3]+s[4])/2; k=round((g-q["first"])/5); lay(NP(f"{q['needles']}_{l}_needle_{k:02d}"),g,*q["at"],*q["box"])
        import io; o=io.BytesIO(); a.crop((0,34,844,1062)).resize((422,514),Image.LANCZOS).save(o,"JPEG",quality=84); out[f"{i}_{l}.jpg"]=o.getvalue()
    return i,out
TH=dict(ThreadPoolExecutor(8).map(thumb,fresh+again))
parts={k:dict(v) for k,v in OLD["parts"].items()}; keep=set(); done=set()
def pack(p,files,tag):
    index={}; o=0; done.add(p)
    for n,b in files.items(): index[n]=[o,len(b)]; o+=len(b)
    j=json.dumps(index,separators=(",",":")).encode(); blob=b"GPK1"+struct.pack("<I",len(j))+j+b"".join(files.values()); h=hashlib.sha256(blob).hexdigest(); n=f"{p}-{h[:8]}.gauge"; os.makedirs(OUT+tag,exist_ok=True); keep.add(tag+"/"+n)
    if not os.path.exists(f"{OUT}{tag}/{n}"): open(f"{OUT}{tag}/{n}","wb").write(blob)
    parts[p]=dict(file=n,size=len(blob),sha256=h,tag=tag)
rd=lambda b:open(HE+b[:-4]+".heic","rb").read()
for i in fresh:
    f={b[:-4]+".heic":rd(b) for b in sorted(have[i])}; w=NEW[i].get("wheels")
    if w: f[i+"_counters.json"]=json.dumps(w,separators=(",",":")).encode()
    pack(i,f,"library-dials"); pack("thumb_"+i,TH[i],"library-thumbs")
for s in sets: pack(s,{b[:-4]+".heic":rd(b) for b in sorted(have[s])},"library-needles")
for i in again:                  # only some of its pictures are new: the rest comes from the pack it had
    q=PREV["parts"][i]; b=open(f"{OUT}{q['tag']}/{q['file']}","rb").read(); n=struct.unpack("<I",b[4:8])[0]; f={k:b[8+n+o:8+n+o+z] for k,(o,z) in json.loads(b[8:8+n]).items()}; f.update({x[:-4]+".heic":rd(x) for x in have[i]}); pack(i,f,"library-dials")
    if TH[i]: q=PREV["parts"]["thumb_"+i]; b=open(f"{OUT}{q['tag']}/{q['file']}","rb").read(); n=struct.unpack("<I",b[4:8])[0]; f={k:b[8+n+o:8+n+o+z] for k,(o,z) in json.loads(b[8:8+n]).items()}; f.update(TH[i]); pack("thumb_"+i,f,"library-thumbs")
for p in [k for i in PD for k in(i,"thumb_"+i,PD[i]["needles"][:-1]) if k]:      # the rest stays
    if p in done or p not in PREV["parts"]: continue
    q=PREV["parts"][p]; parts[p]=q
    if "tag" in q: assert os.path.exists(f"{OUT}{q['tag']}/{q['file']}"),p; keep.add(q["tag"]+"/"+q["file"])
lost=[d["id"] for d in dials if d["id"] not in parts or d["needles"] and d["needles"][:-1] not in parts and d["id"] not in known]; assert not lost,lost[:9]
assert len(dials)>=len(PREV["dials"]) and len(cars)>=len(PREV["cars"]),("the list got shorter",len(PREV["dials"]),len(dials))
for f in glob.glob(OUT+"library-*/*.gauge"):
    if f[len(OUT):] not in keep: os.remove(f)
cat=dict(format=2,starter=OLD["starter"],cars=cars,dials=dials,parts=parts); f=OUT+"library.json"; old=json.load(open(f)) if os.path.exists(f) else {}
same={k:v for k,v in old.items() if k!="edition"}==json.loads(json.dumps(cat)); cat["edition"]=old["edition"] if same else int(time.time()); json.dump(cat,open(f,"w"),separators=(",",":"),ensure_ascii=False)
shutil.copy(f,R+"/Resources/Catalog/library.json"); size=lambda t:sum(v["size"] for v in parts.values() if v.get("tag")==t)/1e6
print(len(cars),"cars",len(dials),"listed gauges,",len(fresh),"new;",", ".join(f"{t} {len([1 for v in parts.values() if v.get('tag')==t])} files {size(t):.0f} MB" for t in("library-dials","library-needles","library-thumbs")),"list %.0f KB"%(os.path.getsize(f)/1e3))
if "--publish" in sys.argv:         # --publish <the server's public folder>
    TO=sys.argv[sys.argv.index("--publish")+1]; os.path.isdir(TO) or sys.exit("no such folder: "+TO); new=0
    def put(a,b):                   # under a temporary name first, so nobody downloads half a file
        shutil.copyfile(a,b+".part"); os.replace(b+".part",b)
    for tag in("library-dials","library-needles","library-thumbs"):
        os.makedirs(f"{TO}/{tag}",exist_ok=True); there=set(os.listdir(f"{TO}/{tag}"))
        for k in sorted(keep):
            n=os.path.basename(k)
            if k.startswith(tag+"/") and n not in there: put(OUT+k,f"{TO}/{tag}/{n}"); new+=1
    os.makedirs(TO+"/gauges",exist_ok=True); put(f,TO+"/gauges/packs.json"); print("published,",new,"new files")      # the list last, so it never names a file that isn't there yet. The API's build makes library.json, which the app reads, from it

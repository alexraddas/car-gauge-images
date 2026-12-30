"""Smaller copies of the watch images for building the app: pack_app.py. Resources/Gauge stays as it is.
HEIC, because watchOS cannot open WebP. Needs macOS with swiftc (heic.swift does the converting)."""
import os,glob,shutil,subprocess,tempfile
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,"../Resources"); O=R+"/GaugeApp"; os.makedirs(O,exist_ok=True)
tool=os.path.join(tempfile.gettempdir(),"gauge_heic")
if not os.path.exists(tool) or os.path.getmtime(tool)<os.path.getmtime(H+"/heic.swift"): subprocess.run(["swiftc","-O","-o",tool,H+"/heic.swift"],check=True)
keep=set(); jobs=[]
for f in glob.glob(R+"/Gauge/*.*"):
    b=os.path.basename(f); png=b.endswith(".png"); o=f"{O}/{b[:-4]}.heic" if png else f"{O}/{b}"; keep.add(os.path.normpath(o))
    if os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(f): continue
    if png: jobs.append(f"{f}\t{o}")
    else: shutil.copy(f,o)
if jobs:
    r=subprocess.run([tool,"0.9","0.95"],input="\n".join(jobs)+"\n",text=True,capture_output=True); print(r.stdout.strip())
    if "failed 0" not in r.stdout: raise SystemExit("some images were not converted")
for f in glob.glob(O+"/*.heic")+glob.glob(O+"/*.webp"):   # images this script made earlier and no longer needs
    if os.path.normpath(f) not in keep: os.remove(f)
print(len(keep),"files, %.0f MB"%(sum(os.path.getsize(f) for f in keep)/1e6))

"""Writes the app's list of dials from vw.py and sets/: make_dials_swift.py > ../Shared/Dials.swift"""
import json,os
from vw import VW,FIRST
from cars import DIALS
H=os.path.dirname(os.path.abspath(__file__))
print('''import Foundation

/// The dials that come in many versions. Written by Render/make_dials_swift.py, so change Render/vw.py or Render/sets instead.
struct Dial {
    let id: String
    let label: String
    let page: String          // the page it is on in the phone app
    let needles: String       // the set of needle images it shares with others
    let first: Double         // angle of the first needle image
    let view: Double          // width of the dial render, in dial radii
    let stops: [Double]       // needle angle at 0, 10 ... 60 seconds; empty for a clock
    var fuel = false          // has a small fuel gauge
    var kind = "tach"         // tach, speed or clock
    var counters = 0          // 1: odometer, 2: odometer and trip counter

    static let all = [''')
def row(i,l,page,c,kind,first):
    st=[] if kind=="clock" else [round(c["a0"]+a,2) for a in c["stops"]]; w=f"{H}/wheels_{i}.json"; n=len(json.load(open(w))) if kind=="speed" and os.path.exists(w) else 0
    print('        Dial(id: "%s", label: "%s", page: "%s", needles: "%s_", first: %g, view: %.2f, stops: %s%s),'%(i,l,page,c["family"],first,c["view"],st,(", fuel: true" if c.get("sub") else "")+(', kind: "%s"'%kind if kind!="tach" else "")+(", counters: %d"%n if n else "")))
for i,(l,f,c,p) in VW.items(): row(i,l,"mk2" if i.startswith("mk2") else "mk1",c,p["kind"],FIRST)
PAGE={"v240":"volvo","nis_240z":"datsun","nis_510":"datsun","nis":"gtr","sub":"subaru"}      # longest match first; otherwise the first part of the id
def page(i): return next((p for k,p in sorted(PAGE.items(),key=lambda q:-len(q[0])) if i.startswith(k+"_")),i.split("_")[0])
for i,d in DIALS.items(): row(i,d["label"],page(i),d["look"],{"speedo":"speed"}.get(d["kind"],d["kind"]),d["look"]["first"])
print("    ]\n}")

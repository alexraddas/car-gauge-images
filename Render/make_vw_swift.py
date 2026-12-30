"""Writes the app's list of VW dials from vw.py: make_vw_swift.py > ../Shared/VW.swift"""
import json,os
from vw import VW,FIRST
H=os.path.dirname(os.path.abspath(__file__))
print('''import Foundation

/// The VW Golf Mk1 and Mk2 dials. Written by Render/make_vw_swift.py, so change Render/vw.py instead.
struct VWDial {
    let id: String
    let label: String
    let needles: String       // the set of needle images it shares with others
    let view: Double          // width of the dial render, in dial radii
    let stops: [Double]       // needle angle at 0, 10 ... 60 seconds; empty for a clock
    var fuel = false          // has a small fuel gauge
    var kind = "tach"         // tach, speed or clock
    var counters = 0          // 1: odometer, 2: odometer and trip counter

    static let firstNeedle = %d.0     // angle of the first needle image
    static let all = ['''%FIRST)
for i,(l,f,c,p) in VW.items():
    st=[] if p["kind"]=="clock" else [round(c["a0"]+a,2) for a in c["stops"]]
    print('        VWDial(id: "%s", label: "%s", needles: "%s_", view: %.2f, stops: %s%s),'%(i,l,c["family"],c["view"],st,(", fuel: true" if c["sub"] else "")+(', kind: "%s"'%p["kind"] if p["kind"]!="tach" else "")+(", counters: %d"%len(json.load(open(f"{H}/wheels_{i}.json"))) if p["kind"]=="speed" else "")))
print("    ]\n}")

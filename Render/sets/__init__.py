"""Dials that come in many versions, one file per make: sets/<make>.py says what each dial is, sets/<make>_print.py draws it.
SETS=volvo240 in the environment loads only that make, so a mistake in one file doesn't stop work on another."""
import os,glob,importlib,math
FAM={}
def load(CARS):
    D={}; H=os.path.dirname(os.path.abspath(__file__)); only=os.environ.get("SETS"); names=only.split(",") if only else sorted(os.path.basename(f)[:-3] for f in glob.glob(H+"/*.py") if not f.endswith(("__init__.py","_print.py")))
    for n in names:
        for id,d in importlib.import_module("sets."+n).DIALS.items():
            assert id not in CARS and id not in D and "_" in id,"dial ids look like make_dial and are used once: "+id
            d["set"]=n; D[id]=d
    ends={}
    for id,d in D.items():
        C=d["look"]=dict(d["look"]); C["family"]="fam_"+d["needles"]; C["step"]=1; C.setdefault("window",None); C.setdefault("sub",None)
        if d["kind"]!="clock":
            s=[at(d,v) for v in d["shown"]]; assert len(s)==7 and s==sorted(s),id+": shown needs 7 rising values, for 0, 10 ... 60 seconds"
            C["a0"]=s[0]; C["stops"]=[a-s[0] for a in s]; e=ends.setdefault(d["needles"],[999,0]); e[0]=min(e[0],s[0]); e[1]=max(e[1],s[6])
        else: C["a0"]=0
    for id,d in D.items():
        lo,hi=ends.get(d["needles"],(0,0)); C=d["look"]; C["first"]=5*math.floor((lo-6)/5); C["count"]=math.ceil((hi+6-C["first"])/5)+1; CARS[id]=C
    return D
def at(d,v):        # angle of a printed value, straight between the measured points and beyond them
    p=d["scale"]; i=max(0,min(len(p)-2,sum(v>=q[0] for q in p)-1)); (v0,a0),(v1,a1)=p[i],p[i+1]; return a0+(a1-a0)*(v-v0)/(v1-v0)

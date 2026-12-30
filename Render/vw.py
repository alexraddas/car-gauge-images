"""Every VW Golf Mk1 and Mk2 dial variant. Same units as cars.py. Many share one set of needle images (family)."""
CREAM,RED,ORNG=(.85,.66,.36),(.80,.045,.030),(.86,.40,.11)
GREEN=dict(filter=(.17,.86,.24),cfilter=(.60,.5,.5),emit=.92,bulbs=[(-.6,-.75,.85,.92),(.6,-.75,.85,.92),(0,.8,.5,.40)],base=.32,lamp=((.34,1,.46),46))
FUEL=dict(window=dict(top=(.290,.585),low=(.410,.880),arc=None,out=1.045,depth=.18),sub=dict(pivot=(0,.44),aim=None,length=.300,w=.034,color=CREAM,sweep=31.5))
def base(col,view=2.20,hub=None,scr=.333,**k):
    d=dict(view=view,window=None,sub=None,dial=dict(base=.0095,rough=.47,spec=.28,grain=(70,.34)),needle=dict(tip=.935,tail=.176,w0=.046,w1=.042,point=.034,color=col,glow=.50),
      hub=hub or dict(r=.105,h=.15,color=(.0022,.0022,.0022),rough=.30,over=False),screws=[(-scr,0),(scr,0)],screw="slot",a0=0,step=0,per=10,**GREEN); d.update(k); return d
mk2=lambda **k:base(CREAM,**k)
cap=lambda r,c:dict(r=r,h=.31,color=c,rough=.42,over=True,pip=False)
rnd=lambda **k:base(ORNG,**{**dict(hub=cap(.140,(.0100,.0100,.0105)),scr=.400,needle=dict(tip=.930,tail=0,w0=.052,w1=.046,point=.050,color=ORNG,glow=.50)),**k})
sq=lambda c=CREAM,**k:base(c,view=2.26,scr=.440,**{**dict(needle=dict(tip=.950,tail=.170,w0=.050,w1=.046,point=.040,color=c,glow=.50),hub=dict(r=.115,h=.15,color=(.0022,.0022,.0022),rough=.30,over=False)),**k})
us=lambda **k:base(CREAM,**{**dict(view=2.26,hub=cap(.175,(.0190,.0195,.0205)),scr=.405,needle=dict(tip=.900,tail=0,w0=.056,w1=.050,point=.045,color=CREAM,glow=.50)),**k})
clk=lambda b,h,m,**k:b(**{**dict(needle=dict(tip=.02,tail=.0,w0=.010,w1=.010,point=.0,color=CREAM,glow=.50),hub=dict(r=.055,h=.17,color=(.004,.004,.004),rough=.35,over=True,pip=False),clock=dict(pivot=(0,0),hour=.520,minute=.760,hub=.085,frame=1.8)),**k})
# scale: z = angle of the lowest mark, a1 = angle of value v1, s = degrees per value unit, top
def T(z,a1,s,top,**k): return dict(kind="tach",z=z,a1=a1,s=s,top=top,**k)
def S(lo,hi,a,b,**k): return dict(kind="speed",lo=lo,hi=hi,z=a,s=(b-a)/(hi-lo),**k)
CL=lambda **k:dict(kind="clock",**k)
VW={ # id: (label, needle family, look, print)
 "mk2_t7m":("Golf Mk2 7000 rpm, Motometer","mk2",mk2(**FUEL),T(238,266.2,36.07,7,maker="M",x=1000)),
 "mk2_t7v":("Golf Mk2 7000 rpm, VDO","mk2",mk2(**FUEL),T(238,266.2,36.07,7,maker="V",x=1000)),
 "mk2_t7x":("Golf Mk2 70 x100, VDO","mk2",mk2(**FUEL),T(238,266.2,36.07,7,maker="V",x=100)),
 "mk2_t8v":("Golf Mk2 16V 8000 rpm, VDO","mk2",mk2(**FUEL),T(235.2,258.7,31.52,8,maker="V",x=1000)),
 "mk2_t8x":("Golf Mk2 16V 80 x100, VDO","mk2",mk2(**FUEL),T(237,267.75,30.75,8,maker="V",x=100)),
 "mk2_t7u":("Golf Mk2 US 7000 rpm, VDO","mk2",mk2(),T(255,278.3,30.64,7,maker="V",x=1000,us=2)),
 "mk2_t8u":("Golf Mk2 US 16V 8000 rpm, VDO","mk2",mk2(**FUEL),T(235.2,258.7,31.52,8,maker="V",x=1000,us=1)),
 "mk2_s120v":("Golf Mk2 120 mph, VDO","mk2",mk2(),S(10,120,225,495,maker="V",mph=1)),
 "mk2_s120m":("Golf Mk2 120 mph, Motometer","mk2",mk2(),S(10,120,225,495,maker="M",mph=1)),
 "mk2_s140v":("Golf Mk2 US 140 mph, VDO","mk2",mk2(),S(10,140,225,495,maker="V",mph=1)),
 "mk2_s160v":("Golf Mk2 16V 160 mph, VDO","mk2",mk2(),S(10,160,225,495,maker="V",mph=1,every=20)),
 "mk2_s160m":("Golf Mk2 16V 160 mph, Motometer","mk2",mk2(),S(10,160,225,495,maker="M",mph=1,every=20)),
 "mk2_s200m":("Golf Mk2 200 km/h, Motometer","mk2",mk2(),S(20,200,225,495,maker="M",every=20)),
 "mk2_s220v":("Golf Mk2 220 km/h, VDO","mk2",mk2(),S(20,220,225,495,maker="V",every=20)),
 "mk2_s260m":("Golf Mk2 260 km/h, Motometer","mk2",mk2(),S(20,260,225,495,maker="M",every=20)),
 "mk2_clock":("Golf Mk2 clock, Motometer","clock",clk(mk2,.560,.800),CL(maker="M")),
 "mk1_t7m":("Golf Mk1 GTI 7000 rpm, Motometer","mk1",rnd(),T(264,283,28.8,7,maker="M",style="round")),
 "mk1_t7v":("Golf Mk1 GTI 7000 rpm, VDO","mk1",rnd(),T(264,283,28.8,7,maker="V",style="round")),
 "mk1_s220":("Golf Mk1 GTI 220 km/h","mk1",rnd(),S(20,220,225,495,style="round",every=20)),
 "mk1_s100":("Golf Mk1 US 100 mph, VDO","mk1",rnd(),S(10,100,225,495,style="round",mph=1,maker="V",dots=1)),
 "mk1_clock":("Golf Mk1 clock, VDO","clock",clk(rnd,.500,.690),CL(maker="V",style="round")),
 "mk1b_tm":("Golf Mk1 1981 70 x100, Motometer","mk1r",sq(RED),T(238,265.5,36,7,maker="M",style="sq")),
 "mk1b_tv":("Golf Mk1 1981 70 x100, VDO","mk1b",sq(),T(238,265.5,36,7,maker="V",style="sq")),
 "mk1b_t2":("Golf Mk1 1981 two gauges, VDO","mk1b",sq(),T(238,265.5,36,7,maker="V",style="sq",two=1)),
 "mk1b_s120":("Golf Mk1 1981 120 mph, Motometer","mk1b",sq(),S(10,120,237.5,482,maker="M",style="sq",mph=1)),
 "mk1b_s200":("Golf Mk1 1981 200 km/h, VDO","mk1b",sq(),S(20,200,238,482,maker="V",style="sq",every=20)),
 "mk1b_clock":("Golf Mk1 1981 clock, VDO","clock",clk(sq,.500,.800),CL(maker="V",style="sq")),
 "rab_t":("Rabbit GTI 70 x100, VDO","rab",us(),T(281,300,29.8,7,maker="V",style="us")),
 "rab_s115":("Rabbit GTI 115 mph, VDO","rab",us(),S(15,115,237,483.5,maker="V",style="us",mph=1)),
 "rab_s85":("Rabbit 85 mph, VDO","rab",us(),S(15,85,234,448,maker="V",style="us",mph=1)),
}
def vang(id,v):                 # angle at a printed value (rev counters in thousands)
    p=VW[id][3]
    if p["kind"]=="tach": return p["a1"]+(v-1)*p["s"] if v>=1 else p["z"]+(p["a1"]-p["z"])*v
    return p["z"]+(v-p["lo"])*p["s"]

FIRST,COUNT=210,59              # shared needle images: every 5 degrees from here
def shown(id):                  # needle angle at 0, 10 ... 60 seconds
    p=VW[id][3]
    if p["kind"]=="tach": return [vang(id,i) for i in range(7)]
    k=1 if p["hi"]<120 else 2   # 10 seconds = 10 on slow dials, 20 on fast ones
    return [vang(id,p["lo"] if p["lo"]!=15 else 10)-9]+[vang(id,10*i*k) for i in range(1,7)]
for _id,(_l,_f,_c,_p) in VW.items():
    _c["family"]="vw_"+_f; _c["a0"]=FIRST; _c["count"]=COUNT; _c["step"]=1
    if _p["kind"]!="clock": _s=shown(_id); _c["a0"]=_s[0]; _c["stops"]=[a-_s[0] for a in _s]

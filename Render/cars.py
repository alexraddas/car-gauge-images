"""Measured geometry and look of each gauge. Lengths are in dial radii (R = 1 at the middle of
the scale marks), x right, y down, angles in degrees clockwise from 12 o'clock.
Solved from photos with a camera-angle fit, see docs/ADDING_A_GAUGE.md."""
K=1.78                      # Blender units per dial radius (same physical size as the Volvo dial)
PLATE=(2.40,3.20)           # area covered by the print artwork, centred on the pivot
CARS={
 # Copy this one to start a new gauge. Every field is explained in docs/ADDING_A_GAUGE.md
 "starter":dict(a0=240.0,step=30.0,per=10,view=2.28,window=None,      # 0 sits at 240 degrees, 30 degrees per printed number
   dial=dict(base=.0080,rough=.50,spec=.26,grain=(80,.30)),
   needle=dict(tip=.950,tail=.250,w0=.056,w1=.040,point=.0,color=(.88,.12,.02),glow=.50),
   hub=dict(r=.130,h=.10,color=(.0030,.0030,.0030),rough=.30,over=False),
   screws=[(-.330,0),(.330,0)],screw="slot",sub=None,
   filter=(1,.72,.38),cfilter=(1,.7,.5),emit=.85,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.75,.60,.50)],base=.30,lamp=((1,.76,.46),58)),
 "e30":dict(a0=248.12,step=27.97,per=10,view=2.28,            # step = degrees per printed number, per = seconds per number
   window=dict(top=(.363,.455),low=(.540,.655),arc=.535,out=1.040,depth=.20),
   dial=dict(base=.0085,rough=.50,spec=.26,grain=(80,.30)),
   needle=dict(tip=.875,tail=.262,w0=.064,w1=.036,point=.0,color=(.83,.060,.012),glow=.62),
   hub=dict(r=.122,h=.15,color=(.0035,.0035,.0035),rough=.26,over=False),
   screws=[(-.300,0),(.300,0)],screw="hole",
   sub=dict(pivot=(0,.34),aim=(-.195,.80),length=.485,w=.036,color=(.83,.060,.012)),
   filter=(1,.125,.018),cfilter=(.95,.9,.9),emit=1.05,bulbs=[(-.70,-.60,.80,.95),(.70,-.60,.80,.95),(-.45,.80,.50,.36),(.5,.85,.50,.34)],base=.34,lamp=((1,.30,.12),52)),
 "mk2":dict(a0=237.0,step=30.75,per=10,view=2.20,
   window=dict(top=(.290,.585),low=(.410,.880),arc=None,out=1.045,depth=.18),
   dial=dict(base=.0095,rough=.47,spec=.28,grain=(70,.34)),
   needle=dict(tip=.935,tail=.176,w0=.046,w1=.042,point=.034,color=(.86,.30,.060),glow=.50),
   hub=dict(r=.105,h=.15,color=(.0022,.0022,.0022),rough=.30,over=False),
   screws=[(-.333,0),(.333,0)],screw="slot",
   sub=dict(pivot=(0,.44),aim=None,length=.300,w=.034,color=(.86,.30,.060),sweep=31.5),
   filter=(.17,.86,.24),cfilter=(.60,.5,.5),emit=.92,bulbs=[(-.6,-.75,.85,.92),(.6,-.75,.85,.92),(0,.8,.5,.40)],base=.32,lamp=((.34,1,.46),46)),
 "delta":dict(a0=90.0,step=30.0,per=10,view=2.335,
   window=None,
   dial=dict(base=.0050,rough=.40,spec=.32,grain=(95,.20)),
   needle=dict(tip=1.045,tail=.235,w0=.064,w1=.027,point=.0,color=(.88,.50,.018),glow=.42),
   hub=dict(r=.142,h=.31,color=(.085,.125,.185),rough=.36,over=True),
   screws=[(-.344,0),(.344,0)],screw="cross",sub=None,
   filter=(1,.30,.030),cfilter=(1,.60,.3),emit=1.0,bulbs=[(-.55,-.75,.85,1),(.55,-.35,.80,.75),(0,.75,.75,.45)],base=.30,lamp=((1,.58,.26),46)),
 "p911":dict(a0=231.74,step=35.62,per=10,view=2.28,window=None,
   dial=dict(base=.0060,rough=.46,spec=.28,grain=(85,.26)),
   needle=dict(tip=.975,tail=.165,w0=.052,w1=.044,point=.028,color=(.92,.105,.012),glow=.55),
   hub=dict(r=.125,h=.10,color=(.0125,.0125,.0125),rough=.42,over=False),
   screws=[(-.295,0),(.295,0)],screw="hole",sub=None,
   filter=(1,.80,.50),cfilter=(1,.75,.6),emit=.80,bulbs=[(-.6,-.72,.85,.95),(.6,-.72,.85,.95),(0,.8,.55,.42)],base=.30,lamp=((1,.80,.56),60)),
 "f40":dict(a0=239.0,step=24.2,per=10,view=2.28,window=None,
   dial=dict(base=.0085,rough=.54,spec=.24,grain=(70,.36)),
   needle=dict(tip=.985,tail=.365,w0=.054,w1=.036,point=.030,color=(.80,.79,.74),glow=.34),
   hub=dict(r=.140,h=.10,color=(.0026,.0026,.0028),rough=.27,over=False),
   screws=[(-.348,0),(.348,0)],screw="slot",sub=None,
   filter=(1,.70,.34),cfilter=(1,.7,.5),emit=.85,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.75,.60,.50)],base=.30,lamp=((1,.74,.44),60)),
 "r32":dict(a0=210.0,step=24.0,per=10,view=2.20,window=None,
   dial=dict(base=.0300,rough=.60,spec=.22,grain=(60,.40)),
   needle=dict(tip=.985,tail=0,w0=.058,w1=.024,point=.006,color=(.88,.085,.040),glow=.60,tailbar=(.250,.058)),
   hub=dict(r=.132,h=.33,color=(.0200,.0200,.0210),rough=.38,over=True,pip=False,rim=(.0025,.0025,.0025)),
   screws=[(-.345,0),(.345,0)],screw="cross",sub=None,
   filter=(.50,1,.60),cfilter=(1,.6,.5),emit=.85,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(.2,.75,.60,.46)],base=.32,lamp=((.62,1,.70),46)),
 "saab":dict(a0=234.0,step=36.0,per=10,view=2.28,window=None,pivot=(0,-.170),   # needle really does sit above the middle of the dial
   dial=dict(base=.0070,rough=.55,spec=.24,grain=(75,.34)),
   needle=dict(tip=.915,tail=.225,w0=.108,w1=.030,point=.0,round=True,color=(.90,.42,.022),glow=.55),
   hub=dict(r=.128,h=.12,color=(.0024,.0024,.0024),rough=.26,over=False),
   screws=[],screw="hole",sub=None,
   clock=dict(pivot=(0,.634),hour=.335,minute=.475,hub=.075),
   filter=(.20,.95,.30),cfilter=(.75,.75,.5),emit=.90,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.65,.60,.62)],base=.32,lamp=((.42,1,.50),56)),
 "countach":dict(a0=241.2,step=26.4,per=10,view=2.28,window=None,
   dial=dict(base=.0080,rough=.50,spec=.26,grain=(80,.30)),
   needle=dict(tip=.950,tail=.262,w0=.058,w1=.052,point=.012,color=(.93,.345,.042),glow=.55),
   hub=dict(r=.160,h=.10,color=(.0028,.0028,.0028),rough=.28,over=False),
   screws=[(-.671,0),(.671,0)],screw="slot",sub=None,
   filter=(.17,1,.20),cfilter=(.70,.78,.5),emit=.90,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.80,.60,.58)],base=.32,lamp=((.40,1,.44),56)),
 "bmw2002":dict(a0=218.95,step=33.34,per=10,view=2.28,window=None,    # printed 0 sits at 235.0: the first thousand is cramped
   dial=dict(base=.0075,rough=.52,spec=.25,grain=(80,.30)),
   needle=dict(tip=.760,tail=.320,w0=.066,w1=.055,point=.0,round=True,color=(.84,.82,.72),glow=.34),
   hub=dict(r=.170,h=.09,color=(.0050,.0050,.0050),rough=.42,over=False),
   screws=[],screw="hole",sub=None,
   filter=(.92,.95,.88),cfilter=(1,.8,.6),emit=.80,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.80,.60,.50)],base=.30,lamp=((.96,.96,.90),58)),
 "tr250":dict(a0=300.0,step=30.0,per=10,view=2.24,window=None,
   dial=dict(base=.0070,rough=.58,spec=.22,grain=(65,.34)),
   needle=dict(tip=.918,tail=.373,w0=.047,w1=.038,point=.012,color=(.84,.80,.68),glow=.05),
   hub=dict(r=.079,h=.31,color=(.50,.48,.44),rough=.26,over=True,pip=False,metal=True,pin=.020),
   screws=[(-.367,-.050),(.367,-.050)],screw="slot",sub=None,
   bars=[dict(at=(0,0),deg=153.0,r0=0,r1=.316,w0=.022,w1=.020,z=.150,color=(.46,.018,.012)),dict(at=(0,0),deg=153.0,r0=.314,r1=.693,w0=.036,w1=.062,z=.150,color=(.46,.018,.012))],   # telltale: highest revs reached
   filter=(1,.80,.52),cfilter=(1,.8,.6),emit=.16,bulbs=[(-.5,-.75,.85,.95),(.5,-.75,.85,.95),(0,.7,.7,.45)],base=.30,lamp=((1,.76,.46),150)),
 "alfa":dict(a0=133.65,step=32.334,per=10,view=2.28,window=None,
   dial=dict(base=.0085,rough=.55,spec=.24,grain=(75,.32)),
   needle=dict(tip=1.101,tail=0,w0=.036,w1=.034,point=.0,color=(.84,.83,.76),glow=.05,tipbar=(.995,.0224)),
   hub=dict(r=.153,h=.31,color=(.60,.60,.61),rough=.24,over=True,pip=False,metal=True,pin=.014),
   screws=[(-.264,0),(.264,0)],screw="slot",sub=None,
   bars=[dict(at=(.900,.0095),deg=282.1,r0=0,r1=.316,w0=.036,w1=.016,z=.050,color=(.84,.83,.76))],
   covers=[dict(at=(1.330,0),r=.470,clip=1.22)],
   filter=(1,.84,.58),cfilter=(1,.8,.6),emit=.18,bulbs=[(-.5,-.75,.85,.95),(.5,-.75,.85,.95),(0,.7,.7,.50)],base=.32,lamp=((1,.80,.52),150)),
 "miata":dict(a0=226.8,step=33.65,per=10,view=2.32,window=None,                 # the real scale is uneven: stops are the marks 0..6
   stops=[0,20.1,56.8,93.5,126.3,162.3,201.9],
   dial=dict(base=.0120,rough=.50,spec=.25,grain=(80,.28)),
   needle=dict(tip=1.030,tail=.404,w0=.062,w1=.030,point=.0,color=(.80,.81,.76),glow=.52),
   hub=dict(r=.190,h=.36,color=(.0075,.0075,.0075),rough=.46,over=True,pip=False),
   ring=(1.098,.0125),
   screws=[(-.366,0),(.366,0)],screw="cross",sub=None,
   filter=(.13,.92,.34),cfilter=(.86,1.55,.90),emit=.88,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.80,.65,.62)],base=.34,lamp=((.42,1,.56),24)),
 "rx7":dict(a0=237.90,step=30.53,per=10,view=2.28,window=None,                  # printed 0 at 243.85, cramped first thousand
   dial=dict(base=.0140,rough=.55,spec=.24,grain=(75,.30)),
   needle=dict(tip=.900,tail=.255,w0=.058,w1=.032,point=.0,color=(.88,.86,.72),glow=.42),
   hub=dict(r=.175,h=.09,color=(.0300,.0310,.0340),rough=.50,over=False),
   screws=[(-.360,0),(.360,0),(-.364,.868),(.364,.868)],screw="cross",
   sub=dict(pivot=(0,.831),aim=None,length=.430,w=.044,color=(.86,.86,.84),sweep=41.8,up=True,crop=(0,.640,1.0,.60)),   # voltmeter = watch battery
   covers=[dict(at=(0,1.242),r=.457,clip=1.090)],
   filter=(1,.52,.12),cfilter=(1,.75,.30),emit=.85,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.70,.65,.62)],base=.32,lamp=((1,.62,.26),52)),
}

from vw import VW,vang
CARS.update({k:v[2] for k,v in VW.items()})

# rest and top of the scale, idle, rev limiter; in hundreds of rpm
import sets as _sets
DIALS=_sets.load(CARS)      # the makes in sets/
LOOK=dict(starter=(0,80,9,70),volvo=(2.2,80,9,65),e30=(0,80,9,73),mk2=(0,80,9,71),delta=(0,90,9,67),p911=(0,70,9,65),f40=(0,100,10,78),r32=(0,100,9,80),saab=(0,70,9,60),
 countach=(0,90,10,76),bmw2002=(0,80,9,66),tr250=(0,100,9,72),alfa=(3,80,9,62),miata=(0,80,9,71),rx7=(0,80,9,71),
 digifiz=(0,80,9,74),audi=(0,70,9,67),z31=(0,70,9,64),orca=(0,70,10,66),tundra=(0,60,9,57),monza=(0,66,9,62),incas=(0,70,9,67),vector=(0,80,9,70))

def needle_angle(car,v):        # degrees clockwise from 12 o'clock at v hundred rpm
    if car=="volvo": return (v-4)*10/3+322.7
    if car in DIALS: return _sets.at(DIALS[car],v)
    if car in VW: return vang(car,v/10 if VW[car][3]["kind"]=="tach" else v)
    a0,step=CARS[car]["a0"],CARS[car]["step"]
    if car=="miata":
        at=[0,20.1,56.8,93.5,126.3,162.3,201.9,232.2,264.1]; i=min(max(int(v//10),0),len(at)-2); return a0+at[i]+(at[i+1]-at[i])*min(max(v/10-i,0),1)
    first={"bmw2002":235.0,"saab":240.0,"rx7":243.85}.get(car); full=a0+step*v/10      # some scales start cramped
    return first+(a0+step-first)*v/10 if first and v<10 else full

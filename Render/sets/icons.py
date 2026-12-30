"""Toyota AE86 and other cars everybody knows from films, games and posters. Angles are measured from photos of real clusters."""
B3=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.78,.62,.52)]
def look(needle,hub,base=.0085,rough=.52,spec=.25,grain=(80,.30),screws=(),screw="cross",filt=(1,.72,.38),cfilt=(1,.7,.5),emit=.85,lamp=((1,.76,.46),58),view=2.28,bulbs=None,**k):
    n=dict(point=.0); n.update(needle)
    return dict(per=10,view=view,dial=dict(base=base,rough=rough,spec=spec,grain=grain),needle=n,hub=hub,screws=list(screws),screw=screw,filter=filt,cfilter=cfilt,emit=emit,bulbs=bulbs or B3,base=.32,lamp=lamp,**k)
T7=[0,1,2,3,4,5,6]

# --- Toyota AE86: the 1983-85 cluster (yellow above 100) and the 1985-87 one (pinstriped dial). Both share one scale.
AT=[(0,250.0),(8,448.6)]; AS=[(0,250.0),(10,253.4),(20,260.4),(180,459.5)]; A20=[0,20,40,60,80,100,120]
NIGHT86=dict(filt=(1,.135,.022),cfilt=(1,.36,.25),lamp=((1,.32,.11),36))
A1=look(dict(tip=.975,tail=.315,w0=.046,w1=.040,color=(.80,.77,.58),glow=.42),dict(r=.158,h=.33,color=(.030,.045,.066),rough=.55,over=True,pip=False),base=.0125,rough=.60,spec=.20,grain=(70,.34),screws=[(-.277,0),(.277,0)],**NIGHT86)
A2=look(dict(tip=.975,tail=.262,w0=.050,w1=.026,color=(.84,.84,.80),glow=.42),dict(r=.158,h=.33,color=(.032,.038,.050),rough=.55,over=True,pip=False),base=.0620,rough=.60,spec=.20,grain=(70,.34),screws=[(-.277,0),(.277,0)],**NIGHT86)

SUPRA=look(dict(tip=1.005,tail=.330,w0=.056,w1=.036,round=True,color=(.90,.17,.055),glow=.62),dict(r=.166,h=.09,color=(.0040,.0040,.0040),rough=.42,over=False),filt=(1,.80,.42),cfilt=(1,.55,.30),lamp=((1,.80,.48),54))
FD=look(dict(tip=1.030,tail=.310,w0=.050,w1=.032,color=(.86,.050,.045),glow=.75,tailbar=(.345,.088)),dict(r=.150,h=.10,color=(.0100,.0100,.0105),rough=.50,over=False),view=2.34,base=.0130,rough=.56,spec=.22,filt=(1,.125,.022),cfilt=(1,.9,.6),lamp=((1,.32,.11),40))
NSX=look(dict(tip=1.000,tail=.262,w0=.082,w1=.026,color=(.88,.072,.028),glow=.62),dict(r=.156,h=.10,color=(.0110,.0150,.0210),rough=.40,over=False),view=2.32,filt=(1,.075,.014),cfilt=(1,1,.7),lamp=((1,.24,.08),36),ring=(1.128,.010))
ITR=look(dict(tip=1.000,tail=.0,w0=.062,w1=.026,color=(.90,.56,.045),glow=.55),dict(r=.166,h=.33,color=(.0060,.0060,.0062),rough=.40,over=True,pip=False),view=2.32,base=.0160,rough=.58,spec=.22,filt=(1,.42,.085),cfilt=(1,.8,.5),lamp=((1,.62,.26),50))
EVO=look(dict(tip=.968,tail=.0,w0=.062,w1=.026,color=(.88,.040,.030),glow=.75),dict(r=.172,h=.33,color=(.0090,.0095,.0100),rough=.46,over=True,pip=False),view=2.34,filt=(1,.10,.035),cfilt=(1,.9,.7),emit=.95,lamp=((1,.34,.16),46),ring=(1.118,.022))
# the DeLorean numbers stand outside the marks, so the whole scale is drawn at .80 to fit them in
_dh=dict(r=.160,h=.10,color=(.0040,.0040,.0042),rough=.45,over=False)
DMC=look(dict(tip=.790,tail=.262,w0=.066,w1=.017,color=(.84,.84,.80),glow=.40),_dh,base=.0065,rough=.56,spec=.22,filt=(.60,1,.62),cfilt=(1,.85,.7),lamp=((.72,1,.76),44))

def D(label,needles,scale,shown,look,kind="tach"): return dict(label=label,needles=needles,kind=kind,scale=scale,shown=shown,look=look)
DIALS={
 "ae86_tach":D("Toyota AE86 rev counter, 1983","ae86a",AT,T7,A1),
 "ae86_speed":D("Toyota AE86 speedometer, 1983","ae86a",AS,A20,A1,"speedo"),
 "ae86_tach2":D("Toyota AE86 rev counter, 1985","ae86b",AT,T7,A2),
 "ae86_speed2":D("Toyota AE86 speedometer, 1985","ae86b",AS,A20,A2,"speedo"),
 "supra_tach":D("Toyota Supra A80 rev counter","supra",[(0,244.6),(.2,249.4),(.4,252.8),(.6,258.6),(.8,264.3),(1,270),(8,480)],T7,SUPRA),
 "fd_tach":D("Mazda RX-7 FD rev counter","fd",[(0,228.8),(.5,236.6),(1,252.4),(9,498.9)],T7,FD),
 "nsx_tach":D("Honda NSX rev counter","nsx",[(0,221.6),(1,240),(9,480)],T7,NSX),
 "itr_tach":D("Honda Integra Type R rev counter","itr",[(0,247),(1,264),(10,480)],T7,ITR),
 "evo_tach":D("Mitsubishi Lancer Evo IX rev counter","evo",[(0,255.9),(1,271.1),(9,422.05)],T7,EVO),
 "delorean_speed":D("DeLorean speedometer","delorean",[(5,236.4),(85,483.6)],[0,10,20,30,40,50,60],DMC,"speedo"),
 "delorean_tach":D("DeLorean rev counter","delorean",[(0,235.6),(80,484.4)],[0,10,20,30,40,50,60],DMC),
}

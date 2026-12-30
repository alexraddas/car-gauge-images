"""Volvo 240 dials, 1975 to 1993. Measured with measure.py: 1 = middle of the scale marks, angles clockwise from 12 o'clock.
The numbers sit outside the marks, so the whole print is drawn smaller: U is the size of the measured unit on the plate."""
WARM=dict(filter=(1,.74,.34),cfilter=(.95,.70,.40),emit=.92,bulbs=[(-.6,-.95,.95,.92),(.6,-.95,.95,.92),(0,.8,.5,.34)],base=.30,lamp=((1,.70,.36),46))     # white bulbs behind the hood
ORANGE,CREAM=(.86,.150,.018),(.78,.70,.46)
def look(U,col,tip,tail,w,hubr,scr,view=2.42,**k):
    d=dict(view=view,dial=dict(base=.0100,rough=.50,spec=.26,grain=(70,.36)),needle=dict(tip=tip*U,tail=tail*U,w0=w*U,w1=w*U*.92,point=.030,color=col,glow=.50),
      hub=dict(r=hubr*U,h=.15,color=(.0085,.0085,.0088),rough=.52,over=False),screws=[(-scr*U,0),(scr*U,0)],screw="slot",per=10,window=None,sub=None,**WARM); d.update(k); return d
US,UT,UE,UC=.80,.90,.85,.82
sp=lambda c=ORANGE:look(US,c,1.000,.285,.074,.185,.522)
ta=lambda:look(UT,ORANGE,1.030,.277,.090,.195,.490)
MPH20=[0,20,40,60,80,100,120]
DIALS={
 # 1975 to 1980: square speedometer on the left, small rev counter in the middle
 "v240_e130":dict(label="Volvo 240 1975 130 mph",needles="v240e",kind="speedo",U=US,scale=[(10,226.8),(15,238.7),(20,250.35),(130,497.4)],shown=[7,20,40,60,80,100,120],look=sp(CREAM)),
 "v240_e85":dict(label="Volvo 240 1980 85 mph",needles="v240e",kind="speedo",U=US,scale=[(0,224.6),(15,242.0),(85,495.2)],shown=[0,10,20,30,40,50,60],look=sp(CREAM)),
 "v240_e200":dict(label="Volvo 240 1975 200 km/h",needles="v240e",kind="speedo",U=US,scale=[(20,226.4),(30,242.4),(200,496.5)],shown=[15,20,40,60,80,100,120],look=sp(CREAM)),
 "v240_et7":dict(label="Volvo 240 1975 7000 rpm",needles="v240et",kind="tach",U=UE,scale=[(0,240.6),(.5,251.1),(7,478.0)],shown=[0,1,2,3,4,5,6],look=look(UE,CREAM,1.007,.486,.100,.270,3)),
 # 1981 to 1985
 "v240_s85":dict(label="Volvo 240 1981 85 mph",needles="v240s",kind="speedo",U=US,scale=[(0,225.6),(15,243.6),(85,494.7)],shown=[0,10,20,30,40,50,60],look=sp()),
 "v240_s120":dict(label="Volvo 240 1984 120 mph",needles="v240s",kind="speedo",U=US,scale=[(0,225.6),(10,235.5),(20,259.7),(120,497.25)],shown=MPH20,look=sp()),
 "v240_s200":dict(label="Volvo 240 1983 200 km/h",needles="v240s",kind="speedo",U=US,scale=[(20,224.7),(30,240.2),(200,496.4)],shown=[15,20,40,60,80,100,120],look=sp()),
 "v240_t7w":dict(label="Volvo 240 7000 rpm, white band",needles="v240t",kind="tach",U=UT,scale=[(0,237.2),(.5,247.7),(1,265.6),(7,482.0)],shown=[0,1,2,3,4,5,6],look=ta()),
 "v240_t7y":dict(label="Volvo 240 Turbo 7000 rpm, yellow band",needles="v240t",kind="tach",U=UT,scale=[(0,237.2),(.5,247.7),(1,265.6),(7,482.0)],shown=[0,1,2,3,4,5,6],look=ta()),
 "v240_clock":dict(label="Volvo 240 quartz clock",needles="v240c",kind="clock",U=UC,look=look(UC,ORANGE,.02,0,.012,.200,.514,view=2.40,clock=dict(pivot=(0,0),hour=.805*UC,minute=1.055*UC,hub=.035,frame=1.8,flat=dict(hour=.100*UC,minute=.078*UC,tail=.354*UC,point=.045)),hub=dict(r=.200*UC,h=.050,color=(.0085,.0085,.0088),rough=.52,over=False))),
 # 1986 to 1993: the tenths wheel has a window of its own
 "v240_l120":dict(label="Volvo 240 1990 120 mph",needles="v240s",kind="speedo",U=US,scale=[(0,225.4),(6.2,231.6),(10,239.9),(20,262.6),(120,493.6)],shown=MPH20,look=sp()),
 "v240_l200":dict(label="Volvo 240 1989 200 km/h",needles="v240s",kind="speedo",U=US,scale=[(20,225.4),(30,244.5),(200,492.15)],shown=[15,20,40,60,80,100,120],look=sp()),
}

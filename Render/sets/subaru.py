"""Subaru Impreza WRX and STI dials. Angles measured from straight-on photos; the first mark sits closer to the second than the rest do, as on the real ones."""
from cars import CARS
_b={k:v for k,v in CARS["starter"].items() if k not in("a0","step")}
def _look(**k): return {**_b,"screws":[],"view":2.28,**k}
RED,ORANGE,YELLOW,WHITE=(.80,.045,.018),(.88,.13,.02),(.86,.50,.03),(.86,.86,.84)
_grn=dict(filter=(.30,1,.42),cfilter=(1,.42,.30),lamp=((.62,1,.70),30))
_red=dict(filter=(1,1,1),cfilter=(1,1,1),lamp=((1,.30,.20),20),base=.75)
_plain=dict(tip=.96,tail=.0,w0=.044,w1=.022,point=.0,glow=.8)
def _cap(r,c,h=.12,over=False): return dict(r=r,h=h,color=(c,c,c),rough=.42,over=over,pip=False)
_gc8=_look(needle=dict(_plain,tail=.275,w0=.056,w1=.030,color=(.86,.07,.025)),hub=_cap(.140,.006,.10),screws=[(-.345,0),(.345,0)],screw="cross",emit=.8,**_grn)
_sti5=_look(needle=dict(_plain,w0=.036,w1=.022,tip=.97,color=ORANGE),hub=_cap(.170,.010,.30,True),screws=[(-.576,.497)],screw="hole",emit=1.0,**{**_grn,"lamp":((.62,1,.70),7),"base":.65})
_bug=_look(needle=dict(_plain,w0=.054,w1=.028,color=RED,tailbar=(.25,.052)),hub=_cap(.150,.11),ring=(1.118,.016),emit=.8,**{**_grn,"lamp":((.62,1,.70),13)})
_gda=_look(needle=dict(_plain,w0=.052,w1=.026,color=YELLOW),hub=_cap(.155,.055),ring=(1.118,.016),emit=.8,**{**_grn,"lamp":((.62,1,.70),13)})
_blob=_look(needle=dict(_plain,w0=.040,w1=.022,color=RED,glow=1.6),hub=_cap(.182,.045),ring=(1.168,.072),emit=1.1,lit=.55,**{**_red,"lamp":((1,.42,.32),26)})
_hawk=dict(_blob,needle=dict(_plain,w0=.040,w1=.020,color=ORANGE,glow=1.6))
_gr=_look(needle=dict(_plain,w0=.034,w1=.026,tip=.975,color=WHITE,glow=1.3),hub=_cap(.212,.004,.30,True),emit=1.0,lit=.60,**_red)
_grm=dict(_gr,hub=_cap(.270,.004,.30,True))
_va=_look(needle=dict(_plain,w0=.052,w1=.026,tip=1.03,tail=.15,color=WHITE,glow=1.3,tailbar=(.27,.062)),hub=_cap(.150,.008,.10),emit=1.1,lit=.60,**_red)
def _small(at,aim,r1):
    import math; return [dict(at=at,deg=math.degrees(math.atan2(aim[0]-at[0],at[1]-aim[1])),r0=.12,r1=r1,w0=.030,w1=.020,z=.03,color=WHITE)]
def _t(label,n,scale,look,top=6): return dict(label=label,needles=n,kind="tach",scale=scale,shown=list(range(7)),look=look)
def _s(label,n,scale,look): return dict(label=label,needles=n,kind="speedo",scale=scale,shown=[0,20,40,60,80,100,120],look=look)
DIALS={
"sub_gc8_tach":_t("WRX 1990s rev counter","sub_gc8",[(0,250.0),(1,266.8),(9,470.1)],_gc8),
"sub_gc8_kmh":_s("WRX 1990s 180 km/h","sub_gc8",[(0,249.4),(20,258.4),(180,471.5)],_gc8),
"sub_sti5_tach":_t("STI white-face rev counter","sub_sti5",[(0,231.2),(1,249.27),(9,488.9)],_sti5),
"sub_sti5_kmh":_s("STI white-face 180 km/h","sub_sti5",[(0,231.5),(20,249.0),(180,486.9)],_sti5),
"sub_bug_tach":_t("STI 2001 rev counter","sub_bug",[(0,234.65),(1,251.57),(9,486.0)],_bug),
"sub_wrx_tach":_t("WRX 2002 rev counter","sub_gda",[(0,235.3),(1,252.2),(9,483.8)],_gda),
"sub_wrx_mph":_s("WRX 2002 140 mph","sub_gda",[(0,236.5),(20,261.6),(140,487.6)],_gda),
"sub_blob_tach":_t("STI 2004 rev counter","sub_blob",[(0,235.0),(1,251.62),(9,485.0)],_blob),
"sub_blob_kmh":_s("STI 2004 180 km/h","sub_blob",[(0,232.9),(20,249.6),(180,485.0)],_blob),
"sub_hawk_tach":_t("STI 2006 rev counter","sub_hawk",[(0,235.2),(1,251.88),(9,484.8)],_hawk),
"sub_gr_tach":_t("STI 2008 rev counter","sub_gr",[(0,224.5),(1,242.31),(8,430.8)],_gr),
"sub_gr_mph":_s("STI 2008 160 mph","sub_grm",[(0,239.5),(20,261.57),(160,477.1)],_grm),
"sub_va_tach":_t("STI 2015 rev counter","sub_va",[(0,269.6),(1,294.32),(8,501.1)],dict(_va,bars=_small((-.534,.265),(-.896,.645),.52))),
"sub_va_mph":_s("STI 2015 180 mph","sub_va",[(0,273.0),(20,293.93),(180,501.0)],dict(_va,bars=_small((-.489,.260),(-.664,.683),.46))),
}

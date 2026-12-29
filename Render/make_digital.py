"""Artwork for the digital dashes: python make_digital.py <car> [...]
Canvas is 600 x 780 (the watch shows y 25...755; the system clock sits at x 435-547, y 90-120).
Every element has a surface colour and an emitted colour, both linear. Writes per car:
  dg_<car>_print/pglow.png  always visible: surface, light        dg_<car>_seg/sglow.png  lit segments: surface, light
  dg_<car>_win.json         recessed windows for Blender          ../Resources/Gauge/<car>.json  what the app switches on, in screen widths
  ../Resources/Gauge/<car>_<day|night>_<strip>.png                digits and tapes that scroll"""
import json,math,os,subprocess,sys
import numpy as np
from PIL import Image,ImageFilter
W,H,Z=600,780,4
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
RES="../Resources/Gauge/"
CAP={"Helvetica Neue":.714,"Futura":.752,"DIN Condensed":.712,"DIN Alternate":.712,"Andale Mono":.70,"Avenir Next Condensed":.708,"Avenir Next":.708}
layers={"print":[],"seg":[]}; fields=[]; windows=[]; strips=[]; meta={}
def reset():
    for v in layers.values(): v.clear()
    fields.clear(); windows.clear(); strips.clear(); meta.clear()
def hexa(c): return "#"+"".join("%02x"%round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in (min(max(q,0),1) for q in c))
K0=(0,0,0)
def put(svg,ink,layer="print"): layers[layer].append((svg,ink))          # ink = (surface, light); "@" in the svg is the colour
def fmt(P): return " ".join("%.2f,%.2f"%(p[0],p[1]) for p in P)
def poly(P,ink,layer="print"): put('<polygon points="%s" fill="@"/>'%fmt(P),ink,layer)
def path(d,ink,w=0,layer="print",x=""): put('<path d="%s" %s %s/>'%(d,'fill="none" stroke="@" stroke-width="%.2f"'%w if w else 'fill="@"',x),ink,layer)
def line(x0,y0,x1,y1,ink,w,layer="print"): path("M%.2f %.2fL%.2f %.2f"%(x0,y0,x1,y1),ink,w,layer)
def rect(x,y,w,h): return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def rr(x,y,w,h,r,sl=0): return [(cx+r*math.cos(math.radians(a+15*i))+sl*(y+h-(cy+r*math.sin(math.radians(a+15*i)))),cy+r*math.sin(math.radians(a+15*i))) for cx,cy,a in((x+r,y+r,180),(x+w-r,y+r,270),(x+w-r,y+h-r,0),(x+r,y+h-r,90)) for i in range(7)]
def text(s,x,y,h,ink,w=None,font="Helvetica Neue",wt=500,at="middle",skew=0,layer="print",sp=0):
    put('<text transform="translate(%.2f %.2f) skewX(%.1f)" text-anchor="%s" font-family="%s" font-weight="%d" font-size="%.2f" letter-spacing="%.2f" fill="@"%s>%s</text>'%(x,y+h/2,-skew,at,font,wt,h/CAP[font],sp,' textLength="%.2f" lengthAdjust="spacingAndGlyphs"'%w if w else "",s),ink,layer)
def offset(P,w):
    P=np.array(P,float); d=np.gradient(P,axis=0); n=np.stack([-d[:,1],d[:,0]],1)/np.hypot(*d.T)[:,None]*w/2; return [tuple(p) for p in P+n]+[tuple(p) for p in (P-n)[::-1]]
def bez(a,b,c,d,n=36): t=np.linspace(0,1,n)[:,None]; a,b,c,d=map(np.array,(a,b,c,d)); return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
def digit(x,y,h,w=.733,t=.145,r=.10,g=.017,sl=0):
    """seven segments a b c d e f g with rounded outer corners and mitred joints"""
    w,t,r,g,m=w*h,t*h,r*h,g*h,h/2; q=r*(1-math.sqrt(.5)); s=.72*g
    def arc(cx,cy,a,b,n=5): return [(cx+r*math.cos(math.radians(a+(b-a)*i/n)),cy+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
    A=[(q+s,q-s*.2)]+arc(r,r,240,270)+arc(w-r,r,270,300)+[(w-q-s,q-s*.2),(w-t-s,t),(t+s,t)]
    F=[(q-s*.2,q+s)]+arc(r,r,210,180)+[(0,m-.42*t-s),(.38*t,m-.12*t-s),(t,m-t/2-s*1.6),(t,t+s)]
    B=[(w-a,b) for a,b in F]; E=[(a,h-b) for a,b in F]; C=[(w-a,h-b) for a,b in F]; D=[(a,h-b) for a,b in A]
    G=[(.45*t+s,m),(t+s,m-t/2),(w-t-s,m-t/2),(w-.45*t-s,m),(w-t-s,m+t/2),(t+s,m+t/2)]
    return [[(x+a+sl*(h-b),y+b) for a,b in p] for p in(A,B,C,D,E,F,G)]
ON={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"," ":""}
def static(s,x,y,h,pitch,ink,**k):
    for i,c in enumerate(s):
        for j in ON[c]: poly(digit(x+i*pitch,y,h,**k)["abcdefg".index(j)],ink)
u=lambda P:[[round(float(a)/W,5),round(float(b)/W,5)] for a,b in P]
def digits(source,cells,ink,pad=False,ghost=None,halo=True):
    for d in cells:
        for p in d:
            poly(p,ink,"seg")
            if ghost: poly(p,ghost)
    fields.append(dict(kind="digits",source=source,digits=[[u(p) for p in d] for d in cells],pad=pad,halo=halo))
def bars(source,at,shapes,ink,pick=False,ghost=None,halo=True):
    for i,p in enumerate(shapes):
        c=ink(i) if callable(ink) else ink; poly(p,c,"seg")
        if ghost: poly(p,ghost)
    fields.append(dict(kind="pick" if pick else "bars",source=source,at=[round(float(a),3) for a in at],shapes=[u(p) for p in shapes],halo=halo))
def when(source,shape,ink): poly(shape,ink,"seg"); fields.append(dict(kind="when",source=source,shapes=[u(shape)],halo=True))
def drums(name,source,x,y,w,h,pitch,n,svg,day,night):
    """a strip with 0...9 below each other, one window per digit"""
    strips.append((name,w,h*10,"".join(svg(i,w/2,h*(i+.5)) for i in range(10)),day,night))
    for i in range(n): fields.append(dict(kind="strip",source=source,digit=i,of=n,image=name,x=round((x+i*pitch)/W,5),anchor=round((y+h/2)/W,5),size=[round(w/W,5),round(h*10/W,5)],origin=round(h/2/W,5),unit=round(h/W,5),clip=[u(rect(x+i*pitch,y,w,h))]))
# --- icons, about 28 units wide, centred
def icon(kind,x,y,ink,s=1,layer="print",w=2):
    D={"battery":"M-13 -7H13V9H-13ZM-9 -7V-10H-4V-7M4 -7V-10H9V-7M-9 0H-4M4 0H9M6.5 -2.5V2.5","beam":"M1 -9H5Q14 -9 14 0Q14 9 5 9H1Q4 0 1 -9ZM-14 -6H-3M-14 -2H-2M-14 2H-2M-14 6H-3",
     "fog":"M-1 -9H-5Q-14 -9 -14 0Q-14 9 -5 9H-1Q2 0 -1 -9ZM4 -5L13 -5M4 0H13M4 5H13M9 -9Q6 -4 9 0T9 9","warn":"M0 -11L13 10H-13ZM0 -4V4M0 6V8","hazard":"M0 -11L13 10H-13ZM0 -4L6 6H-6Z",
     "oil":"M-9 -3H4L13 -6L6 6H-9ZM-9 -1L-14 -4M-5 -3V-7H0V-3M14 0V3","temp":"M0 -12V5M0 -10H6M0 -6H6M0 -2H6M-3 5A3 3 0 1 0 3 5M-13 8Q-9 5 -6 8M6 8Q9 5 13 8M-13 12Q-9 9 -5 12T3 12T11 12","arrows":"M-13 0L-6 -7V-3H-2V3H-6V7ZM13 0L6 -7V-3H2V3H6V7Z",
     "window":"M-13 -8H13V8H-13ZM-6 -5Q-9 -1 -6 2T-6 11M0 -5Q-3 -1 0 2T0 11M6 -5Q3 -1 6 2T6 11","belt":"M0 -7A4 4 0 1 0 .1 -7M-6 12Q-7 0 0 -1Q7 0 6 12M-5 1L6 10","car":"M-14 5Q-13 -1 -6 -1L-1 -6H6L10 -1Q14 0 14 5Z","brake":"M0 -9A9 9 0 1 0 .1 -9M0 -5V2M0 4V6M-11 -8Q-15 0 -11 8M11 -8Q15 0 11 8"}
    if kind=="pump": put('<g transform="translate(%.1f %.1f) scale(%.3f)"><path d="M-9 13V-11Q-9 -13 -7 -13H3Q5 -13 5 -11V13ZM-6 -9V-2H2V-9Z" fill-rule="evenodd" fill="@"/><path d="M-11 13.5H7M5 1H7.5Q9 1 9 3V8Q9 11 11 11Q13 11 13 8V-4L9 -9" fill="none" stroke="@" stroke-width="1.8"/></g>'%(x,y,s),ink,layer)
    else: put('<g transform="translate(%.1f %.1f) scale(%.3f)"><path d="%s" fill="none" stroke="@" stroke-width="%.2f" stroke-linejoin="round"/></g>'%(x,y,s,D[kind],w),ink,layer)

def audi():
    G=((.42,.78,.66),(.36,1,.80)); O=((.75,.13,.03),(1,.17,.03)); A=((.85,.36,.03),(1,.42,.03)); D=lambda c:(tuple(.05*v+.004 for v in c[0]),K0)
    meta.update(halo=[.35,1,.86,.26]); cx,cy,a,b=444.9,569.4,395,419; f=lambda v:math.radians(1.6+14.55*(v-1)); P=lambda v,r:(cx-a*r*math.cos(f(v)),cy-b*r*math.sin(f(v)))
    for i in range(1,8): text(str(i),*P(i,1.0),25,G,font="Futura")
    for i in range(1,7):
        path("M"+"L".join("%.2f %.2f"%P(v,.955) for v in np.linspace(i+.17,i+.83,12)),G,3.2); path("M%.2f %.2fL%.2f %.2f"%(*P(i+.5,.955),*P(i+.5,.985)),G,3.2)
    text("1/min",112,148,21,G,68,"Futura"); text("x1000",112,178,21,G,68,"Futura")
    sh=[]; at=[]
    for i in range(5): v0=.45+.55*i/5; sh.append([P(v0+.012,.905),P(v0+.098,.905),P(v0+.098,.79),P(v0+.012,.79)]); at.append(2*i+2)
    for i in range(60): v0=1+i/10+(.02 if i%10==0 else 0); v1=1+(i+1)/10-(.02 if i%10==9 else 0); sh.append([P(v0+.013,.905),P(v1-.013,.905),P(v1-.013,.79),P(v0+.013,.79)]); at.append(i+11)
    gh=((.011,.017,.016),(.004,.010,.008)); bars("seconds",at,sh,G,ghost=gh)
    k=dict(w=.70,t=.150,sl=.066); digits("seconds",[digit(286+i*133,318,172,**k) for i in range(2)],G,ghost=gh); text("km/h",520,517,20,G,58,"Futura")
    k=dict(w=.68,t=.125,sl=.05); digits("time",[digit(x,556,54,**k) for x in(168,214,274,320)],G,ghost=gh)
    for y in(571,592): poly(rect(261,y,5.5,5.5),G)
    text("Uhr-Zeit",266,535,19,G,92,"Futura")
    digits("battery",[digit(424+i*47,556,54,**k) for i in range(2)],G,ghost=gh); text("L",520,602,14,G,font="Futura"); icon("pump",546,583,G,1.5)
    X=[70+i*59 for i in range(8)]
    for i,(ic,c) in enumerate((("warn",A),("oil",O),("battery",O),("hazard",O),("fog",O),("beam",A),("arrows",G),("window",O))):
        bg=(.030,.034,.110) if i==5 else tuple(.035*v+.004 for v in c[0]); poly(rr(X[i],634,48,38,3),(bg,K0)); icon(ic,X[i]+24,653,D(c),1.12)
    when("low",rr(X[2],634,48,38,3),O); icon("battery",X[2]+24,653,((.05,.01,.004),K0),1.12,"seg")
    when("night",rr(X[5],634,48,38,3),((.05,.06,.32),(.03,.045,.42))); icon("beam",X[5]+24,653,A,1.12,"seg")
    drums("drum","date",206,697,27,36,32,6,lambda i,x,y:'<rect x="0" y="%.1f" width="27" height="36" fill="#0b0c0c"/><text x="%.1f" y="%.1f" text-anchor="middle" font-family="DIN Alternate" font-weight="700" font-size="31" fill="@">%d</text>'%(y-18,x,y+11,i),"#5d6d64","#4e8a68")

def z31():
    G=((.24,.80,.52),(.16,1,.56)); WH=((.52,.54,.54),(.30,.33,.32)); R=((.72,.085,.035),(.62,.055,.02)); gh=((.014,.026,.022),(.003,.012,.008)); GR=((.026,.028,.029),(.0025,.004,.0035))
    meta.update(halo=[.22,1,.62,.28]); T=lambda s,x,y,h,c=WH,w=None,at="middle":text(s,x,y,h,c,w,"Helvetica Neue",700,at)
    for i in range(1,25): line(i*24,20,i*24,760,GR,.8)
    for i in range(1,32): line(0,i*24,600,i*24,GR,.8)
    path("M60 152H410L420 268H60Z",WH,2.6); T("SPEED",60,137,14,WH,72,"start"); path("M420 268H548",WH,2)
    k=dict(w=.60,t=.13,sl=.10); digits("seconds",[digit(118+i*66,164,80,**k) for i in range(3)],G,ghost=gh); T("MPH",362,232,20,G,62)
    for i,v in enumerate((35,45,55,65,75)): x=96+i*72; poly(rect(x-3,254,6,6),G); T(str(v),x,283,12)
    T("MPH",462,283,12)
    digits("seconds",[digit(72+i*31,302,38,**k) for i in range(2)],G,ghost=gh); T("x100r/min",190,331,14,WH,92)
    # torque-curve tach: 37 bars, five to the thousand above 1000 rpm
    ix=lambda r:1+(r-.5)*10 if r<1 else 6+(r-1)*5; rp=[.3,.5,1,2,3,4,5,5.6,6,7,7.2]; hh=np.array([64,68,82,119,162,214,249,252.5,247,215,206])*.80
    top=lambda i:float(np.mean([np.interp(i+d,[ix(r) for r in rp],hh) for d in np.linspace(-2,2,9)])); B,x0,p=522,74,12.6; sh=[]; at=[]
    for i in range(37):
        x=x0+i*p; t=top(i) if 2<i<35 else float(np.interp(i,[ix(r) for r in rp],hh)); y=B; at.append(3 if i==0 else 5+(i-1) if i<=6 else 10+(i-6)*2)
        cells=[]
        while y>B-t+1.5: y1=max(y-27,B-t); cells.append(rect(x,y1+.9,8.7,y-y1-1.8)); y=y1
        for c in cells: sh.append((at[-1],c))
    bars("seconds",[a for a,_ in sh],[c for _,c in sh],G,ghost=gh)
    path("M"+"L".join("%.2f %.2f"%(x0+i*p+4.3,B-top(i)-6) for i in np.linspace(-.8,36.8,90)),R,3.4)
    path("M%.1f %.1fV534H%.1fV%.1f"%(x0-6,B-top(0)-4,x0+37*p+2,B-top(36)-4),WH,2.8)
    for r in(.5,1,2,3,4,5,6,7): x=x0+ix(r)*p+4.3; poly(rect(x-4.3,524.5,8.7,5),G); T(".5" if r==.5 else str(r),x,551,16,R if r>5 else WH)
    path("M%.1f 541V537.5H%.1fV541"%(x0+31*p-4,x0+36*p+12),R,2.4); T("TACH",68,574,15,WH,60,"start"); T("x1000r/min",542,574,12,WH,92,"end")
    path("M60 590H548",WH,1.6)
    bars("battery",[i*10-4 for i in range(1,11)],[rect(98,702-i*9.6,30,7.8) for i in range(1,11)],G,ghost=gh); line(91,606,91,702,G,2.6); path("M144 606H136V702H144M136 654H143M136 630H140M136 678H140",G,2.4)
    for s,y in(("F",609),("½",655),("E",700)): T(s,158,y,13,G)
    icon("pump",186,622,WH,1.05); T("FUEL",186,652,10.5)
    k=dict(w=.60,t=.125,sl=.10); digits("time",[digit(x,612,46,**k) for x in(222,258,304,340)],G,ghost=gh); [poly(rect(296,y,5,5),G) for y in(625,642)]
    path("M222 688H382V720H222Z",WH,2); T("MILE",365,704,9)
    drums("drum","date",228,691,18,26,20,6,lambda i,x,y:'<rect x="0" y="%.1f" width="18" height="26" fill="#0d0e0f"/><text x="%.1f" y="%.1f" text-anchor="middle" font-family="Helvetica Neue" font-weight="500" font-size="22" fill="@">%d</text>'%(y-13,x,y+8,i),"#a5a8a6","#4d5f57")
    for x,a,b,m,n in((420,"270","120",.10,"°F"),(468,"90","0",.52,"lb/in²"),(516,"16","10",.46,"V")):
        line(x-7,610,x-7,692,G,2.2); path("M%d 610H%dV692H%d"%(x+15,x+9,x+15),G,2.2); poly(rect(x-4,690-m*80,11,4.5),G); T(a,x+26,612,9,G); T(b,x+26,690,9,G); T(n,x+8,712,9.5)

def monza():
    Y=((.88,.40,.035),(1,.80,.32)); L=((.80,.36,.03),(.92,.70,.27)); cell=((.013,.034,.020),(.006,.105,.040)); R=((.62,.035,.03),(.85,.05,.04)); YG=((.44,.46,.05),(.03,.03,.004)); GRY=((.20,.21,.22),K0)
    meta.update(halo=[1,.86,.45,.20],night_bg=1)
    for i in range(41): line(i*15,0,i*15,780,((.0045,.0045,.005),K0),2.2)
    for i in range(53): line(0,i*15,600,i*15,((.0045,.0045,.005),K0),2.2)
    windows.extend([rr(30,130,540,374,16),rr(30,522,322,206,14),rr(368,522,202,206,14)])
    X=lambda n:72+(n-960)*1.43; V=lambda n:214+(n-182)*.905; NX=lambda v:float(np.interp(v,[0,5,10,20,30,40,50,60,65.2],[960,985,1016,1058,1099.7,1141,1182,1224.5,1246]))
    TP=np.array([(960,444),(990,420),(1020.6,393),(1062.9,352.6),(1100.6,301),(1135.4,254.4),(1168.6,216.6),(1185,197),(1195.8,187),(1207.9,182),(1221.5,183.4),(1232,194),(1240,210),(1246,226)]); BT=np.array([(960,479),(1000,452),(1036,424),(1069,393),(1102,352.6),(1138,302.7),(1171.6,262),(1206,219.7),(1224.5,240.8),(1246,260)])
    tp=lambda n:float(np.interp(n,TP[:,0],TP[:,1])); bt=lambda n:float(np.interp(n,BT[:,0],BT[:,1])); xs=np.linspace(960,1246,70)
    poly([(X(n),V(tp(n))) for n in xs]+[(X(n),V(bt(n))) for n in xs[::-1]],cell)
    vs=list(np.arange(0,10,1.25))+list(np.arange(10,65,2)); sh=[]
    for v0,v1 in zip(vs,vs[1:]+[65.2]):
        q=np.linspace(NX(v0)+.45,NX(v1)-.45,5); sh.append([(X(n),V(tp(n))) for n in q]+[(X(n),V(bt(n))) for n in q[::-1]])
    bars("seconds",[max(v,.6) for v in vs],sh,Y)
    N=dict(font="DIN Condensed",wt=700,skew=9)
    for s,(x,y),d in(("5",(985,394),(985,417)),("10",(1020,362.5),(1016,386)),("20",(1056,316),(1058,341)),("30",(1096,260),(1099.7,284.6)),("40",(1136,206.7),(1141,230)),("50",(1175,161),(1182,185)),("60",(1231,151),(1224.5,174)),("70",(1270,190),None)):
        text(s,X(x),V(y),29,L,**N)
        if d: put('<circle cx="%.1f" cy="%.1f" r="4.6" fill="@"/>'%(X(d[0]),V(d[1])),L)
    path("M%.1f %.1fQ%.1f %.1f %.1f %.1f"%(X(1239),V(186),X(1249),V(219),X(1270),V(236)),R,7,x='stroke-linecap="round"')
    text("min",112,196,17,L,**N); text("-1",146,187,12,L,**N); text("x100",122,226,18,L,**N)
    icon("arrows",430,478,YG,.8); icon("hazard",478,476,YG,.85); icon("brake",526,477,YG,.8)
    for i in range(3): poly(rr(58+i*92,538,76,104,9,.12),cell)
    digits("seconds",[digit(62+i*92,542,96,w=.71,t=.20,r=.075,g=.012,sl=.12) for i in range(3)],Y); text("km/h",316,660,14,L,**N)
    text("LCD ELECTRONICS",150,662,9.5,GRY,150,"DIN Condensed",700)
    drums("drum","date",92,684,24,28,30,6,lambda i,x,y:'<rect x="0" y="%.1f" width="24" height="28" fill="#0a0a0a"/><text x="%.1f" y="%.1f" text-anchor="middle" font-family="DIN Condensed" font-weight="700" font-size="32" fill="@">%d</text>'%(y-14,x,y+11.5,i),"#d5d84a","#b98a4a")
    def gauge(y,ic,f0,f1,n,lit,source=None):
        poly(rr(382,y-15,32,30,4),cell); icon(ic,398,y,L,.85); x0,w=424,130; q=np.linspace(0,1,40); poly([(x0+w*t,y+f0(t)) for t in q]+[(x0+w*t,y+f1(t)) for t in q[::-1]],cell); s=[]
        for i in range(n): a,b=i/n+.007,(i+1)/n-.007-(.012 if i%4==3 else 0); s.append([(x0+w*a,y+f0(a)),(x0+w*b,y+f0(b)),(x0+w*b,y+f1(b)),(x0+w*a,y+f1(a))])
        if source: bars(source,[(i+.4)*100/n for i in range(n)],s,Y)
        else: [poly(p,Y) for p in s[:lit]]
        for i in range(4): a,b=.03+i*.245,.03+i*.245+.215; path("M%.1f %.1fL%.1f %.1f"%(x0+w*a,y+f0(a)-6,x0+w*b,y+f0(b)-6),R if (ic=="temp" and i==3) or (ic=="battery" and i==0) else L,3.6)
    sw=lambda t:9*max(0,1-t/.28)**2
    gauge(556,"oil",lambda t:-4-6*t+sw(t)*1.6,lambda t:12-5*t+sw(t)*.5,16,12); gauge(602,"battery",lambda t:-6,lambda t:9,16,13)
    gauge(648,"temp",lambda t:-3-6*t+sw(t)*1.3,lambda t:12-5*t+sw(t)*.4,16,8); gauge(696,"pump",lambda t:6-20*t,lambda t:13,16,0,"battery")

def orca():
    C=((.16,.55,.80),(.10,.62,1)); G=((.30,.72,.07),(.22,.95,.05)); YG=((.52,.80,.12),(.50,1,.10)); Y=((.86,.72,.03),(1,.78,.02)); R=((.75,.03,.09),(1,.03,.09)); PK=((.72,.10,.26),(.95,.09,.28)); W_=((.45,.50,.48),(.30,.36,.34)); gh=((.012,.022,.012),(.002,.008,.002)); K=((.012,.012,.008),K0)
    meta.update(halo=[.40,1,.20,.18]); X=lambda x:44+(x-335)*.385; V=lambda y:268+(y-237)*.62; q=lambda *p:(X(p[0]),V(p[1])); DG=lambda s,x,y,h,pit,ink:static(s,x,y,h,pit,ink,w=.62,t=.15,r=.02,g=.02)
    path("M86 176L40 300V606",((.10,.22,.04),(.05,.16,.02)),1.6)
    # revs: an arch of light to each side of every number
    sh=[]; at=[]
    for i in range(13):
        y=711-39.5*i; v=10+5*i; s=str(v); c=R if v==70 else Y if v==65 else YG; DG(s,X(605)-13.5,V(y)-9.3,18.6,14.4,(tuple(.13*a for a in c[0]),tuple(.05*a for a in c[1])))
        xf=815+65*i/12; r=bez((643,y),(715,y),(xf-.19*(768-y),y+.5*(768-y)),(xf,768)); 
        for m in(1,-1): sh.append(offset([(X(605+m*(p[0]-605)),V(p[1])) for p in r],2.7)); at.append(v)
        for k_,ch in enumerate(s):
            for j in ON[ch]: sh.append(digit(X(605)-13.5+k_*14.4,V(y)-9.3,18.6,w=.62,t=.15,r=.02,g=.02)["abcdefg".index(j)]); at.append((v,c))
    ats=[a[0] if isinstance(a,tuple) else a for a in at]; bars("seconds",ats,sh,lambda i:at[i][1] if isinstance(at[i],tuple) else (R if at[i]==70 else G),ghost=gh)
    # speed: a fan from the foot of the arch; the watch uses it for minutes
    sh=[]; at=[]; col=[]
    for i,v in enumerate((15,30,45,60,75,90,105,120,135,150,165,180,195,205,220)):
        y=722-40*i; p0=(1078.5+487,y); p1=(1078.5+392,y); p3=(890+i*1.5,768); r=bez(p0,p1,(p3[0]+.36*(p1[0]-p3[0]),768+.36*(y-768)*1.12),p3); sh.append(offset([(X(a),V(b)) for a,b in r],2.7)); at.append((i+1)*4); col.append(G)
        s=str(v)
        for k_,ch in enumerate(s):
            for j in ON[ch]: sh.append(digit(X(1078.5+592)-(len(s)-k_)*13.4,V(y)-9.3,18.6,w=.62,t=.15,r=.02,g=.02)["abcdefg".index(j)]); at.append((i+1)*4); col.append(YG)
    bars("minutes",at,sh,lambda i:col[i],ghost=gh)
    k=dict(w=.74,t=.17,r=.03,g=.02); gc=((.010,.020,.045),(.004,.010,.05)); digits("seconds",[digit(102+i*50,174,60,**k) for i in range(2)],C,ghost=gc); text("rpm x100",148,249,8.5,W_,70,"Avenir Next Condensed")
    digits("minutes",[digit(306+i*48,174,58,**k) for i in range(3)],C,ghost=gc); text("Km/h",478,192,17,W_,40,"Avenir Next Condensed"); 
    k=dict(w=.62,t=.15,r=.03,g=.02); digits("time",[digit(262+i*16.5,276,22,**k) for i in range(4)],YG,ghost=gh); digits("date",[digit(344+i*15.2,276,21,**k) for i in range(6)],YG,ghost=gh); text("PAR",294,264,7,W_,20,"Avenir Next Condensed"); text("TOT",390,264,7,W_,20,"Avenir Next Condensed")
    for x,ic,c in((210,"beam",G),(256,"arrows",YG)): poly(rect(x,174,40,32),(tuple(.06*a for a in c[0]),K0)); 
    when("night",rect(210,174,40,32),G); icon("beam",230,190,K,.95,"seg"); icon("beam",230,190,((.05,.10,.03),K0),.95); icon("arrows",276,190,((.05,.10,.03),K0),.95)
    # the car, doors shut
    put('<g transform="translate(290 372) scale(.92)"><path d="M-46 -17Q-48 0 -46 17L-22 21H40Q47 0 40 -21H-22Z" fill="@"/></g>',PK); path("M282 355H302V389H282Z",K); path("M262 359L280 361V383L262 385ZM322 357L306 361V383L322 387Z",K,1.3)
    for a,b in(((266,350),(276,338)),((290,349),(300,336)),((266,394),(276,406)),((290,395),(300,408))): line(*a,*b,PK,2.4)
    for i,ic in enumerate(("AC","MAX","window","temp","fog","car","belt","car")):
        x,y=70+(i%4)*45,624+(i//4)*38; poly(rect(x,y,41,34),Y); (text(ic,x+20.5,y+17,11,K,None,"Avenir Next Condensed",600) if ic in("AC","MAX") else icon(ic,x+20.5,y+17,K,.85))
    text("SEIKO",160,712,9,W_,62,"Avenir Next",600)
    for n,(l,s,lit) in enumerate((("Lt",None,0),("Kg/cm²","004",5),("°C","096",5),("V","012",7))):
        y=622+n*27; t=[]
        for i in range(7): a=288+i*21; h0,h1=19-i*2.5,19-i*2.5-2.1; t.append([(a,y+19-h0),(a+18,y+19-h1),(a+18,y+19),(a,y+19)])
        if s is None: bars("battery",[92,78,64,50,36,22,4],t,YG,ghost=gh); digits("battery",[digit(490+i*15,y+1,18,**k) for i in range(3)],YG,ghost=gh)
        else: [poly(p,YG if i>=7-lit else gh) for i,p in enumerate(t)]; DG(s,490,y+1,18,15,YG)
        text(l,468,y+7,8.5,W_,None,"Avenir Next Condensed",500)

def tundra():
    GN=((.30,.62,.10),(.42,.78,.10)); YL=((.62,.72,.08),(.80,.95,.08)); WH=((.80,.84,.62),(1,1,.62)); GL=((.028,.085,.035),(.030,.110,.030)); RD=((.62,.17,.11),(1,.26,.16)); RP=((.075,.011,.008),(.16,.012,.008)); AM=((.80,.56,.12),(1,.66,.10)); BP=((.070,.030,.012),(.17,.060,.014))
    meta.update(halo=[1,1,.62,.22]); T=lambda s,x,y,h,c=YL,w=None,**k:text(s,x,y,h,c,w,"DIN Condensed",700,**k)
    x0,y0,x1,y1=82,164,552,398; X=lambda s:x0+(x1-x0)*s/300; V=lambda r:y1-(y1-y0)*(r-2)/6
    poly(rect(x0-4,y0-2,x1-x0+8,y1-y0+4),((.007,.016,.010),(.004,.020,.007)))
    for i in range(21): line(X(i*15),y0,X(i*15),y1,GL,1.3)
    for r in range(2,9): line(x0,V(r),x1,V(r),GL,1.3); T(str(r),66,V(r),11)
    for i in range(11): T(str(i*30),X(i*30),147,13)
    for i in range(8): T(str(15+i*30),X(15+i*30),415,13)
    gears=[(4,9),(12,50),(22,108),(38,168),(56,230)]
    for a,b in gears:
        n=int(math.hypot(X(b)-X(a),V(7.7)-V(2.2))/7.2)
        for j in range(n+1): put('<circle cx="%.1f" cy="%.1f" r="1.9" fill="@"/>'%(X(a+(b-a)*j/n),V(2.2+5.5*j/n)),GN)
    a,b=(X(70),V(2.2)),(X(296),V(7.6)); L=math.hypot(b[0]-a[0],b[1]-a[1]); d=((b[0]-a[0])/L,(b[1]-a[1])/L); s=[]
    for j in range(60): p0,p1=[(a[0]+(b[0]-a[0])*(j+e)/60,a[1]+(b[1]-a[1])*(j+e)/60) for e in(.04,.96)]; s.append([(p0[0]-d[1]*3.4,p0[1]+d[0]*3.4),(p1[0]-d[1]*3.4,p1[1]+d[0]*3.4),(p1[0]+d[1]*3.4,p1[1]-d[0]*3.4),(p0[0]+d[1]*3.4,p0[1]-d[0]*3.4)])
    bars("seconds",range(1,61),s,WH,ghost=((.06,.12,.04),(.05,.14,.025)))
    poly(rect(408,310,134,74),RP); k=dict(w=.60,t=.13,r=.05,sl=.06); gr=((.10,.018,.012),(.20,.018,.012)); digits("seconds",[digit(424+i*37,322,50,**k) for i in range(3)],RD,ghost=gr); T("Km/h",388,376,11)
    # clock plate
    T("Time",60,448,15,at="start"); poly(rect(58,462,210,76),BP); ga=((.095,.046,.016),(.21,.080,.016)); digits("time",[digit(x,477,46,**k) for x in(80,119,176,215)],AM,ghost=ga); poly(rect(161,515,7,7),AM)
    T("RPM",60,562,15,at="start"); poly(rect(58,576,210,64),RP); digits("revs",[digit(92+i*37,587,42,**k) for i in range(4)],RD,ghost=gr)
    for i,(ic,c,p) in enumerate((("beam",((.10,.30,.08),(.10,.42,.06)),"night"),("window",((.42,.18,.02),(.6,.22,.02)),None),("battery",((.55,.05,.03),(.8,.05,.03)),"low"),("hazard",((.55,.05,.03),(.8,.05,.03)),None))):
        x=58+i*53.5; q=rect(x,656,49.5,44); poly(q,(tuple(.10*v+.006 for v in c[0]),tuple(.05*v for v in c[1]))); icon(ic,x+24.7,678,((.10,.09,.07),(.03,.025,.02)),1.05)
        if p: when(p,q,c); icon(ic,x+24.7,678,((.80,.76,.62),(1,.92,.72)),1.05,"seg")
    # five backlit columns; "Amp" follows the watch battery
    px,pw,py,pb=296,50.6,474,690
    for i in range(6): line(px+i*pw,436,px+i*pw,724,GN,2)
    band=[(.42,.62),(.42,.62),(.42,.62),(.02,.98),(.20,.62)]; lv=[.50,.53,.47,None,.38]
    for i,(n,ic) in enumerate((("Temp Co","temp"),("Temp Oil","oil"),("Press Oil","oil"),("Amp","battery"),("Int temp","car"))):
        x=px+i*pw; T(n,x+pw/2,453,10.5,YL,min(42,len(n)*5.4)); f0,f1=band[i]; poly(rect(x+1.6,py+(pb-py)*f0,pw-3.2,(pb-py)*(f1-f0)),((.20,.46,.085),(.25,.62,.07)))
        for j in range(25): line(x+2,py+j*(pb-py)/24,x+pw-2,py+j*(pb-py)/24,((.085,.20,.045),(.10,.27,.035)),2.1)
        icon(ic,x+pw/2,708,YL,.72)
        if lv[i]: poly(rect(x+2,py+(pb-py)*lv[i]-4,pw-4,8),WH)
    bars("battery",[i*5 for i in range(21)],[rect(px+3*pw+2,pb-10-(pb-py-16)*i/20,pw-4,8) for i in range(21)],WH,pick=True)

def incas():
    R=((.80,.030,.040),(1,.028,.040)); YG=((.56,.72,.14),(.66,.90,.13)); W_=((.50,.50,.52),(.36,.36,.38)); gh=((.022,.008,.008),(.012,.0012,.0014)); GY=((.13,.125,.15),(.075,.07,.09)); K=(K0,K0)
    meta.update(halo=[1,.10,.12,.28]); cx,cy,Q=128,566,352; P=lambda v,r:(cx+Q*r*math.cos(math.radians(90*v/7)),cy-Q*r*math.sin(math.radians(90*v/7)))
    for i in range(29):
        v=i/4
        if i%4==0: path("M%.1f %.1fL%.1f %.1f"%(*P(v,.875),*P(v,.985)),R if v>=6 else YG,6.4); text(str(i//4),*P(v,1.075),29,YG,font="DIN Alternate",wt=700)
        elif i%2==0: path("M%.1f %.1fL%.1f %.1f"%(*P(v,.915),*P(v,.985)),R if v>6 else YG,4.6)
    path("M%.1f %.1fH%.1f"%(cx-4,cy+10,cx+Q),((.40,.36,.24),(.46,.40,.24)),4)
    # the red wedge is drawn as horizontal lines, as on the car
    S=[P(v,.845) for v in np.linspace(-.5,7.5,60)]; poly([(cx,cy)]+S,R,"seg")
    for i in range(70): line(cx-60,cy-4-i*5,cx+Q,cy-4-i*5,(tuple(.45*c for c in R[0]),tuple(.40*c for c in R[1])),1.5,"seg")
    fields.append(dict(kind="wedge",source="seconds",shapes=[u([(cx,cy)])],radius=round(Q*.845/W,5),zero=90.0,turn=round(-90/70,5),spread=11.4,halo=True))
    for i,c in enumerate("PRNDD"): text(c,66,232+i*46,27,YG if c!="D" or i==3 else (tuple(.25*a for a in YG[0]),tuple(.2*a for a in YG[1])),font="DIN Alternate",wt=700)
    k=dict(w=.56,t=.105,r=.02,g=.03,sl=.10); digits("seconds",[digit(62+i*47,598,60,**k) for i in range(3)],R,pad=True,ghost=gh); text("Km/h",128,677,16,W_,44,"DIN Alternate",500)
    digits("revs",[digit(364+i*47,598,60,**k) for i in range(4)],R,ghost=gh); text("GIRI",452,677,16,W_,38,"DIN Alternate",500)
    k=dict(w=.55,t=.13,r=.02,g=.03,sl=.10); digits("date",[digit(222+i*20,600,24,**k) for i in range(6)],R,ghost=gh); digits("time",[digit(x,634,24,**k) for x in(222,242,268,288)],R,ghost=gh); [poly(rect(263,y,3,3),R) for y in(641,650)]; text("TIME",325,647,10,W_,26,"DIN Alternate",500)
    for x,ic,s in((186,"pump","battery"),(286,"temp",None),(386,"battery",None)):
        icon(ic,x,713,W_,.85); t=[rect(x+20+i*6.2,701,4.8,11) for i in range(10)]; poly([(x+20,724),(x+82,713.5),(x+82,724)],GY)
        if s: bars(s,[i*10+4 for i in range(10)],t,R,ghost=gh)
        else: [poly(p,R if i<5 else gh) for i,p in enumerate(t)]

def vector():
    A=((.80,.27,.016),(1,.335,.018)); B=((.92,.40,.02),(1,.42,.022)); K=((.03,.012,.002),(.02,.006,0))
    meta.update(halo=[1,.55,.10,.16]); T=lambda s,x,y,h,c=A,w=None,at="middle",layer="print":text(s,x,y,h,c,w,"Andale Mono",400,at,layer=layer)
    path("M34 158H566",A,2.4); path("M94 158V632M530 158V632M34 632H566",A,2)
    glyph=lambda fs,dy:(lambda i,x,y:'<text x="%.1f" y="%.1f" text-anchor="middle" font-family="Andale Mono" font-size="%.1f" fill="@">%d</text>'%(x,y+dy,fs,i))
    col=("#f6a03a","#ff9d35"); drums("odo","date",82,126,14,22,14,6,glyph(24,8),*col); T("MILES",213,137,16.5,A,70)
    for i,c in enumerate("PRND21"):
        y=198+i*76
        if c=="D": poly(rect(36,y-37,57,74),B)
        T(c,64,y,33,K if c=="D" else A)
    for x,n,v,m in((176,"PSI",(300,240,180,120,60,0),.31),(266,"DEG F",(250,220,190,160,130,100),.56),(356,"VOLTS",(15,14,13,12,11,10),None)):
        T(n,x-14,184,15,A,14*len(n)*.78); path("M%d 216H%dV526H%d"%(x-8,x,x-8),A,2.2)
        for i,q in enumerate(v): y=216+i*62; line(x-8,y,x,y,A,2.2); T(str(q),x-13,y,15,A,12*len(str(q)),"end")
        car=lambda y,x=x:[(x+4,y),(x+15,y-9),(x+21,y-9),(x+11,y),(x+21,y+9),(x+15,y+9)]
        if m is None: bars("battery",[i*2.5 for i in range(41)],[car(526-310*i/40) for i in range(41)],B,pick=True)
        else: poly(car(526-310*m),B)
    for x,a,b in((162,"TRANS","PRES"),(252,"TRANS","TEMP")): T(a,x,562,14.5,A,56); T(b,x,586,14.5,A,45)
    # rev tape: scrolls behind a fixed box
    ax,by,U=416,446,9.4; T("RPM X100",466,184,15,A,92); line(ax,206,ax,622,A,2.2)
    s="".join('<path d="M0 %.1fH%d" stroke="@" stroke-width="2.2"/>'%((95-v)*U,18 if v%10==0 else 10)+('<text x="28" y="%.1f" font-family="Andale Mono" font-size="25" fill="@">%d</text>'%((95-v)*U+8.7,v) if v%10==0 else "") for v in range(0,95,5))
    strips.append(("tape",90,100*U,s,*col)); fields.append(dict(kind="strip",source="seconds",image="tape",x=round(ax/W,5),anchor=round(by/W,5),size=[round(90/W,5),round(100*U/W,5)],origin=round(95*U/W,5),unit=round(-U/W,5),clip=[u(rect(ax,206,110,by-26-206)),u(rect(ax,by+26,110,622-by-26))]))
    path("M%d %dL%d %dH522V%dH%dZ"%(ax+1,by,ax+22,by-23,by+23,ax+22),A,2.4); T("00",504,by+7,15,A,24)
    drums("big","seconds",444,by-19,23,38,23,2,glyph(42,14.5),*col)
    icon("belt",548,196,A,1); icon("oil",548,240,A,.9,w=2.2)
    for i,(n,x,w) in enumerate((("MAIN",34,118),("PERFORMANCE",152,148),("PERFORMANCE",300,148),("CHASSIS",448,118))): poly([(x+20,634),(x+20,662),(x-1,662)],B); T(n,x+27,650,13.5,A,8.9*len(n),"start"); T(str(i+1),x+6 if i else x+5,641,11)
    path("M34 663H566",A,2)

CARS=dict(audi=audi,z31=z31,monza=monza,orca=orca,tundra=tundra,incas=incas,vector=vector)
def shot(body,w,h,f,z=Z):
    open("_g.html","w").write('<meta charset=utf-8><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %.2f %.2f">%s</svg>'%(round(w*z),round(h*z),w,h,body))
    subprocess.run([CH,"--headless=new","--disable-gpu","--hide-scrollbars","--default-background-color=00000000","--window-size=%d,%d"%(max(round(w*z),500),round(h*z)),"--virtual-time-budget=1500","--screenshot="+os.path.abspath("_g.png"),"file://"+os.path.abspath("_g.html")],stderr=subprocess.DEVNULL,timeout=120)
    im=Image.open("_g.png").convert("RGBA").crop((0,0,round(w*z),round(h*z))); os.remove("_g.html"); os.remove("_g.png"); return im
def bleed(im):          # carry colour out under the soft edges, so they do not turn dark
    a=im.getchannel("A"); solid=a.point(lambda v:255*(v>250)); c=Image.new("RGB",im.size); c.paste(im.convert("RGB"),(0,0),solid)
    for _ in range(3): g=c.filter(ImageFilter.MaxFilter(5)); g.paste(c,(0,0),solid); c=g
    c.putalpha(a); return c
if __name__=="__main__":
    for car in sys.argv[1:]:
        reset(); CARS[car]()
        for l,(n0,n1) in(("print",("print","pglow")),("seg",("seg","sglow"))):
            for k,n in enumerate((n0,n1)): bleed(shot("".join(s.replace("@",hexa(ink[k])) for s,ink in layers[l]),W,H,n)).save("dg_%s_%s.png"%(car,n))
        json.dump(windows,open("dg_%s_win.json"%car,"w")); json.dump(dict(halo=meta["halo"],fields=fields),open(RES+car+".json","w"),separators=(",",":"))
        for name,w,h,s,day,night in strips:
            for m,c in(("day",day),("night",night)): shot(s.replace("@",c),w,h,name,2.4).save(RES+"%s_%s_%s.png"%(car,m,name),optimize=True)
        print(car,len(fields),"fields",os.path.getsize(RES+car+".json")//1024,"KB")

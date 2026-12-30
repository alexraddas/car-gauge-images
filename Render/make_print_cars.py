"""Draws the dial artwork for one car: print_<car>.png (ink colour + alpha) and glow_<car>.png (night bulb falloff).
python make_print_cars.py <car>"""
import sys,math,os,subprocess
import numpy as np
from PIL import Image,ImageFilter
from cars import CARS,PLATE
CAR=sys.argv[1]; C=CARS[CAR]; PX=1400
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W,H=round(PLATE[0]*PX),round(PLATE[1]*PX); out=[]
def lin(*c): return "#"+"".join("%02x"%round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in c)
def ang(v): return __import__("cars").needle_angle(CAR,v) if CAR in __import__("cars").DIALS else C["a0"]+C["step"]*v
def P(r,a): a=math.radians(a); return r*math.sin(a),-r*math.cos(a)
def poly(pts,fill): out.append('<polygon points="%s" fill="%s"/>'%(" ".join("%.5f,%.5f"%p for p in pts),fill))
def tick(a,r0,r1,w,fill):
    t=math.radians(a); u=(math.sin(t),-math.cos(t)); n=(-u[1],u[0])
    poly([(u[0]*r+n[0]*s*w/2,u[1]*r+n[1]*s*w/2) for r,s in((r0,-1),(r1,-1),(r1,1),(r0,1))],fill)
def arcd(r,a,b,move=True):
    p,q=P(r,a),P(r,b); return "%s%.5f %.5f A%.5f %.5f 0 %d %d %.5f %.5f"%("M" if move else "L",*p,r,r,abs(b-a)>180,b>a,*q)
def path(d,stroke=None,w=0,fill="none",extra=""): out.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%.5f" %s/>'%(d,fill,stroke or "none",w,extra))
def band(r0,r1,a,b,fill): path(arcd(r0,a,b)+arcd(r1,b,a,False)+"Z",fill=fill)
def line(x0,y0,x1,y1,c,w): path("M%.5f %.5fL%.5f %.5f"%(x0,y0,x1,y1),c,w)

# --- squared-off stroke lettering (VW/Motometer and Veglia style)
def rp(pts,r,closed=False):
    n=len(pts); d=""
    rng=range(n) if closed else range(1,n-1)
    def cut(i):
        a,b,c=pts[i-1][:2],pts[i][:2],pts[(i+1)%n][:2]; rr=r*(pts[i][2] if len(pts[i])>2 else 1)
        def tow(p,q):
            l=math.dist(p,q); m=min(rr,l*.5)/l; return p[0]+(q[0]-p[0])*m,p[1]+(q[1]-p[1])*m
        return tow(b,a),b,tow(b,c)
    if not closed: d="M%.5f %.5f"%pts[0][:2]
    for k,i in enumerate(rng):
        s,b,e=cut(i); d+=("M" if closed and k==0 else "L")+"%.5f %.5f"%s+"C%.5f %.5f %.5f %.5f %.5f %.5f"%(s[0]+(b[0]-s[0])*.62,s[1]+(b[1]-s[1])*.62,e[0]+(b[0]-e[0])*.62,e[1]+(b[1]-e[1])*.62,*e)
    return d+("Z" if closed else "L%.5f %.5f"%pts[-1][:2])
def glyph(ch,w,h,r,style):
    """centre-line path(s) in a w x h box"""
    m=h*.5; S=[]
    L=lambda *p:S.append(rp(list(p),r)); R=lambda *p:S.append(rp(list(p),r,True)); X=lambda *p:S.append("M"+"L".join("%.5f %.5f"%q for q in p))
    if ch in"0O": R((0,0),(w,0),(w,h),(0,h))
    elif ch=="1": X((0,0),(0,h)) if style=="veglia" else X((0,h*.26),(w*.55,0),(w,0),(w,h)) if style=="bold" else X((0,h*.22),(w,0),(w,h))
    elif ch=="2": L((0,h*.24),(0,0),(w,0),(w,m),(0,m),(0,h),(w,h))
    elif ch=="3": L((0,h*.2) if style=="bold" else (0,0),*(([(0,0)]) if style=="bold" else []),(w,0),(w,h),(0,h),*([(0,h*.8)] if style=="bold" else [])); X((w*.28,m),(w*.96,m))
    elif ch=="4":
        if style=="veglia": X((w*.30,0),(0,h*.68),(w,h*.68)); X((w*.74,h*.38),(w*.74,h))
        else: X((w*.74,h),(w*.74,0),(w*.62,0),(0,h*.70),(w,h*.70))
    elif ch=="5": S.append(rp([(w*.95,0),(w*.03,0,0),(0,h*.43,0),(w,h*.43),(w,h),(0,h)]+([(0,h*.76)] if style=="bold" else []),r))
    elif ch=="6": L((w,h*.2),(w,0),(0,0),(0,h),(w,h),(w,h*.43),(0,h*.43))
    elif ch=="7": X((0,0),(w,0),(w,h*.08),(w*.36,h))
    elif ch=="8": q=w*.05; S.append(rp([(q,0),(w-q,0),(w-q,h*.47),(q,h*.47)],min(r,h*.22),True)); S.append(rp([(0,h*.47),(w,h*.47),(w,h),(0,h)],min(r,h*.24),True))
    elif ch=="9": L((0,h*.8),(0,h),(w,h),(w,0),(0,0),(0,h*.57),(w,h*.57))
    elif ch=="R": L((0,h),(0,0),(w,0),(w,h*.54),(0,h*.54)); X((w*.52,h*.54),(w,h))
    elif ch=="P": L((0,h),(0,0),(w,0),(w,h*.56),(0,h*.56))
    elif ch=="M": X((0,h),(0,0),(w*.5,h*.62),(w,0),(w,h))
    elif ch=="D": S.append("M0 0L%.5f 0Q%.5f 0 %.5f %.5fL%.5f %.5fQ%.5f %.5f %.5f %.5fL0 %.5fZ"%(w-r,w,w,r,w,h-r,w,h,w-r,h,h))
    elif ch=="V": X((0,0),(w*.5,h),(w,0))
    elif ch=="x": X((0,h*.32),(w,h)); X((0,h),(w,h*.32))
    elif ch=="/": X((0,h*1.04),(w,-h*.04))
    elif ch=="i": X((0,h*.32),(0,h)); X((0,-h*.02),(0,h*.1))
    elif ch=="r": L((0,h),(0,h*.32),(w,h*.32))
    elif ch=="n": L((0,h),(0,h*.32),(w,h*.32),(w,h))
    elif ch=="m": L((0,h),(0,h*.32),(w,h*.32),(w,h)); X((w*.5,h*.32),(w*.5,h))
    return S
ASPECT={"1":.30,"i":.0,"/":.45,"x":.62,"M":1.12,"m":1.35,"n":.80,"r":.55,"V":1.1," ":.35}
def text(s,cx,cy,w,h,sv,sh,col,style="veglia",rnd=.32,gap=.24,one=None):
    """fits s into a w x h box centred on cx,cy; sv/sh = vertical/horizontal stroke widths"""
    ih=h-sh; q=sh/sv; asp=dict(ASPECT)
    if one is not None: asp["1"]=one
    ws=[asp.get(c,1.) for c in s]; n=len(s); g=gap
    tot=sum(ws)+g*(n-1); u=(w-sv*n)/tot          # digit width so that everything fits exactly
    x=cx-w/2
    for c,a in zip(s,ws):
        gw=a*u
        if c!=" ":
            out.append('<g transform="translate(%.5f %.5f) scale(%.5f 1)">'%(x+sv/2,cy-ih/2,1/q))
            for d in glyph(c,gw*q,ih,ih*rnd,style): path(d,col,sh,extra='stroke-linejoin="miter"')
            out.append("</g>")
        x+=gw+sv+g*u
def vdo(cx,cy,w,h,col):
    """VDO maker's mark: three solid letters of exactly the same height"""
    u=h/100; W=w/u; k=W/420; x0=-W/2
    P=lambda pts:"M"+"L".join("%.2f %.2f"%(x0+x*k,y) for x,y in pts)+"Z"
    def rr(x,y,X,Y,rl,rr_):     # box from x,y to X,Y with left and right corner radii
        x,X=x0+x*k,x0+X*k
        return "M%.2f %.2fH%.2fQ%.2f %.2f %.2f %.2fV%.2fQ%.2f %.2f %.2f %.2fH%.2fQ%.2f %.2f %.2f %.2fV%.2fQ%.2f %.2f %.2f %.2fZ"%(x+rl,y,X-rr_,X,y,X,y+rr_,Y-rr_,X,Y,X-rr_,Y,x+rl,x,Y,x,Y-rl,y+rl,x,y,x+rl,y)
    d=P([(0,0),(41,0),(66,62),(92,0),(130,0),(84,100),(46,100)])
    d+=rr(138,0,270,100,2,36)+rr(174,27,236,73,1,14)+rr(278,0,420,100,40,40)+rr(314,27,384,73,18,18)
    out.append('<path transform="translate(%.5f %.5f) scale(%.6f)" fill-rule="evenodd" fill="%s" d="%s"/>'%(cx,cy-h/2,u,col,d))
def helv(s,cx,cy,h,w,col,fam="Helvetica Neue",wt=700,stretch="condensed",cap=.714,sp=0,edge=None):
    fit=' textLength="%.5f" lengthAdjust="%s"'%(w,"spacing" if sp else "spacingAndGlyphs") if w else ""   # sp=1 keeps the letter shapes and only spreads them
    # drawn at 100x and scaled down: browsers lay out tiny font sizes badly
    out.append('<g transform="translate(%.5f %.5f) scale(.01)"><text text-anchor="middle" font-family="%s" font-weight="%d" font-stretch="%s" font-size="%.4f" fill="%s"%s%s>%s</text></g>'%(cx,cy+h/2,fam,wt,stretch,100*h/cap,col,' stroke="%s" stroke-width="%.3f" stroke-linejoin="round"'%(edge[0],100*edge[1]) if edge else "",fit.replace("%.5f"%w if w else "","%.3f"%(100*w) if w else ""),s))

if CAR=="starter":                        # copy this block too: a plain 0 to 8 scale
    WH,RED=lin(.80,.80,.76),lin(.86,.06,.012)
    band(1.000,1.050,ang(7),ang(8),RED)                                     # red zone
    for i in range(9): tick(ang(i),.915,1.082,.045,WH)                      # a bar at every number
    for i in range(8): tick(ang(i+.5),.960,1.082,.018,WH)                   # a thin one halfway
    for i in range(9): x,y=P(.800,ang(i)); helv(str(i),x,y,.140,None,WH)    # numbers
    helv("x1000 rpm",0,.420,.070,.42,WH)
elif CAR=="e30":
    WH,RED=lin(.80,.82,.77),lin(.84,.062,.012)
    band(.968,1.090,ang(7),ang(8),RED)
    for v in(7.07,7.17,7.27,7.37): tick(ang(v),.966,1.092,.007,"#0a0a0a")
    for i in range(9): tick(ang(i),.915,1.082,.049,WH)
    for i in range(8): tick(ang(i+.5),.915,1.078,.0195,WH)
    for i,r in enumerate((.838,.842,.822,.808,.811,.810,.826,.846,.847)): x,y=P(r,ang(i)); helv(str(i),x,y,.142,None,WH)
    helv("1/min",0,-.459,.078,.205,WH); helv("x1000",0,-.357,.078,.238,WH)
    vdo(.0,.450,.190,.046,WH)
    for a,w in((-47,.043),(-13.5,.040),(45,.045),(-32.5,.018),(1,.018),(18,.019),(30.2,.019),(38.4,.019)):    # oil temperature: marks point at the pivot (0,.34) and end on the dial's own circle
        t=math.radians(a); sx,sy=math.sin(t),math.cos(t); on=lambda R:-.34*sy+math.sqrt(R*R-(.34*sx)**2); r0,r1=on(.848),on(.978); line(r0*sx,.34+r0*sy,r1*sx,.34+r1*sy,WH,w)
    helv("120",-.382,.683,.072,.120,WH); helv("210",-.103,.776,.072,.120,WH); helv("300",.360,.668,.072,.126,WH)
    helv("°F",.000,.612,.050,None,WH)
    # oil can
    out.append('<g transform="translate(.006 .695)">')
    path("M-.034 -.004L.022 -.004L.056 -.020L.060 -.013L.026 .020L-.034 .020Z",fill=WH); path("M-.006 -.004L-.006 -.015M-.017 -.016L.005 -.016",WH,.006)
    path("M-.034 .001L-.050 -.008Q-.058 -.012 -.055 -.003L-.034 .012",WH,.005); out.append('<circle cx=".067" cy="-.002" r=".005" fill="%s"/></g>'%WH)
elif CAR=="mk2":
    WH,OR=lin(.78,.78,.73),lin(.90,.170,.035)
    out.append('<defs><pattern id="ck" width=".0145" height=".0145" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width=".0145" height=".0145" fill="%s"/><rect width=".0066" height=".0066" x=".004" y=".004" fill="#100804"/></pattern></defs>'%OR)
    band(.958,1.048,ang(6.8),ang(7.2),"url(#ck)"); band(.958,1.048,ang(7.2),ang(8),OR)
    for i in range(41):
        v=i/5
        if i%5==0: tick(ang(v),.952,1.052,.068,WH)
        else: tick(ang(v),.958,1.050,.0185,WH)
    wd={1:.066}
    for i in range(1,9): x,y=P(.850,ang(i)); text(str(i),x,y,wd.get(i,.146),.133,.040,.0285,WH,"bold",.30,one=1)
    text("1/min x1000",0,-.425,.770,.088,.0135,.0125,WH,"thin",.36,.34)
    helv("MOTOMETER",0,-.640,.030,.205,WH,"Futura",500,"normal",.75); line(-.1025,-.612,-.004,-.612,WH,.005); line(.004,-.612,.1025,-.612,WH,.005)
    # petrol pump
    out.append('<g transform="translate(-.008 .452)">'); path("M-.050 .080L-.050 -.066Q-.050 -.080 -.036 -.080L.018 -.080Q.032 -.080 .032 -.066L.032 .080Z",WH,.008); path("M-.050 -.010L.032 -.010L.032 .080L-.050 .080Z",fill=WH); path("M-.064 .082L.046 .082",WH,.010)
    path("M.034 -.002L.046 -.002Q.054 -.002 .054 .010L.054 .050Q.054 .064 .066 .064Q.078 .064 .078 .050L.078 -.026L.056 -.056",WH,.008); out.append("</g>")
    # fuel gauge: marks fan out from the pivot, which is behind the pump symbol
    def f(a,r0,r1,w,c): t=math.radians(a); line(r0*math.sin(t),.44+r0*math.cos(t),r1*math.sin(t),.44+r1*math.cos(t),c,w)
    q=[]
    for a,r in((-31.5,.358),(-23,.342),(-23,.496),(-31.5,.514)): t=math.radians(a); q.append((r*math.sin(t),.44+r*math.cos(t)))
    poly(q,OR); f(-31.5,.355,.518,.013,WH); f(-23,.340,.498,.013,WH); f(31.5,.355,.518,.015,WH); f(0,.295,.435,.015,WH); f(-15,.372,.447,.013,WH); f(15,.372,.447,.013,WH)
    for a in(-39,-19,19,39): t=math.radians(a); out.append('<circle cx="%.4f" cy="%.4f" r=".0065" fill="%s"/>'%(.215*math.sin(t),.44+.215*math.cos(t)*.93,WH))
elif CAR=="delta":
    YE,RD,GR=lin(.86,.455,.018),lin(.90,.105,.030),lin(.42,.43,.43)
    a=[90-math.degrees(math.asin(.092/r)) for r in(.930,1.130)]; b=[360+math.degrees(math.asin(.062/r)) for r in(.930,1.130)]
    path(arcd(.930,a[0],b[0])+arcd(1.130,b[1],a[1],False)+"Z",GR,.0055)
    for i in range(37):
        v=i*.25; deg=ang(v); c=RD if v>6.3 else lin(.55,.56,.54) if v==6.25 else YE
        if i%12==0: tick(deg,.969,1.095,.050,c)
        elif i%4==0: tick(deg,.961,1.024,.060,c)
        else: tick(deg,.969,1.009,.040,c)
    for s,e in((94.6,175.4),(184.6,265.4),(274.6,355.6)): path(arcd(1.1045,s,e),YE,.0075)
    for r in(.585,.609): 
        for s,e in((93.6,176.4),(183.6,266.4),(273.6,356.4)): path(arcd(r,s,e),YE,.0075)
    line(-.648,0,0,0,YE,.0125); line(0,0,.700,0,YE,.0125); line(0,-.680,0,-.428,YE,.0125); line(0,-.288,0,.684,YE,.0125)
    for n,v in(("0",0),("30",3),("60",6),("90",9)): x,y=P(.766,ang(v)); text(n,x,y,.209 if len(n)>1 else .100,.133,.0205,.0195,YE,"veglia",.30,.22)
    for n in(10,20,40,50,70,80): x,y=P(.797,ang(n/10)); text(str(n),x,y,.118 if n==10 else .165,.105,.0165,.0157,YE,"veglia",.30,.22,one=0)
    text("RPM x 100",.812,-.243,.545,.094,.0160,.0150,YE,"veglia",.30,.26,one=0)
    helv("VEGLIA",0,-.376,.058,.300,YE,"Avenir Next",600,"normal",.708); helv("BORLETTI",0,-.321,.033,.285,YE,"Avenir Next",600,"normal",.708)
elif CAR=="p911":
    WH,OR=lin(.78,.80,.79),lin(.92,.115,.012)
    band(.674,.905,ang(6.3),ang(7)+1.7,OR)
    for i in range(1,36):
        v=i/5
        if i%5==0: tick(ang(v),.892,1.096,.045,WH)
        elif i==1: tick(ang(v),.892,1.096,.036,WH)
        else: tick(ang(v),.949,1.098,.0225,WH)
    for n,(x,y) in enumerate(((-.803,.028),(-.619,-.432),(-.256,-.732),(.256,-.732),(.621,-.450),(.798,-.010),(.672,.468)),1):
        for e in ((("#080808",.030),None) if n==7 else (None,)): helv(str(n),x,y,.152,None if n==1 else .148,WH if e is None else "#080808",stretch="normal",edge=e)
    # main beam symbol
    path("M.018 -.655L.050 -.655Q.112 -.655 .112 -.604Q.112 -.553 .050 -.553L.018 -.553Q.030 -.604 .018 -.655Z",WH,.0095)
    for k in range(5): line(-.070,-.648+k*.022,-.002+(.006 if 0<k<4 else 0),-.648+k*.022,WH,.0095)
    helv("1/min",0,.831,.069,.318,WH,wt=500,stretch="normal"); helv("×1000",0,.936,.067,.302,WH,wt=500,stretch="normal")
    helv("VDO",0,1.036,.034,.160,WH,wt=600,stretch="normal")
elif CAR=="f40":
    WH,RD=lin(.78,.78,.74),lin(.90,.085,.018); LM=lin(.030,.020,.034)
    for i in range(41):
        v=i/4; c=RD if v>=7.75 else WH
        if i%4==0: tick(ang(v),.907,1.097,.030,c)
        elif i%2==0: tick(ang(v),.912,1.094,.0215,c)
        else: tick(ang(v),.940,1.087,.0150,c)
    for n,r in enumerate((.842,.822,.796,.798,.814,.816,.814,.798,.794,.812,.786)):
        x,y=P(r,ang(n)); helv(str(n*10),x,y,.140,None if n==0 else .174 if n<10 else .240,WH)
    # small horse, traced from the photo (coordinates are photo pixels)
    out.append('<g transform="translate(-.004 -.585) scale(.000379) translate(-620 -480)">')
    path("M572 150L590 172Q628 182 640 226Q656 300 652 350Q646 400 632 426Q660 452 700 464Q742 474 766 508Q782 528 786 540Q808 500 806 456Q802 420 776 396Q772 368 794 356Q832 372 846 420Q852 480 834 530Q822 570 798 592Q784 594 776 584Q776 620 760 650Q768 680 752 712Q744 736 730 754L706 800L716 822L680 818L676 796L704 744Q714 722 712 702Q690 708 664 690L640 672L606 706L600 726L562 700L574 678L598 680L632 640Q622 596 598 566Q560 556 520 520L486 506L462 540L474 566L452 590L432 556L444 540L450 500L424 492L416 520L388 504L396 470L450 462Q458 450 448 440L420 424L416 440L384 420L392 384L420 390L462 410Q490 408 506 392Q526 360 540 316Q546 290 532 276L506 268L488 274L474 256L496 226Q520 184 556 172Z",fill=WH)
    out.append("</g>")
    helv("ELECTRONIC",0,.376,.060,.350,WH,wt=500); helv("x 100",-.527,.488,.048,.148,WH)
    out.append('<g transform="translate(-.449 .648)">'); path("M-.086 -.044L.086 -.044L.086 .060L-.086 .060Z",WH,.011); path("M-.066 -.046L-.066 -.062L-.034 -.062L-.034 -.046M.034 -.046L.034 -.062L.066 -.062L.066 -.046",WH,.010); path("M-.062 .006L-.030 .006M.030 .006L.062 .006M.046 -.010L.046 .022",WH,.010); out.append("</g>")
    helv("VEGLIA",0,.628,.062,.274,WH,"Avenir Next",600,"normal",.708); helv("BORLETTI",0,.684,.035,.258,WH,"Avenir Next",600,"normal",.708)
    out.append('<g transform="translate(.462 .612) rotate(40)">'); path("M-.020 -.085Q0 -.112 .020 -.085L.020 .085L-.020 .085Z",WH,.010); path("M.046 -.050L.046 -.012M.046 .014L.046 .052M.046 .072L.046 .088",WH,.012); out.append("</g>")
    for x in(-.460,.460): out.append('<circle cx="%.3f" cy=".858" r=".072" fill="%s"/>'%(x,LM))
    poly([(-.180,.880),(.180,.880),(.192,1.030),(-.192,1.030)],LM); helv("BRAKE",0,.955,.088,.290,lin(.34,.32,.35))
elif CAR=="r32":
    WH,RD=lin(.80,.80,.77),lin(.84,.070,.022)
    for i in range(38):
        v=i/5
        if i%5: tick(ang(v),.981,1.059,.0115,WH)
    for n in range(11): tick(ang(n),.927,1.061,.056,RD if n>=8 else WH)
    for v in(7.52,7.605,7.69,7.775,7.86): tick(ang(v),.982,1.055,.0185,RD)
    band(.988,1.052,ang(8)+2.05,ang(9)-2.05,RD); band(.988,1.052,ang(9)+2.05,ang(10)-2.05,RD)
    for n in range(11):
        x,y=P({0:.815,1:.822,10:.818}.get(n,.838),ang(n)+(4.2,2.6,1.6,1.4,1,.5,.3,1,.7,.2,-.2)[n]); text(str(n),x,y,.076 if n==1 else .208 if n==10 else .126,.134,.0300,.0250,WH,"bold",.30,.26,one=.42 if n==10 else 1)
    text("x1000r/min",.525,.420,.650,.078,.0150,.0135,WH,"thin",.32,.30,one=.32)
elif CAR=="saab":
    WH,OR,GN=lin(.78,.77,.72),lin(.93,.135,.022),lin(.012,.245,.055); LAST=dict(fam="Helvetica Neue",stretch="normal")
    pos=((-.935,.420),(-1.0,-.165),(-.735,-.696),(-.246,-.970),(.246,-.970),(.735,-.696),(1.0,-.165),(.925,.420))
    for n,(x,y) in enumerate(pos): helv(str(n),x,y,.166,None,OR if n>5 else WH,**LAST)
    for x,y,c in((-1,.160,WH),(-.893,-.460,WH),(-.5,-.866,WH),(0,-1,WH),(.5,-.866,WH),(.893,-.460,OR),(1,.145,OR)): out.append('<circle cx="%.3f" cy="%.3f" r=".0265" fill="%s"/>'%(x,y,c))
    # economy arc thins out towards 3500
    o_,i_=[],[]
    for k in range(41):
        t=k/40; a=286.4+(361.0-286.4)*t; o_.append(P(.872,a)); i_.append(P(.872-.098*(1-t)**.9-.006,a))
    i_[0]=(-.737,-.245); o_[0]=(-.836,-.245); poly(o_+i_[::-1],GN)
    out.append('<defs><pattern id="ht" width=".0240" height=".0240" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)"><rect width=".0240" height=".0150" fill="%s"/></pattern></defs>'%OR)
    band(.775,.880,59.4,76.2,"url(#ht)"); band(.775,.880,76,115,OR)
    helv("ECON",-.423,-.245,.100,.362,WH,wt=400,**LAST)
    helv("1/min",.400,-.252,.066,.212,WH,wt=400,**LAST); helv("x1000",.400,-.156,.066,.254,WH,wt=400,**LAST)
    cx,cy=0,.634
    for n,s_ in((0,"12"),(3,"3"),(6,"6"),(9,"9")): x,y=P(.473,n*30); helv(s_,cx+x,cy+y,.113,None,WH,**LAST)
    for n in range(12):
        if n%3: (x0,y0),(x1,y1)=P(.424,n*30),P(.528,n*30); path("M%.4f %.4fL%.4f %.4f"%(cx+x0,cy+y0,cx+x1,cy+y1),WH,.029,extra='stroke-linecap="butt"')
    helv("Quartz",0,.428,.040,.272,WH,wt=500,**LAST)
elif CAR=="countach":
    WH,YE,RD,BK=lin(.72,.82,.65),lin(.86,.50,.012),lin(.66,.030,.018),lin(.0045,.0045,.0045)
    band(.924,1.079,ang(7),ang(7.5),YE); band(.924,1.079,ang(7.5)+.7,ang(9),RD)
    for i in range(10): tick(ang(i),.921,1.080,.030,WH)
    for i in range(1,9): tick(ang(i-.5),.921 if i in(1,8) else 1.003,1.080,.0125,WH)
    for k in range(6,10): tick(ang(6+k/10),.921,1.080,.0115,WH)
    tick(ang(6.5),1.003,1.080,.0115,WH)
    a,b=P(.927,ang(0)),P(.927,ang(.5)); line(*a,*b,WH,.0155)
    for n,(x,y,w) in enumerate(((-.728,.441,.104),(-.832,.100,.175),(-.730,-.322,.208),(-.545,-.614,.209),(-.227,-.829,.213),(.182,-.831,.211),(.521,-.620,.211),(.738,-.325,.209),(.791,.100,.212),(.679,.442,.211))):
        if n!=4: text(str(n*10),x,y,w,.088,.0285,.0205,WH,"bold",.30,.10,one=.50); continue
        q=lambda *p:"M"+"L".join("%.5f %.5f"%(x-w/2+a*.103,y-.044+b*.088) for a,b in p)+"Z"       # this 4 needs its small triangle and the stub on the right
        path(q((.47,0),(.80,0),(.80,.59),(1,.59),(1,.81),(.80,.81),(.80,1),(.52,1),(.52,.81),(0,.81),(0,.57))+q((.52,.24),(.52,.59),(.22,.59)),fill=WH,extra='fill-rule="evenodd"')
        text("0",x+w/2-.052,y,.104,.088,.0285,.0205,WH,"bold",.30,.10)
    R=dict(fam="Avenir Next",wt=600,stretch="normal",cap=.708,edge=(WH,.0065),sp=1)
    helv("ELETTRONICO",0,-.290,.069,.786,WH,**R); helv("Giri x 100",0,.505,.064,.525,WH,**R)
    # maker's logo (coordinates are photo pixels)
    helv("JAEGER",.004,-.556,.043,.236,WH,"Baskerville",700,"normal",.68,edge=(WH,.0022)); helv("ITALIA",.001,-.508,.023,.116,WH,"Avenir Next",700,"normal",.708)
    out.append('<g transform="translate(0 -.578) scale(.000329) translate(-506 -147)">')
    path("M172 225Q160 268 122 268Q70 262 66 242Q76 226 108 250Q150 325 225 325L302 325M842 225Q862 268 896 268Q944 262 948 242Q938 226 906 250Q866 325 790 325L706 325",WH,20,extra='stroke-linecap="round" stroke-linejoin="round"'); out.append("</g>")
    # shield and bull, traced from the photo
    out.append('<g transform="translate(0 .666) scale(.000425) translate(-646 -92)">')
    path("M295 185C400 120 520 93 646 92C775 93 890 120 995 185C1000 330 1000 420 980 510C950 690 840 880 650 1022C460 880 345 690 313 510C293 420 293 330 295 185Z",fill=WH)
    path("M660 212Q720 232 770 245Q806 256 804 290M520 510Q535 420 565 350Q600 290 660 275Q740 268 795 302",BK,13)
    for d in("M742 200Q716 180 664 184Q618 190 624 212Q640 226 672 222Q690 204 742 200Z",
      "M800 262L812 320L832 375L832 500L826 515L812 490Q770 468 715 465L712 455L735 440L726 422L762 440L750 370L724 304L758 358Q785 350 782 310L775 296Z",
      "M515 530Q560 495 650 497Q655 510 630 540Q632 580 645 610Q645 650 625 662Q632 630 615 612Q595 620 578 675L562 672Q575 620 572 590Q560 565 540 568Q520 590 512 610Q480 640 468 690Q462 718 440 718L432 705Q455 700 458 680Q470 640 500 605Q495 570 515 530Z",
      "M676 490L695 492L700 525Q720 540 745 530Q735 510 712 500Q770 500 810 520L870 535L868 545L825 545Q790 575 760 590Q740 610 730 660Q700 668 672 658Q685 620 688 590L665 590Q665 565 690 545Q700 530 680 505Z",
      "M808 575L822 575L830 672L806 672Q802 620 808 575Z","M532 702L556 698L558 712L540 716Z","M686 376L708 374L706 388L688 388Z","M584 438L596 450L606 462L590 462Z"): path(d,fill=BK)
    out.append('<circle cx="822" cy="531" r="9" fill="%s"/></g>'%WH)
elif CAR=="bmw2002":
    WH,OR=lin(.80,.80,.76),lin(.88,.120,.022)
    band(.945,1.041,432.4,ang(8),OR)
    tick(235.0,.939,1.061,.073,WH)
    for i in range(1,9): tick(ang(i),.939,1.061,.073,WH)
    for i in range(1,8): tick(ang(i+.5),.883 if i==1 else .870,1.023 if i==1 else 1.045,.018,WH)
    for i,(x,y) in enumerate(((-.679,.483),(-.794,.200),(-.765,-.226),(-.527,-.602),(-.132,-.827),(.352,-.734),(.663,-.417),(.783,.021),(.635,.480))): helv(str(i*10) if i else "0",x,y,.150,.224 if i else None,WH,"Futura",500,"normal",.752)
    line(-.683,0,-.165,0,WH,.018); line(.214,0,.661,0,WH,.018)
    for a,b in((-.683,-.500),(-.352,-.214),(.160,.668)): line(0,a,0,b,WH,.018)
    helv("BMW",0,-.417,.053,.266,WH,"Avenir Next",700,"normal",.708,sp=1)
    helv("U/min",0,.755,.070,.262,WH,"Futura",500,"normal",.752); helv("x100",0,.866,.070,.240,WH,"Futura",500,"normal",.752)
    vdo(0,.968,.240,.046,WH)
elif CAR=="tr250":
    WH=lin(.78,.76,.68); q=.7167
    for r in(1.032,.945): path(arcd(r*q,ang(0),ang(5))+arcd(r*q,ang(5),ang(10))[0:0]+arcd(r*q,ang(5),ang(10)),WH,.0062)
    for i in range(101):
        a=ang(i/10)
        if i%10==0:
            t=math.radians(a); u=(math.sin(t),-math.cos(t)); n=(-u[1],u[0]); r0,r1=.905*q,1.036*q
            poly([(u[0]*r1+n[0]*.027,u[1]*r1+n[1]*.027),(u[0]*r1-n[0]*.027,u[1]*r1-n[1]*.027),(u[0]*r0,u[1]*r0)],WH)
        elif i%5==0: tick(a,.915*q,1.032*q,.0085,WH)
        else: tick(a,.945*q,1.032*q,.0052,WH)
    for i in range(11): x,y=P(1.245*q,ang(i)); s_=str(i*10); helv(s_,x,y,.166,{1:None,2:.176,3:.212}[len(s_)],WH,"DIN Alternate",700,"normal",.712)
    helv("GIRI x100",-.722,.008,.062,.440,WH,"DIN Alternate",700,"normal",.712)
    helv("JAEGER",0,-.455,.056,.330,WH,"Baskerville",700,"normal",.68,edge=(WH,.0022))
    out.append('<g transform="translate(0 -.485) scale(.00046) translate(-506 -147)">')
    path("M172 225Q160 268 122 268Q70 262 66 242Q76 226 108 250Q150 325 225 325L506 325L790 325Q866 325 906 250Q938 226 948 242Q944 262 896 268Q862 268 842 225",WH,17,extra='stroke-linecap="round" stroke-linejoin="round"'); out.append("</g>")
    # maker's lettering, with the bar of the F running over the whole word
    helv("errari",.036,.4325,.057,.330,WH,"Superclarendon",700,"normal",.52)
    path("M-.214 .357L.214 .357L.214 .374L-.158 .374L-.158 .403L-.118 .403L-.118 .418L-.158 .418L-.158 .449L-.136 .449L-.136 .461L-.214 .461L-.214 .449L-.192 .449L-.192 .374L-.214 .374Z",fill=WH)
    path(arcd(1.050,0,180)+arcd(1.050,180,359.99),WH,.0060)
elif CAR=="alfa":
    WH,RD=lin(.78,.78,.73),lin(.56,.042,.020); q=1/1.118
    def rt(x,y,d=-5.5): c,s_=math.cos(math.radians(d)),math.sin(math.radians(d)); return (x*c-y*s_)*q,(x*s_+y*c)*q
    k=0
    while .187+.0512*k<.985: path(arcd((.187+.0512*k)*q,318.5,392.6),RD,.0107); k+=1
    for i in range(5,81):
        a=ang(i/10); r0,w=(1.0,.022) if i%10==0 else (1.0,.015) if i%5==0 else (1.071,.013); p0,p1=P(r0*q+.006,a),P(1.236*q-.006,a)
        path("M%.5f %.5fL%.5f %.5f"%(*p0,*p1),WH,w*q,extra='stroke-linecap="round"')
    for i,xy in enumerate(((.149,.885),(-.356,.817),(-.734,.487),(-.884,.029),(-.758,-.449),(-.409,-.796),(.085,-.888),(.561,-.707))):
        x,y=rt(*xy); text(str(i*10+10),x,y,.118 if i==0 else .1386,.1386,.0215,.0195,WH,"veglia",.42,.24,one=0)
    x,y=rt(.052,-.46); text("RPM x 100",x,y,.385,.0716,.0128,.0118,WH,"veglia",.32,.28,one=0)
    x,y=rt(-.455,-.080); helv("VEGLIA",x,y,.0430,.203,WH,"Avenir Next",600,"normal",.708); x,y=rt(-.455,-.030); helv("BORLETTI",x,y,.0260,.194,WH,"Avenir Next",600,"normal",.708)
    # oil pressure scale
    for a,b in(((.650,-.195),(.737,-.138)),((.618,.046),(.719,.055)),((.590,.295),(.696,.251))): line(*rt(*a),*rt(*b),WH,.0165)
    for c,x,y in(("8",.826,-.139),("4",.806,.066),("0",.785,.273)): x,y=rt(x,y); text(c,x,y,.055,.085,.0125,.0115,WH,"veglia",.40)
    x,y=rt(.762,-.300); helv("kg/cm²",x,y,.048,.164,WH,"Avenir Next",500,"normal",.708)
    # badge: rope ring, cross and serpent
    bx,by=0,.443; R_=.100
    path(" ".join("M%.5f %.5fA%.5f %.5f 0 1 1 %.5f %.5fA%.5f %.5f 0 1 1 %.5f %.5fZ"%(bx,by-r,r,r,bx,by+r,r,r,bx,by-r) for r in(R_,)),WH,.0045)
    path("M%.5f %.5fA%.5f %.5f 0 1 1 %.5f %.5fA%.5f %.5f 0 1 1 %.5f %.5fZ"%(bx,by-R_*.80,R_*.80,R_*.80,bx,by+R_*.80,R_*.80,R_*.80,bx,by-R_*.80),WH,.0045)
    for j in range(16): t=j*math.pi/8; path("M%.5f %.5fL%.5f %.5f"%(bx+R_*.81*math.cos(t),by+R_*.81*math.sin(t),bx+R_*.99*math.cos(t+.20),by+R_*.99*math.sin(t+.20)),WH,.0060)
    out.append('<g transform="translate(%.5f %.5f) scale(%.5f)">'%(bx,by,R_*.78)); path("M-.56 -.74L-.30 -.86L-.30 -.16L-.10 -.16L-.10 .12L-.30 .12L-.30 .86L-.56 .74L-.56 .12L-.94 .12L-.94 -.16L-.56 -.16Z",fill=WH)
    path("M.20 -.62Q.28 -.80 .48 -.68Q.66 -.54 .46 -.40Q.16 -.28 .30 -.08Q.44 .04 .66 .10Q.80 .24 .58 .36Q.26 .40 .24 .56Q.30 .74 .52 .62",WH,.13,extra='stroke-linecap="round" stroke-linejoin="round"'); path("M.10 -.58L.26 -.64M.52 -.70L.60 -.84M.60 -.40L.84 -.34M.70 -.22L.86 -.10",WH,.075,extra='stroke-linecap="round"'); out.append("</g>")
elif CAR=="miata":
    WH,OR,DIM=lin(.76,.79,.75),lin(.88,.335,.105),lin(.060,.062,.060)
    T=[226.8,246.9,283.6,320.3,353.1,389.1,428.7,459.0,490.9]
    for i in range(7): tick(T[i],.948,1.052,.0485,WH)
    for f in(1/3,2/3): tick(T[0]+(T[1]-T[0])*f,.950,1.052,.0165,WH)
    for i in range(1,6):
        for f in(.25,.5,.75): tick(T[i]+(T[i+1]-T[i])*f,.950,1.052,.0165,WH)
    tick(76.3,.950,1.052,.0165,WH)
    for a in(83.8,91.5): tick(a,.950,1.045,.0180,OR)
    for a in(85.5,87.0,88.4,89.9,93.1,94.4,95.8,97.0): tick(a,.975,1.045,.0095,OR)
    tick(99.4,.950,1.042,.0530,OR); tick(130.8,.950,1.036,.0530,OR)
    for a,b in((101.8,105.4),(109.0,113.2),(116.7,121.3),(124.5,128.4)): band(.977,1.036,a,b,OR)
    for a in(107.1,114.9,122.9): tick(a,.952,1.036,.0180,OR)
    for i,(x,y) in enumerate(((-.571,.569),(-.782,.299),(-.789,-.191),(-.542,-.615),(-.093,-.806),(.407,-.674),(.745,-.306),(.811,.142),(.605,.534))): text(str(i),x,y,.062 if i==1 else .116,.132,.0265,.0235,WH,"bold",.38,one=1)
    text("x1000 RPM",.008,.407,.777,.079,.0140,.0125,WH,"thin",.36,.27,one=.40)
    helv("AIR",-.358,.701,.066,.186,DIM,"Avenir Next",500,"normal",.708,sp=1); helv("BAG",-.359,.809,.066,.232,DIM,"Avenir Next",500,"normal",.708,sp=1)
    path("M.012 .672Q.108 .668 .108 .736Q.108 .806 .012 .802Q-.012 .738 .012 .672Z",DIM,.0085); path("M-.046 .672Q-.066 .738 -.046 .806M-.062 .684L-.046 .668L-.032 .686M-.062 .792L-.046 .810L-.032 .790",DIM,.0085)
elif CAR=="rx7":
    YE,RD=lin(.86,.430,.052),lin(.84,.115,.060)
    z=243.85; pt=lambda v:z+(ang(1)-z)*v if v<1 else ang(v)
    tick(z,.943,1.056,.043,YE)
    for i in range(1,7): tick(ang(i),.943,1.056,.043,YE)
    tick(251.9,.996,1.054,.030,YE)
    for a in(255.4,258.5,261.6,264.7): tick(a,.998,1.054,.0085,YE)
    for i in range(1,7):
        for j in range(1,10): tick(ang(i+j/10),.996,1.054,.030 if j==5 else .0085,YE)
    band(.940,.990,ang(7)-1.1,ang(8)+1.0,RD); tick(ang(7),1.000,1.056,.043,RD); tick(ang(8),1.000,1.056,.043,RD)
    for j in range(1,10): tick(ang(7+j/10),1.000,1.056,.030 if j==5 else .0085,RD)
    for i,(a,r) in enumerate(((244.8,.820),(270.0,.848),(299.0,.844),(328.6,.840),(360,.846),(31.4,.838),(60.7,.857),(91.5,.841),(122.9,.851))): x,y=P(r,a); text(str(i),x,y,.060 if i==1 else .110,.172,.0230,.0200,YE,"bold",.52,one=1)
    helv("x1000 rpm",0,-.405,.066,.545,YE,"DIN Alternate",700,"normal",.712)
    f=lambda a,r0,r1,w:(lambda t:line(r0*math.sin(t),.831-r0*math.cos(t),r1*math.sin(t),.831-r1*math.cos(t),YE,w))(math.radians(a))
    for a in(-41.8,0,41.8): f(a,.466,.566,.038)
    for i in(1,2,3): f(10.45*i,.500,.558,.0110); f(-10.45*i,.500,.558,.0110)
    for t,x,y,w in(("8",-.260,.545,.050),("12",0,.456,.090),("16",.215,.533,.098)): helv(t,x,y,.080,w,YE,"DIN Alternate",700,"normal",.712)
    helv("v",.303,.552,.050,None,YE,"DIN Alternate",700,"normal",.712)
    path("M-.084 .580L.084 .580L.084 .660L-.084 .660Z",YE,.0095); path("M-.056 .570L-.026 .570M.026 .570L.056 .570",YE,.012); path("M-.058 .612L-.028 .612M.028 .612L.060 .612M.044 .596L.044 .628",YE,.0080)

elif CAR in __import__("cars").DIALS: D=__import__("cars").DIALS[CAR]; exec(open("sets/%s_print.py"%D["set"]).read())
elif os.path.exists("vw.py") and __import__("vw").VW.get(CAR): exec(open("print_vw.py").read())

svg='<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%.5f %.5f %.5f %.5f">%s</svg>'%(W,H,-PLATE[0]/2,-PLATE[1]/2,PLATE[0],PLATE[1],"".join(out))
CID=CAR+os.environ.get("DIGIT",""); open("_p_%s.html"%CID,"w").write('<meta charset=utf-8><body style="margin:0;background:transparent">'+svg)
subprocess.run([CH,"--headless=new","--disable-gpu","--hide-scrollbars","--default-background-color=00000000","--window-size=%d,%d"%(W,H),"--virtual-time-budget=1500","--screenshot="+os.path.abspath("_p_%s.png"%CID),"file://"+os.path.abspath("_p_%s.html"%CID)],stderr=subprocess.DEVNULL,timeout=120)
im=Image.open("_p_%s.png"%CID).convert("RGBA").crop((0,0,W,H)); al=im.getchannel("A"); print(im.size,"ink %.1f%%"%(100*np.asarray(al).mean()/255))
rgb=Image.new("RGB",im.size); rgb.paste(im.convert("RGB"),(0,0),al.point(lambda v:255*(v>250)))
for _ in range(3):                                   # bleed ink colour outwards so edges do not go dark
    g=rgb.filter(ImageFilter.MaxFilter(5)); keep=al.point(lambda v:255*(v>250)); g.paste(rgb,(0,0),keep); rgb=g
rgb.putalpha(al); TAG=CAR+("_d"+os.environ["DIGIT"] if os.environ.get("DIGIT") else ""); rgb.save("print_%s.png"%TAG)
lut=np.array([(v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in range(256)],np.float32)
a=lut[np.asarray(rgb.convert("RGB"))]; mx=a.max(2); white=((mx-a.min(2))<.3*np.maximum(mx,1e-4))[...,None]
e=np.where(white,a*np.float32(C["filter"]),a*np.float32(C["cfilter"])); e=np.where(e<=.0031308,12.92*e,1.055*np.maximum(e,1e-6)**(1/2.4)-.055)
Image.fromarray((np.clip(e,0,1)*255).astype(np.uint8)).save("emit_%s.png"%TAG)
os.remove("_p_%s.html"%CID); os.remove("_p_%s.png"%CID)
if os.environ.get("DIGIT"): sys.exit()
# night bulbs behind the dial
h,w=640,480; y,x=np.mgrid[0:h,0:w]; x=(x/w-.5)*PLATE[0]; y=(y/h-.5)*PLATE[1]
g=np.full((h,w),C["base"])
for bx,by,s,p in C["bulbs"]: g=np.maximum(g,0)+p*(1-C["base"])*np.exp(-((x-bx)**2+(y-by)**2)/(2*(s*.62)**2))
Image.fromarray((np.clip(g,0,1)*65535).astype(np.uint16)).save("glow_%s.png"%CAR)

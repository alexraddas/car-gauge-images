# Dial artwork for every entry of vw.py. Runs inside make_print_cars.py and uses its drawing helpers.
from vw import VW,vang
_,FAM,_,Q=VW[CAR]; A=lambda v:vang(CAR,v); ST=Q.get("style"); KIND=Q["kind"]; MK=Q.get("maker"); MPH=Q.get("mph")
WH,OR,BK,YL=lin(.78,.78,.73),lin(.90,.170,.035),lin(.0012,.0012,.0012),lin(.80,.70,.28); OG=lin(.90,.34,.06)
F1=dict(fam="Helvetica Neue",wt=700,stretch="normal")                       # Mk1 lettering
_glyph=glyph
def glyph(c,w,h,r,style):                                                   # an open 4: the shared one fills in at this size
    if c!="4" or style!="bold": return _glyph(c,w,h,r,style)
    f=lambda *p:"M"+"L".join("%.5f %.5f"%q for q in p)
    return [f((w*.80,h*1.16),(w*.80,-h*.04),(w*.50,-h*.04),(-w*.10,h*.74),(w*1.16,h*.74))]
globals()["glyph"]=glyph
def num(s,r,a,w2=.215,h=.090):                                              # Mk2 number: squared, wide
    x,y=P(r,a); n=len(s); text(s,x,y,{1:.125 if s!="1" else .062,2:w2,3:.250 if Q.get("hi")==260 else .300}[n],h if n>1 else .125,.033,.0245,WH,"bold",.34,.20,one=.42 if n>1 else 1)
def maker(y,round_=False):
    if MK=="V": vdo(0,y,.165,.039,WH)
    elif MK=="M": helv("MOTOMETER",0,y,.030,.205,WH,"Futura",500,"normal",.75); line(-.1025,y+.028,-.004,y+.028,WH,.005); line(.004,y+.028,.1025,y+.028,WH,.005)
def pump(x,y,k=1):
    out.append('<g transform="translate(%.4f %.4f) scale(%.3f)">'%(x-.008,y,k)); path("M-.050 .080L-.050 -.066Q-.050 -.080 -.036 -.080L.018 -.080Q.032 -.080 .032 -.066L.032 .080Z",WH,.008); path("M-.050 -.010L.032 -.010L.032 .080L-.050 .080Z",fill=WH); path("M-.064 .082L.046 .082",WH,.010)
    path("M.034 -.002L.046 -.002Q.054 -.002 .054 .010L.054 .050Q.054 .064 .066 .064Q.078 .064 .078 .050L.078 -.026L.056 -.056",WH,.008); out.append("</g>")
def temp(x,y,k=1):
    out.append('<g transform="translate(%.4f %.4f) scale(%.3f)">'%(x,y,k)); line(0,-.085,0,.030,WH,.016); out.append('<circle cx="0" cy=".034" r=".018" fill="%s"/>'%WH)
    for i in range(3): line(0,-.078+i*.030,.034,-.078+i*.030,WH,.010)
    for yy in(.046,.074): path("M-.078 %.3fq.013 -.014 .026 0t.026 0M.026 %.3fq.013 -.014 .026 0t.026 0"%(yy,yy),WH,.009)
    out.append("</g>")
LAY=[]; DIG=os.environ.get("DIGIT")                                         # DIGIT=3 draws every wheel as a 3, for the digits the app puts in
def wheels(y,xs,s,w,h,last=None):                                           # counter windows; last = red on cream
    LAY.append([[x,y,w,h] for x in xs]); s=DIG*len(s) if DIG else s
    for i,(x,c) in enumerate(zip(xs,s)):
        L=last and i==len(s)-1; path("M%.4f %.4fh%.4fv%.4fh%.4fZ"%(x-w/2,y-h/2,w,h,-w),lin(.0035,.0035,.0035),.006,lin(.66,.58,.42) if L else BK)
        ink=lin(.62,.045,.02) if L else WH; helv(c,x,y,h*.70,None if c=="1" else w*.70,ink,"Helvetica Neue",700,"normal",edge=(ink,.0045))
def needlelet(x,y,a,L_,w,c=lin(.80,.70,.48)):                               # little fixed needle, a = direction it points
    t=math.radians(a); u=(math.sin(t),-math.cos(t)); n=(-u[1],u[0]); q=lambda d,s:(x+u[0]*d+n[0]*s,y+u[1]*d+n[1]*s); poly([q(0,-w/2),q(L_*.8,-w/2),q(L_,0),q(L_*.8,w/2),q(0,w/2)],c)
def swept(a,r0,r1,w,y0=0,c=lin(.80,.70,.48)):                               # small needle that turns about the middle of the dial; starts under the window's inner edge
    x,y=P(r0,a); needlelet(x,y+y0,a,r1-r0,w,c)
def box(x0,y0,x1,y1,r=.045): path("M%.4f %.4fh%.4fq%.4f 0 %.4f %.4fv%.4fq0 %.4f %.4f %.4fh%.4fq%.4f 0 %.4f %.4fv%.4fq0 %.4f %.4f %.4fZ"%(x0+r,y0,x1-x0-2*r,r,r,r,y1-y0-2*r,r,-r,r,-(x1-x0-2*r),-r,-r,-r,-(y1-y0-2*r),-r,r,-r),lin(.030,.030,.030),.006,BK)
def fuelbox(x0,y0,x1,y1,kind="fuel"):
    box(x0,y0,x1,y1); X=lambda t:x0+(x1-x0)*t; b=y1-.045; t=y0+(y1-y0)*.58; m=(x0+x1)/2; py=0 if abs(m)<.01 else b-.73; q=lambda f,y:m+(X(f)-m)*(y-py)/(b-py)
    def ndl(f): ya,yb=y0+.012,y0+(y1-y0)*.60; xa,xb=q(f,ya),q(f,yb); needlelet(xa,ya,math.degrees(math.atan2(xb-xa,-(yb-ya))),math.hypot(xb-xa,yb-ya),.034)
    sl=lambda f,w,tt=t,c=WH:line(X(f),b,q(f,tt),tt,c,w)
    if kind=="fuel": poly([(X(.13),b),(X(.30),b),(q(.30,t),t),(q(.13,t),t)],OR); line(X(.30),b,X(.88),b,WH,.008); sl(.43,.009,t+.03); sl(.57,.034); sl(.86,.034); ndl(.70)
    else: path("M%.4f %.4fL%.4f %.4fL%.4f %.4fL%.4f %.4fZ"%(X(.13),b,X(.27),b,q(.27,t),t,q(.13,t),t),WH,.012); line(X(.27),b,X(.88),b,WH,.008); sl(.86,.034); ndl(.52)
def cross(h,v0,v1,gap=0):
    for a,b in h: line(a,0,b,0,WH,.0065)
    for a,b in(v0,v1): line(0,a,0,b,WH,.0065)
def kmh(rt,rn,hi,fam,h,skip=(),every=20,w=None):                            # inner km/h scale of a mph dial
    k=20
    while k<=hi:
        a=A(k/1.609344); r0,r1=rt; tick(a,r0,r1,.0085,WH)
        if k%every==0 and k not in skip or k==190 and hi==190: x,y=P(rn,a); helv(str(k),x,y,h,w,WH,*fam)
        k+=10
def streaks(r0,r1,a,b):                                                     # black lines in the first part of the red zone
    for f in(.28,.5,.72): r=r0+(r1-r0)*f; path(arcd(r,a,b),"#0a0605",.009)

if KIND=="tach" and not ST:
    N=Q["top"]; hund=Q["x"]==100; us=Q.get("us"); r0,r1=.955,1.050
    if hund:
        a=N-.84 if N==7 else 7.0; band(.938,1.046,A(a),A(N),OR); streaks(.938,1.046,A(a),A(a)+13)
        for i in range(1,N*4+1):
            v=i/4
            if v<1 and i==1: continue
            if i%4==0: tick(A(v),.930,1.050,.047,WH)
            elif v>a: continue
            elif i%2==0: tick(A(v),.962,1.050,.047,WH)
            else: tick(A(v),.966,1.050,.0175,WH)
        tick(A(0),.930,1.050,.047,WH)
        for i in range(0,N+1): num(str(i*10),.795,A(i),h=.090) if i else text("0",*P(.838,A(0)+.6),.108,.090,.033,.0245,WH,"bold",.34,one=1)
        text("1/min x 100",0,-.335,.700,.084,.0135,.0125,WH,"thin",.36,.34)
    else:
        q=5 if (N==8 or MK=="M" or us) else 4
        if N==8:
            out.append('<defs><pattern id="ck" width=".0145" height=".0145" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width=".0145" height=".0145" fill="%s"/><rect width=".0066" height=".0066" x=".004" y=".004" fill="#100804"/></pattern></defs>'%OR)
            band(.958,1.048,A(6.8),A(7.2),"url(#ck)" if us else OR); band(.958,1.048,A(7.2),A(8),OR)
        else: a=6.25 if q==4 else 6.4; band(.958,1.048,A(a)+1,A(7),OR); streaks(.958,1.048,A(a)+1,A(6.75 if q==4 else 6.8))
        for i in range(0,N*q+1):
            v=i/q
            if i%q==0: tick(A(v),.952,1.052,.068,WH)
            elif v>1: tick(A(v),.958,1.050,.0185,WH)
        for k in range(1,4 if q==5 else 3): tick(A(1)-k*Q["s"]/q,.958,1.050,.0185,WH)
        for i in range(1,N+1): x,y=P(.850,A(i)); text(str(i),x,y,.066 if i==1 else .146,.133,.040,.0285,WH,"bold",.30,one=1)
        text("1/min x1000",0,-.425,.770,.088,.0135,.0125,WH,"thin",.36,.34)
    maker(-.600)
    if us==2:                                                              # temperature left, fuel right, in corner windows
        for s in(-1,1):
            e=lambda pts:[(s*x,y) for x,y in pts]
            q=[P(1.045,a) for a in range(112,161,4)]; d="M"+"L".join("%.4f %.4f"%p for p in e([(.665,.345)]+q+[(.300,.790),(.290,.720),(.420,.600),(.560,.440)]))+"Z"; path(d,lin(.030,.030,.030),.006,BK)
        f=lambda s,a,r0,r1,w,c=WH:(lambda t:line(s*(.385+r0*math.sin(t)),.42+r0*math.cos(t),s*(.385+r1*math.sin(t)),.42+r1*math.cos(t),c,w))(math.radians(a))   # both fans open from their symbol
        f(-1,86,.300,.400,.018); f(-1,15,.300,.400,.062); f(1,9,.290,.395,.036,OR); f(1,5,.285,.400,.010); f(1,13,.285,.400,.010); f(1,83,.300,.400,.018)
        for a,r in((24,.355),(41,.385),(60,.355)): f(1,a,.295,r,.012)
        for s,a in((-1,52),(1,57)): t=math.radians(a); needlelet(s*(.385+.145*math.sin(t)),.42+.145*math.cos(t),180-s*a,.170,.034)
        temp(-.385,.420,.9); pump(.385,.420,.9)
        for i,t in enumerate(("UNLEADED","FUEL","ONLY")): helv(t,0,.385+i*.082,.054,{0:.480,1:.225,2:.235}[i],WH,"Helvetica Neue",400,"normal")
    else:
        if us:
            helv("UNLEADED",0,.300,.070,.530,WH,"Helvetica Neue",400,"normal"); helv("FUEL",-.250,.440,.070,.245,WH,"Helvetica Neue",400,"normal"); helv("ONLY",.275,.420,.070,.250,WH,"Helvetica Neue",400,"normal")
        pump(0,.455)
        def f(a,r0,r1,w,c): t=math.radians(a); line(r0*math.sin(t),.44+r0*math.cos(t),r1*math.sin(t),.44+r1*math.cos(t),c,w)
        q=[]
        for a,r in((-31.5,.358),(-23,.342),(-23,.496),(-31.5,.514)): t=math.radians(a); q.append((r*math.sin(t),.44+r*math.cos(t)))
        poly(q,OR); f(-31.5,.355,.518,.013,WH); f(-23,.340,.498,.013,WH); f(31.5,.355,.518,.015,WH); f(0,.295,.435,.015,WH); f(-15,.372,.447,.013,WH); f(15,.372,.447,.013,WH)
elif KIND=="speed" and not ST:
    lo,hi=Q["lo"],Q["hi"]; ev=Q.get("every",10); wide=.068 if ev==20 else .050
    if not MPH: band(.955,1.050,A(50),A(55),OR) if hi>200 else [tick(A(108)+d,.985,1.050,.007,OR) for d in(-1.3,0,1.3)]
    v=lo
    while v<=hi:
        if v%ev==0 or v==lo: tick(A(v),.945,1.055,wide,WH)
        elif v%10==0 and (hi in(160,200)): tick(A(v),.958,1.050,.044,WH)
        else: tick(A(v),.962,1.050,.0185,WH)
        v+=5
    for n in ([lo] if lo%ev else [])+list(range(ev if ev>=lo else lo,hi+1,ev)):
        a=A(n); r=.800 if n<100 else .770; num(str(n),r+(.03 if n==lo else 0),a+(3 if n==lo else -2.5 if n==hi else 0),w2=.205,h=.086)
    f=("Helvetica Neue",400,"normal")
    if MPH: kmh((.590,.622),.535,{120:190,140:220,160:250}[hi],f,.040,skip=(180,) if hi==120 else ())
    maker(-.470 if MPH else -.545); helv("miles" if MPH else "km",0,-.385,.050,.215 if MPH else .125,WH,"Helvetica Neue",300,"normal")
    wheels(-.235,[-.350+i*.140 for i in range(6)],"124075",.104,.136); wheels(.300 if MPH else .275,[-.270+i*.180 for i in range(4)],"5598",.108,.140,last=1)
    helv("km/h",0,.475 if MPH else .530,.058,.225 if MPH else .280,WH,"Helvetica Neue",300,"normal")
    if MPH: text("MPH",0,.615,.330,.080,.0130,.0125,WH,"thin",.36,.34) if 0 else helv("MPH",0,.610,.080,.330,WH,"Helvetica Neue",300,"normal")
    helv("1540" if MPH else "950",0,.700 if MPH else .640,.040,None,WH,"Helvetica Neue",400,"normal")
elif KIND=="clock" and not ST:
    for i in range(60): tick(i*6,.940 if i%5==0 else .962,1.050,.045 if i%5==0 else .0175,WH)
    for h in range(1,13): num(str(h),.800 if h>9 else .830,h*30,w2=.190 if h!=11 else .130,h=.092)
    maker(-.590); helv("Quarz - Zeit",0,-.340,.050,.420,WH,"Helvetica Neue",300,"normal")
elif ST=="round":
    path(arcd(1.090,0,359.9),lin(.0022,.0022,.0022),.012)
    if KIND=="tach":
        band(.885,1.070,A(6.38),A(7),OG); streaks(.885,1.070,A(6.38),A(6.72))
        for i in range(0,15):
            v=i/2
            if v==.5: continue
            tick(A(v),.900 if i%2==0 else .925,1.072,.036 if i%2==0 and i else .016,WH)
        for i in range(1,8): x,y=P(.775,A(i)); helv(str(i),x,y,.108,None,WH,**F1)
        cross([(-.640,-.180),(.180,.640)],(-.620,-.180),(.430,.780)); line(0,.180,0,.235,WH,.0065); helv("1/min x1000",0,.325,.062,.470,WH,**F1); maker(.945)
        for s in(-1,1):
            pts=[P(1.060,a) for a in range(104,144,3)]+[P(.700,a) for a in range(143,103,-3)]; path("M"+"L".join("%.4f %.4f"%(s*x,y) for x,y in pts)+"Z",lin(.030,.030,.030),.006,BK)
            path("M"+"L".join("%.4f %.4f"%(s*x,y) for x,y in [P(.925,a) for a in range(112,136,2)]),WH,.010)
        m=lambda s,a,r0,r1,w,c=WH:tick(a if s>0 else 360-a,r0,r1,w,c)
        m(-1,110,.790,.930,.070,OR); m(-1,134,.790,.930,.075); m(-1,134,.815,.905,.040,BK)
        m(1,110,.800,.930,.036); m(1,121,.800,.930,.036); m(1,127,.850,.930,.012); m(1,135,.790,.930,.075,OG)
        swept(360-123,.708,.900,.034); swept(116,.708,.900,.034); temp(-.200,.630,.95); pump(.190,.630,.95)
    elif KIND=="speed":
        lo,hi=Q["lo"],Q["hi"]; ev=Q.get("every",10); st=5 if MPH else 10; v=lo
        while v<=hi: b=v%ev==0; tick(A(v),.895 if b else .925,1.072,.034 if b else .016,WH); v+=st
        if not MPH: tick(A(50),.915,1.072,.040,lin(.86,.09,.03))
        for n in range(max(lo,ev),hi+1,ev): x,y=P(.770 if n<100 else .745,A(n)); helv(str(n),x,y,.105,None,WH,**F1)
        cross([(-.640,-.180),(.180,.640)],(-.640,-.180),(.180,.480))
        if MPH:
            kmh((.620,.655),.565,160,("Helvetica Neue",700,"condensed"),.050); helv("miles",0,-.440,.046,None,WH,**F1); helv("km/h",0,.525,.042,None,WH,**F1); helv("MPH",0,.625,.072,None,WH,**F1); helv("1540",0,.705,.044,None,WH,"Helvetica Neue",400,"condensed"); maker(.960)
            for v,n in((24,1),(42,2),(67,3)):
                for j in range(n): x,y=P(.870+j*.045,A(v)); out.append('<circle cx="%.4f" cy="%.4f" r=".013" fill="%s"/>'%(x,y,OR))
        else: helv("km/h",0,.560,.056,None,WH,**F1); helv("950",0,.670,.044,None,WH,"Helvetica Neue",400,"condensed")
        wheels(-.262,[-.340+i*.136 for i in range(6)] if MPH else [-.400+i*.160 for i in range(6)],"171813",.100,.130); MPH or wheels(.290,[-.310+i*.200 for i in range(4)],"0092",.100,.130,last=1)
    else:
        for h in range(1,13):
            if h not in(6,12): tick(h*30,.900,1.072,.030,WH); x,y=P(.780 if h<10 else .765,h*30); helv(str(h),x,y,.098,None,WH,**F1)
        for y0,s in((-1,-1),(1,1)):
            pts=[P(1.060,a) for a in range(-22,23,2)]+[P(.690,a) for a in range(22,-23,-2)]; path("M"+"L".join("%.4f %.4f"%(x,-s*y) for x,y in pts)+"Z",lin(.030,.030,.030),.006,BK)
            path("M"+"L".join("%.4f %.4f"%(x,-s*y) for x,y in [P(.915,a) for a in range(-17,18,2)]),WH,.010)
        g=lambda s,a,r0,r1,w,c=WH:(lambda t:line(r0*math.sin(t),s*r0*math.cos(t),r1*math.sin(t),s*r1*math.cos(t),c,w))(math.radians(a))
        g(-1,-15,.800,.915,.050); g(-1,15,.800,.915,.050,OR); g(1,-15,.800,.915,.070,OG); g(1,-7,.840,.915,.010); g(1,0,.830,.915,.028); g(1,15,.800,.915,.028)
        swept(1,.698,.890,.034); swept(173,.698,.890,.034); temp(0,-.560,.75); pump(0,.565,.80)
        cross([(-.560,-.140),(.140,.560)],(-.440,-.140),(.140,.290)); maker(.350); helv("Quarz-Zeit",0,.425,.040,.300,WH,"Helvetica Neue",500,"normal")
elif ST=="sq":
    HX,Y0,Y1,RC=1.075,-1.055,1.090,.300
    pl="M%.4f %.4fH%.4fQ%.4f %.4f %.4f %.4fV%.4fQ%.4f %.4f %.4f %.4fH%.4fQ%.4f %.4f %.4f %.4fV%.4fQ%.4f %.4f %.4f %.4fZ"%(-HX+RC,Y0,HX-RC,HX,Y0,HX,Y0+RC,Y1-RC,HX,Y1,HX-RC,Y1,-HX+RC,-HX,Y1,-HX,Y1-RC,Y0+RC,-HX,Y0,-HX+RC,Y0)
    out.append('<defs><clipPath id="pl"><path d="%s"/></clipPath></defs><g clip-path="url(#pl)">'%pl)
    if KIND=="tach":
        for i in range(0,15):
            v=i/2
            if v!=.5: tick(A(v),.925 if i%2==0 else .915,1.300,.046 if i%2==0 else .021,WH)
        out.append("</g>"); band(.925,1.055,A(6.28),A(6.93),OG); streaks(.925,1.055,A(6.28),A(6.62)); tick(A(6.5),.925,1.075,.016,WH)
        for i in range(8): x,y=P(.800 if i else .860,A(i)); helv(str(i*10),x,y,.118,None,WH,**F1)
        helv("1/min x100",0,-.455,.066,.480,WH,**F1); cross([(-.640,-.130),(.130,.640)],(-.720,-.500),(-.410,-.130)); line(0,.130,0,.190 if MK=="V" else .180,WH,.0065); maker(.235)
        if Q.get("two"): temp(-.300,.420,.95); pump(.470,.330,.95); fuelbox(-.800,.560,-.120,.960,"temp"); fuelbox(.150,.560,.830,.960)
        else: pump(0,.440); fuelbox(-.500,.600,.500,.980)
    elif KIND=="speed":
        lo,hi=Q["lo"],Q["hi"]; ev=Q.get("every",10); v=lo; st=5 if MPH else 10
        while v<=hi: b=v%ev==0; tick(A(v),.990 if b else 1.000,1.400,.046 if b else .021,WH); v+=st
        out.append("</g>")
        if not MPH: tick(A(52),.985,1.070,.044,OR)
        for n in range(max(lo,ev),hi+1,ev): x,y=P(.868 if n<100 else .845,A(n)+(3 if n==lo else 0)); helv(str(n),x,y,.112,None,WH,**F1)
        cross([(-.640,-.130),(.130,.640)],(-.720,-.500),(.130,.460))
        if MPH: kmh((.690,.725),.630,180,("Helvetica Neue",700,"condensed"),.048); helv("miles",0,-.465,.046,None,WH,**F1); helv("km/h",0,.500,.042,None,WH,**F1); helv("MPH",0,.625,.075,None,WH,**F1); helv("1540",0,.710,.050,None,WH,"Helvetica Neue",400,"condensed"); maker(.800)
        else: helv("km",0,-.455,.050,None,WH,**F1); helv("km/h",0,.600,.064,None,WH,**F1); helv("950",0,.690,.044,None,WH,"Helvetica Neue",400,"condensed"); maker(.790)
        wheels(-.325,[-.400+i*.160 for i in range(6)],"205864",.120,.146); wheels(.300,[-.320+i*.212 for i in range(4)],"2207",.124,.160,last=1)
    else:
        for h in range(1,13):
            if h in(3,9,12,6):
                for d in(-.022,.022): t=math.radians(h*30); nx,ny=math.cos(t)*d,math.sin(t)*d; x0,y0=P(.990,h*30); x1,y1=P(1.300,h*30); line(x0+nx,y0+ny,x1+nx,y1+ny,WH,.022)
            else: tick(h*30,.990,1.300,.040,WH)
        out.append("</g>")
        for h in range(1,13): x,y=P(.860,h*30); helv(str(h),x,y,.108,None,WH,**F1)
        cross([(-.700,-.130),(.130,.700)],(-.740,-.530),(-.410,-.130)); line(0,.130,0,.480,WH,.0065); line(0,.590,0,.740,WH,.0065); maker(.540); helv("Quarz-Zeit",0,-.470,.050,.390,WH,"Helvetica Neue",500,"normal")
    path(pl,lin(.0022,.0022,.0022),.012)
elif ST=="us":
    H9,RC=1.035,.560; pl="M%f %fH%fA%f %f 0 0 1 %f %fV%fA%f %f 0 0 1 %f %fH%fA%f %f 0 0 1 %f %fV%fA%f %f 0 0 1 %f %fZ"%(-H9+RC,-H9,H9-RC,RC,RC,H9,-H9+RC,H9-RC,RC,RC,H9-RC,H9,-H9+RC,RC,RC,-H9,H9-RC,-H9+RC,RC,RC,-H9+RC,-H9)
    out.append('<defs><clipPath id="pl"><path d="%s"/></clipPath></defs><g clip-path="url(#pl)">'%pl); LT=("Helvetica Neue",400,"normal")
    def fine(a,k): tick(a,(.870,.915,.950)[k],1.300,(.022,.017,.0085)[k],WH)
    if KIND=="tach":
        for i in range(0,71):
            v=i/10
            if v<1 and i%2: continue                                        # cramped first thousand
            if i==70: tick(A(v),.870,1.300,.022,YL)
            else: fine(A(v),0 if i%10==0 else 1 if i%5==0 else 2)
        out.append("</g>")
        for i in range(8): x,y=P(.760,A(i)-(6 if i==0 else 0)); helv(str(i*10),x,y,.092,None,YL if i==7 else WH,*LT)
        helv("RPM X100",0,-.460,.076,.500,WH,"Helvetica Neue",500,"normal"); temp(-.620,.520,.9); pump(.620,.500,.95); fuelbox(-.960,.690,-.300,1.000,"temp"); fuelbox(.300,.690,.960,1.000); maker(1.045)
    else:
        lo,hi=Q["lo"],Q["hi"]
        for v in range(10,hi+(5 if hi==115 else 0)+1): fine(A(v),0 if v%10==5 else 1 if v%5==0 else 2)
        out.append("</g>")
        for n in range(lo,hi+1,10): x,y=P(.755,A(n)); helv(str(n),x,y,.112 if n==55 else .092,None,WH,*LT)
        for k in([25,45,65,85,105,125,150,165,185] if hi==115 else [25,45,65,85,105,130]): x,y=P(.640 if k==65 else .560,A(k/1.609344)); helv(str(k),x,y,.064,None,YL,*LT)
        wheels(-.290,[-.420+i*.140 for i in range(7)],"1222999",.112,.128,last=1); wheels(.350,[-.260+i*.190 for i in range(4)],"0009",.130,.140,last=1)
        helv("MPH",0,.560,.076,None,WH,"Helvetica Neue",500,"normal"); helv("km/h",0,.665,.072,None,YL,"Helvetica Neue",500,"normal"); helv("1575",0,.775,.040,None,WH,"Helvetica Neue",400,"condensed")
        if hi==85: helv("UNLEADED",.690,.700,.066,.460,WH,"Helvetica Neue",500,"normal"); helv("FUEL ONLY",.690,.800,.066,.460,WH,"Helvetica Neue",500,"normal")
        maker(.960)
if LAY and not DIG: __import__("json").dump(LAY,open("wheels_%s.json"%CAR,"w"))   # odometer first, then trip: middle x, y, width, height

# drawn by make_print_cars.py, units are dial radii, y points down
WH=lin(.80,.80,.76); BK=lin(.006,.006,.006); LAY=[]; DIG=os.environ.get("DIGIT"); EU="Helvetica Neue"
def wheels(y,xs,s,w,h,last=None):      # odometer drums; last = dark figure on a cream drum
    LAY.append([[x,y,w,h] for x in xs]); s=DIG*len(s) if DIG else s
    for i,(x,c) in enumerate(zip(xs,s)):
        L=last and i==len(s)-1; path("M%.4f %.4fh%.4fv%.4fh%.4fZ"%(x-w/2,y-h/2,w,h,-w),lin(.0035,.0035,.0035),.006,lin(.66,.58,.42) if L else BK)
        ink=lin(.03,.03,.03) if L else WH; helv(c,x,y,h*.80,None if c=="1" else w*.74,ink,"Helvetica Neue",700,"normal",edge=(ink,.0045))
def row(a,b,n): return [a+(b-a)*(i+.5)/n for i in range(n)]
def wide(s,x,y,h,w1,sv,sh,col,style="bold",one=.5):   # squared-off extended figures; w1 = width of one figure
    n=len(s); k=s.count("1"); text(s,x,y,w1*(n-k)+w1*one*k+w1*.20*(n-1),h,sv,sh,col,style,.36,.20,one)
def unit(s,x,y,w,h,col,wt=500): helv(s,x,y,h,w,col,EU,wt,"normal")

if CAR.startswith("ae86_"):
    late=CAR[-1]=="2"; YE=lin(.80,.47,.045); PK=lin(.80,.27,.19)
    if late:                           # fine vertical pinstripes, plain dark band behind the marks
        G=lin(.0150,.0156,.0168)       # the dark gaps are printed and the stripes are bare plastic, so they don't light up at night
        for i in range(-60,61): x=i*.0205; line(x,-1.6,x,1.6,G,.0140)
        band(.905,1.072,*((244,466) if "speed" in CAR else (244,455)),lin(.0125,.0130,.0145))
    N=dict(h=.090,w1=.104,sv=.0170,sh=.0150,style="thin",one=.30)
    if "speed" in CAR:
        if late:                       # stripes stop at the counters
            for y,h in((-.277,.10),(.264,.10)): path("M-.275 %.4fh.55v%.4fh-.55Z"%(y-h/2,h),fill=BK)
        for v in range(0,181,5):
            if v==5: continue
            c=WH if late or v<100 else YE; a=ang(v)
            if v%20==0: tick(a,.953,1.047,.046,c)
            elif v%10==0: tick(a,.957 if late else .972,1.047 if late else 1.040,.017 if late else .028,c)
            else: tick(a,.957 if late else .972,1.047 if late else 1.040,.0085,c)
        for v,x,y in((0,-.730,.259),(20,-.742,.127),(40,-.739,-.200),(60,-.606,-.500),(80,-.339,-.706),(100,0,-.823),(120,.333,-.690),(140,.593,-.468),(160,.713,-.195),(180,.714,.117)): wide(str(v),x,y,col=WH,**N)
        wheels(-.277,row(-.262,.260,6),"151147",.080,.092); wheels(.264,row(-.254,.250,4),"0008",.112,.092,True)
        unit("km/h",.675,.440,.300,.066,WH,500)
    else:
        for i in range(81):
            v=i/10; a=ang(v); red=v>7.75; c=PK if red else YE if v>7.15 else WH
            if i%10==0: tick(a,.953,1.047,.046,c)
            elif i%5==0: tick(a,.957,1.047,.026,c)
            else: tick(a,.957,1.043,.0085,c)
        for v in range(9): x,y=P(.795,ang(v)); wide(str(v),x,y,col=WH,**N)
        unit("x1000r/min",.013,.300,.640,.066,WH,500)
elif CAR=="supra_tach":
    RE=lin(.80,.105,.030)
    for i in range(36):
        v=i/5; a=ang(v)
        if v>6.7: break
        if i%5==0: tick(a,.926,1.074,.056 if i else .044,WH)
        else: tick(a,.968,1.070,.0165,WH)
    e=.55; band(.966,1.072,ang(6.76),ang(7)-2.3,RE); band(.966,1.072,ang(7)+2.3,ang(8)-2.3,RE)
    for v in(7,8): tick(ang(v),.926,1.078,.056,RE)
    for v in range(9): x,y=P(.795,ang(v) if v else ang(0)-1.5); helv(str(v),x,y,.158,None,WH,"DIN Alternate",700,"normal",.70,edge=(WH,.006))
    helv("x1000r/min",0,.325,.056,.560,WH,"DIN Alternate",700,"normal",.70)
elif CAR=="fd_tach":
    RE=lin(.78,.030,.024)
    for i in range(19):
        v=i/2; a=ang(v); c=RE if v>7.2 else WH
        if v==8.5: continue
        if i%2==0: tick(a,.958 if v>7.5 else .912,1.092,.040,c)
        else: tick(a,.985,1.090,.0195,c)
    band(.975,1.092,ang(8)+2.0,ang(9)-2.0,RE)
    for v in(8,9): tick(ang(v),.955,1.095,.040,RE)
    for v in range(10): x,y=P(.735,ang(v)+(1 if v==1 else 0)); helv(str(v),x,y,.146,None,WH,EU,700,"normal",edge=(WH,.004))
    helv("x1000r/min",0,-.372,.068,.640,WH,EU,700,"normal")
elif CAR in("nsx_tach","itr_tach"):
    n=CAR[0]=="n"; RE=lin(.82,.018,.014) if n else lin(.86,.145,.040); top=9 if n else 10; r0=8 if n else 8.35
    for i in range(int(r0*10)+(0 if n else 1)):
        v=i/10; a=ang(v)
        if i%10==0: tick(a,.943,1.052,.034,WH)
        elif i%5==0: tick(a,.960,1.050,.021,WH)
        elif i>(1 if n else 2): tick(a,.980,1.046,.0078,WH)
    seg=[(8,8.13),(8.13,9)] if n else [(8.35,8.5),(8.5,9),(9,9.5),(9.5,10)]
    seg=[(8,8.12),(8.12,8.98),(9.0,9.0)] if n else seg
    if n: seg=[(8.0,8.10),(8.10,8.98),(8.98,9.1)]
    if n: seg=[(7.97,8.10),(8.10,8.60),(8.60,9.05)]
    for a,b in seg: band(.942,1.054,ang(a)+.35,ang(b)-.35,RE)
    if n:
        for v in range(10): x,y=P(.835 if v else .800,ang(v) if v else ang(0)-10); wide(str(v),x,y,.146,.142,.041,.030,WH)
        unit("x1000r/min",0,.808,.540,.054,WH,700)
    else:
        for v in range(11): x,y=P(.838 if v<10 else .745,ang(v) if v and v<10 else ang(0)-6 if v<10 else ang(10)+4.5); wide(str(v),x,y,.106,.138,.032,.024,WH)
        unit("x1000r/min",-.225,.600,.590,.054,WH,700)
elif CAR=="evo_tach":
    RE=lin(.80,.095,.040); LC=lin(.42,.44,.335)
    for i in range(71):
        a=ang(i/10)
        if i%10==0: tick(a,.930,1.060,.026,RE)
        elif i%5==0: tick(a,.975,1.060,.0120,RE)
        else: tick(a,.990,1.058,.0095,RE)
    band(.985,1.066,ang(7)+1.2,ang(8)-1.1,RE); band(.985,1.066,ang(8)+1.1,ang(9)-1.1,RE)
    for v in(8,9): tick(ang(v),.930,1.066,.022,RE)
    for v in range(10): x,y=P(.848 if v else .820,ang(v) if v else 250); helv(str(v),x,y,.116,None,RE,EU,500,"normal")
    helv("x1000r/min",-.329,-.300,.062,.495,RE,EU,500,"normal",edge=(RE,.002))
    # everything below is placed from the needle's pivot, which sits a little lower than the photo suggests
    q=[(.285,-.565),(.602,-.235),(.209,-.075),(.094,-.200)]
    def inside(x,y):
        s=[(q[(i+1)%4][0]-q[i][0])*(y-q[i][1])-(q[(i+1)%4][1]-q[i][1])*(x-q[i][0]) for i in range(4)]; return min(s)>0
    for j in range(60):
        for i in range(60):
            x,y=.08+i*.0125+(j%2)*.00625,-.58+j*.0095
            if inside(x,y): out.append('<circle cx="%.4f" cy="%.4f" r=".0036" fill="%s"/>'%(x,y,lin(.23,.026,.012)))
    bx,by,bw,bh=.444,-.130,.440,.385; r=.035
    path("M%.4f %.4fh%.4fq%.4f 0 %.4f %.4fv%.4fq0 %.4f %.4f %.4fh%.4fq%.4f 0 %.4f %.4fv%.4fq0 %.4f %.4f %.4fZ"%(bx+r,by,bw-2*r,r,r,r,bh-2*r,r,-r,r,-(bw-2*r),-r,-r,-r,-(bh-2*r),-r,r,-r),RE,.0085)
    for i,s in enumerate(("TARMAC","GRAVEL","SNOW")):
        y=by+.0625+i*.130; w=(.268,.262,.195)[i]; helv(s,bx+.150+w/2,y,.058,w,RE,EU,700,"normal")
        out.append('<circle cx="%.4f" cy="%.4f" r=".030" fill="%s"/>'%(bx+.066,y,lin(.30,.52,.055) if i==0 else lin(.022,.024,.024)))
    x0,y0,w,h=-.375,.455,.750,.345; r=.02
    path("M%.4f %.4fh%.4fv%.4fh%.4fZ"%(x0,y0,w,h,-w),lin(.10,.10,.075),.012,LC,'stroke-linejoin="round"')
    DK=lin(.020,.022,.016)
    def seven(c,x,y,w,h,t,sl=.06):
        on={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"fabc","8":"abcdefg","9":"abcdfg"}[c]; g=t*.36
        S=dict(a=(0,0,1,0),b=(1,0,1,.5),c=(1,.5,1,1),d=(0,1,1,1),e=(0,.5,0,1),f=(0,0,0,.5),g=(0,.5,1,.5))
        for k in on:
            a0,b0,a1,b1=S[k]; X=lambda u,v:x+(u-.5)*w-(v-.5)*h*sl; Y=lambda v:y+(v-.5)*h; p=(X(a0,b0),Y(b0)); s=(X(a1,b1),Y(b1)); l=math.dist(p,s); ux,uy=(s[0]-p[0])/l*g,(s[1]-p[1])/l*g
            line(p[0]+ux,p[1]+uy,s[0]-ux,s[1]-uy,DK,t)
    for i,c in enumerate("049379"): seven(c,-.285+i*.1145,y0+.262,.066,.098,.0165)
    for x,c in((.062,"3"),(.176,"1"),(.290,"8")): seven(c,x,y0+.097,.066,.098,.0165)
    out.append('<circle cx=".232" cy="%.4f" r=".0095" fill="%s"/>'%(y0+.146,DK))
    helv("TRIP",-.232,y0+.055,.048,.180,DK,EU,600,"normal"); path("M-.322 %.4fh.086v.068h-.086Z"%(y0+.098),DK,.007); helv("A",-.279,y0+.132,.042,None,DK,EU,600,"normal")
else:                                  # DeLorean: numbers outside the marks, all at .80
    Z=.80; RE=lin(.80,.085,.035); BL=lin(.16,.42,.68); f=lambda r:r*Z
    if CAR=="delorean_speed":
        for v in range(5,86,5): tick(ang(v),f(.925),f(1.075),f(.066 if v%10 else .026),WH)
        for v in range(5,86,10): x,y=P(f(1.225),ang(v)); helv(str(v),x,y,f(.152),f(.095 if v==5 else .200),RE if v==55 else WH)
        for v in range(20,141,20):
            a=ang(v/1.609344); tick(a,f(.842),f(.888),f(.042),BL); x,y={20:(-.689,.151),40:(-.684,-.307),60:(-.291,-.707),80:(.190,-.747),100:(.727,-.343),120:(.718,0),140:(.595,.412)}[v]; helv(str(v),f(x),f(y),f(.108),f(.120 if v<100 else .165),BL,wt=500)
        wheels(-.360,row(-.415,.445,6),"099022",.139,.150,True); wheels(.300,row(-.262,.308,4),"0008",.139,.150,True)
        helv("km/h",.02,f(.890),f(.095),f(.265),BL,wt=500); helv("MPH",.02,f(1.075),f(.100),f(.270),WH)
    else:
        for v in range(0,81,5): tick(ang(v),f(.925),f(1.075),f(.026 if v%10 else .066),RE if v>62 else WH)
        for v in range(0,81,10): x,y=P(f(1.250),ang(v)); helv(str(v),x,y,f(.158),f(.085 if v==0 else .195),RE if v>62 else WH)
        helv("RPM/100",0,f(1.000),f(.125),f(.640),WH)
if LAY and not DIG: __import__("json").dump(LAY,open("wheels_%s.json"%CAR,"w"))   # odometer first, then trip

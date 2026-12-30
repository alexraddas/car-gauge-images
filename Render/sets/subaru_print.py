# Subaru: positions are read off the straightened photos, 400 pixels to a dial radius
import atexit
WH,BK=lin(.80,.80,.76),lin(.0035,.0035,.0035); RI=lin(.80,.050,.022); PINK=lin(.72,.10,.34)
def px(u,v,rot=0):
    x,y=(u-605.5)/400,(v-454)/400; t=math.radians(rot); return x*math.cos(t)-y*math.sin(t),x*math.sin(t)+y*math.cos(t)
def slant(x,y,deg): out.append('<g transform="translate(%.5f %.5f) skewX(%.2f) translate(%.5f %.5f)">'%(x,y,-deg,-x,-y))
def end(): out.append("</g>")
def disc(x,y,r,c): out.append('<circle cx="%.5f" cy="%.5f" r="%.5f" fill="%s"/>'%(x,y,r,c))
def box(x,y,w,h,r,c,extra=""): out.append('<rect x="%.5f" y="%.5f" width="%.5f" height="%.5f" rx="%.5f" fill="%s" %s/>'%(x-w/2,y-h/2,w,h,r,c,extra))
def outside(r,c): out.append('<path fill-rule="evenodd" fill="%s" d="M-1.3 -1.7H1.3V1.7H-1.3ZM%.5f 0A%.5f %.5f 0 1 0 %.5f 0A%.5f %.5f 0 1 0 %.5f 0Z"/>'%(c,r,r,r,-r,r,r,r))
def sti(x,y,w,c):       # traced from a close-up of the 2001 and 2006 dials
    s=w/1010; out.append('<g transform="translate(%.5f %.5f) scale(%.7f) translate(-505 -190)" fill="none" stroke="%s" stroke-width="46" stroke-linejoin="miter">'%(x,y,s,c))
    for d in("M325 246H165Q66 236 66 160Q66 78 165 78H818L866 24H984L932 122","M150 160H492V368M150 160H375Q424 170 424 238Q424 328 335 328H14","M596 368V162H786L668 368","M892 158L772 368"): out.append('<path d="%s"/>'%d)
    end()
SEG={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"," ":""}
def lcd(s,x,y,h,c,pitch=.68,lw=.13):      # seven-segment digits centred on x
    w=h*.46; p=h*pitch; n=len(s.replace(".","")); X=x-p*(n-1)/2-w/2; k=h*lw; g=k*.35
    slant(x,y,5)
    for ch in s:
        if ch==".": disc(X-p+w+k*.9,y+h/2,k*.62,c); continue
        q={"a":(0,0,w,0),"g":(0,.5,w,.5),"d":(0,1,w,1),"f":(0,0,0,.5),"b":(w,0,w,.5),"e":(0,.5,0,1),"c":(w,.5,w,1)}
        for e in SEG[ch]:
            x0,y0,x1,y1=q[e]; y0=y-h/2+y0*h; y1=y-h/2+y1*h
            if y0==y1: line(X+x0+g,y0,X+x1-g,y1,c,k)
            else: line(X+x0,y0+g,X+x1,y1-g,c,k)
        X+=p
    end()
def nums(items,h,c,fam="Avenir Next",wt=500,rot=0,cap=.708,red=(),rc=None,w=None):
    for t,u,v in items: x,y=px(u,v,rot); helv(t,x,y,h,w.get(len(t)) if w else None,rc if t in red else c,fam,wt,"normal",cap)
def sq(items,h,dw,sv,sh,c,deg=12,red=(),rc=None,rot=0):       # wide squared italics
    for t,u,v in items:
        x,y=px(u,v,rot); n=len(t); slant(x,y,deg); text(t,x,y,dw*(n-.58*t.count("1"))+.26*dw*(n-1) if t!="1" else sv*2.1,h,sv,sh,rc if t in red else c,"bold",.30,.26,one=.42); end()
def marks(top,step,minor,mid,r1,r0,rm,rf,wM,wm,wf,c,red=1e9,rc=None):  # major every step, mid marks, fine marks from the second number on
    n=round((top-step)/minor)
    for i in range(n+1):
        v=step+i*minor; col=rc if v>=red-1e-6 else c; k=v/step; m=v/mid
        if abs(k-round(k))<1e-4: tick(ang(v),r0,r1,wM,col)
        elif abs(m-round(m))<1e-4: tick(ang(v),rm,r1,wm,col)
        else: tick(ang(v),rf,r1,wf,col)
def frame_d(c):          # GC8: round dial with a flat bottom in a black moulding
    a=121.8; d=arcd(1.112,-a,a)+"Q%.4f .628 .74 .628H-.74Q%.4f .628 %.4f %.4fZ"%(P(1.112,a)[0]-.05,-P(1.112,a)[0]+.05,*P(1.112,-a))
    out.append('<path fill-rule="evenodd" fill="%s" d="M-1.3 -1.7H1.3V1.7H-1.3Z%s"/>'%(c,d)); path(d,lin(.0012,.0012,.0012),.050)
DARK=[]      # (test on x,y arrays) -> no light there at night
def emit_fix():
    p="emit_%s.png"%CAR
    if os.environ.get("DIGIT") or not os.path.exists(p): return
    e=np.asarray(Image.open(p).convert("RGB")).astype(np.float32); h,w=e.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); x=(x/w-.5)*PLATE[0]; y=(y/h-.5)*PLATE[1]
    if CAR.startswith("sub_sti5"):       # white face: the lettering lights up, the face does not
        q=np.asarray(Image.open("print_%s.png"%CAR).convert("RGB")).astype(np.float32)/255; r_,g_,b_=q[...,0],q[...,1],q[...,2]
        redness=np.clip((r_-np.maximum(g_,b_)-.12)/.45,0,1)[...,None]; d=np.clip((.72-q.max(2))/.45,0,1)[...,None]
        e=255*(d*(1-redness)*np.float32((.34,.95,.45))+redness*np.float32((.95,.16,.10))); r=np.hypot(x,y); e[r>FACE-.006]=0
        for f in PANEL: m=f(x,y); e[m]=q[m]*255*np.float32((.42,.95,.50))
    for f in DARK: e[f(x,y)]=0
    Image.fromarray(np.clip(e,0,255).astype(np.uint8)).save(p)
atexit.register(emit_fix)
inbox=lambda cx,cy,w,h:(lambda x,y:(abs(x-cx)<w/2)&(abs(y-cy)<h/2))
PANEL=[]; FACE=1.09

if CAR in("sub_gc8_tach","sub_gc8_kmh"):
    frame_d(lin(.012,.012,.0125)); RD=lin(.80,.060,.030); DARK+=[lambda x,y:(np.hypot(x,y)>1.08)|(y>.60)]
    if CAR=="sub_gc8_tach":
        R=1.6; marks(8,1,.1,.5,1.060,.932,.970,1.010,.026,.021,.0065,WH); tick(ang(0),.932,1.060,.026,WH); tick(253.2,.975,1.060,.018,WH)
        for a in(255.5,257.8,260.1,262.4,264.6): tick(a,1.010,1.060,.0065,WH)
        tick(ang(8),.925,1.064,.030,lin(.004,.004,.004)); tick(ang(7.88),.968,1.060,.014,RD); tick(ang(8),.925,1.060,.022,RD); tick(ang(9),.925,1.060,.022,RD)
        band(.985,1.060,ang(8.07),ang(8.48),RD); band(.985,1.060,ang(8.52),ang(8.94),RD)
        nums([("0",324,625),("1",271,482),("2",293,337),("3",377,220),("4",499,141),("5",646,129),("6",783,179),("7",883,285),("8",938,414),("9",920,560)],.146,WH,"Helvetica Neue",500,R,.714)
        x,y=px(613,641,R); helv("x1000r/min",x,y,.070,.600,WH,"Helvetica Neue",500,"normal",.714)
    else:
        R=-1.6; marks(180,20,2,10,1.060,.932,.968,1.010,.026,.021,.0065,WH); tick(ang(0),.932,1.060,.026,WH); tick(252.6,.975,1.060,.018,WH)
        for a in(254.8,256.6): tick(a,1.010,1.060,.0065,WH)
        nums([("0",304,606),("20",290,507),("40",293,366),("60",370,242),("80",487,150),("100",640,128),("120",787,188),("140",870,301),("160",911,437),("180",888,577)],.138,WH,"Helvetica Neue",500,R,.714)
        x,y=px(817,657,R); helv("km/h",x,y,.070,.300,WH,"Helvetica Neue",500,"normal",.714)
        x,y=px(609,337,R); y0=y; box(x,y,.590,.126,.006,lin(.0016,.0016,.0016),'stroke="%s" stroke-width=".006"'%lin(.022,.022,.022)); DIM=lin(.62,.62,.59)
        for i,c in enumerate("196224"): X=x+(i-2.5)*.0965; helv(os.environ.get("DIGIT") or c,X,y,.090,None,DIM,"Helvetica Neue",700,"normal",edge=(DIM,.0055))
        for i in range(1,6): line(x+(i-3)*.0965,y-.058,x+(i-3)*.0965,y+.058,lin(.010,.010,.010),.004)
        if not os.environ.get("DIGIT"): __import__("json").dump([[[x+(i-2.5)*.0965,y,.0925,.116] for i in range(6)],[[*px(u,581,0),.088,.112] for u in(500,567,633,699)]],open("wheels_%s.json"%CAR,"w"))
        for i,u in enumerate((500,567,633,699)):
            X,Y=px(u,581,0); L_=i==3; box(X,Y,.092,.116,.004,lin(.60,.55,.40) if L_ else lin(.0016,.0016,.0016)); q=lin(.02,.02,.02) if L_ else DIM; helv(os.environ.get("DIGIT") or "0275"[i],X,Y,.088,None,q,"Helvetica Neue",700,"normal",edge=(q,.0055))
elif CAR in("sub_sti5_tach","sub_sti5_kmh"):
    INK,RD=lin(.012,.012,.013),lin(.74,.050,.028); outside(1.092 if CAR=="sub_sti5_tach" else 1.062,lin(.085,.082,.078)); FACE=1.092 if CAR=="sub_sti5_tach" else 1.062
    disc(0,0,FACE,lin(.68,.70,.71)); out.append('<circle r="%.4f" fill="none" stroke="%s" stroke-width=".022"/>'%(FACE+.008,lin(.004,.004,.004)))
    if CAR=="sub_sti5_tach":
        marks(9,1,.1,.5,1.082,.910,.955,1.012,.036,.032,.0125,INK,8,RD); tick(ang(0),.905,1.082,.034,INK); tick(234.6,.965,1.082,.028,INK)
        for a in(237.6,240.5,243.4,246.3): tick(a,1.012,1.082,.0125,INK)
        a0,a1=96.0,128.4
        for i in range(17): tick(a0+(a1-a0)*i/16,.655,.700,.0125,RD)
        g=lin(.095,.088,.082); c0,c1=P(1.092,214.9),P(1.092,145.1); path("M%.4f %.4fL-.375 .570Q-.345 .510 -.270 .520Q0 .548 .280 .520Q.350 .510 .385 .570L%.4f %.4fA1.092 1.092 0 0 1 %.4f %.4fZ"%(*c0,*c1,*c0),fill=g); PANEL+=[]; DARK+=[lambda x,y:(y>.495)&(np.abs(x)<.405+np.maximum(y-.53,0)*.70)]
        sq([("0",335,738),("1",306,567),("2",289,404),("3",357,253),("4",494,157),("5",656,140),("6",807,208),("7",903,341),("8",919,505),("9",851,655)],.132,.112,.027,.022,INK,10,("8","9"),RD)
        x,y=px(605,301); box(x,y,.626,.096,.048,INK); helv("x1000r/min",x,y,.060,.550,lin(.72,.73,.74),"Helvetica Neue",700,"normal"); DARK+=[inbox(x,y,.64,.11)]
        sti(*px(603,632),.350,PINK)
    else:
        marks(180,20,5,10,1.052,.915,.962,1.000,.031,.029,.018,INK); tick(ang(0),.900,1.052,.031,INK); tick(235.0,.965,1.052,.026,INK); tick(241.4,1.0,1.052,.018,INK)
        sq([("0",342,727),("20",318,558),("40",300,393),("60",370,242),("80",485,151),("100",649,121),("120",797,205),("140",886,338),("160",914,497),("180",908,642)],.124,.104,.026,.021,INK,10)
        x,y=px(603,289); box(x,y,.396,.104,.052,INK); helv("km/h",x,y,.066,.285,lin(.72,.73,.74),"Helvetica Neue",700,"normal"); DARK+=[inbox(x,y,.41,.12)]
        x,y=px(613,685); box(x,y,.862,.305,.040,INK); box(x,y,.835,.278,.030,lin(.26,.29,.17)); PANEL+=[inbox(x,y,.830,.273)]; DARK+=[lambda x,y,X=x,Y=y:(abs(x-X)<.44)&(abs(y-Y)<.16)&~((abs(x-X)<.415)&(abs(y-Y)<.1365))]; q=lin(.015,.018,.012); helv("ODO",x-.31,y-.065,.052,None,q,"Helvetica Neue",700,"normal"); lcd("6504",x+.13,y+.005,.165,q)
elif CAR in("sub_bug_tach","sub_wrx_tach","sub_wrx_mph"):
    SV=lin(.30,.31,.33); outside(1.125,SV); DARK+=[lambda x,y:np.hypot(x,y)>1.10]; RD=lin(.80,.055,.030); BG=lin(.004,.004,.004)
    if CAR!="sub_wrx_mph":
        bug=CAR=="sub_bug_tach"; r8=8 if bug else 7; R=0 if bug else -2.2
        marks(r8,1,.25,.5,1.078,.902,.962,.998,.028,.022,.0105,WH); tick(ang(0),.880,1.078,.022,WH); tick(238.4,.935,1.078,.016,WH); tick(244.5,1.0,1.078,.0105,WH)
        tick(ang(r8),.890,1.09,.034,BG)
        for v in range(r8,10): tick(ang(v),.895,1.076,.021,RD)
        for i in range((9-r8)*2): v=r8+i/2; band(.970,1.066,ang(v+(.06 if i%2==0 else .025)),ang(v+.5-(.06 if i%2 else .025)),RD)
        N=[("0",358,686),("1",298,568),("2",284,402),("3",355,260),("4",484,165),("5",650,146),("6",803,213),("7",903,350),("8",927,508),("9",862,690)] if bug else [("0",328,682),("1",285,541),("2",281,381),("3",364,234),("4",498,148),("5",664,136),("6",806,205),("7",908,332),("8",927,503),("9",863,680)]
        nums(N,.166 if bug else .156,WH,wt=500,rot=R); x,y=px(607,344) if bug else px(612,304,R); helv("x1000r/min",x,y,.070,.605,WH,"Avenir Next",600,"normal",.708)
        if bug:
            sti(*px(602,656),.388,PINK); x,y=px(608,245); disc(x,y,.074,lin(.05,.05,.05)); out.append('<radialGradient id="l" cx=".42" cy=".32"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>'%(lin(.62,.62,.62),lin(.20,.20,.20))); disc(x,y,.066,"url(#l)"); DARK+=[inbox(x,y,.16,.16)]
        else: x,y=px(592,724,R); helv("IMPREZA",x,y,.056,.600,lin(.52,.52,.50),"Helvetica Neue",500,"normal",.714)
    else:
        R=-2.2; marks(140,20,5,10,1.078,.905,.962,1.000,.028,.024,.012,WH); tick(ang(0),.895,1.078,.022,WH); tick(242.6,.955,1.078,.018,WH); tick(252.4,1.0,1.078,.012,WH)
        nums([("0",344,661),("20",293,490),("40",332,287),("60",482,154),("80",704,140),("100",857,275),("120",922,468),("140",864,652)],.164,WH,rot=R,w={2:.205,3:.243}); x,y=px(848,737,R); helv("MPH",x,y,.074,.212,WH,"Avenir Next",500,"normal",.708)
        for v in range(20,230,10): tick(ang(v/1.609344),.575 if v%20 else .560,.598,.0090,WH)
        nums([("20",420,525),("40",407,446),("60",423,363),("80",469,306),("100",544,261),("120",633,253),("140",705,286),("160",757,342),("180",793,415),("200",792,492),("220",760,569),("0",447,586)],.052,WH,wt=500,rot=R); x,y=px(506,594,R); helv("km/h",x,y,.056,.150,WH,"Avenir Next",600,"normal",.708)
        x,y=px(580,742,R); box(x,y,.700,.285,.018,lin(.002,.002,.002)); box(x,y,.672,.262,.012,lin(.42,.46,.36)); q=lin(.02,.022,.018); lcd("88240",x+.01,y+.040,.110,q); lcd("275.4",x+.05,y-.075,.072,q)
elif CAR in("sub_blob_tach","sub_blob_kmh","sub_hawk_tach"):
    outside(1.10,lin(.16,.16,.165)); DARK+=[lambda x,y:np.hypot(x,y)>1.09]; HK=CAR=="sub_hawk_tach"
    RI=lin(.82,.085,.055) if HK else lin(.80,.045,.028); RF=lin(.42,.022,.014)
    if CAR!="sub_blob_kmh":
        r8=7 if HK else 8
        if HK: marks(9,1,.25,.5,1.067,.920,.975,1.004,.026,.022,.0100,RI); tick(244.8,1.0,1.067,.0105,RI)
        else:
            marks(8,1,.1,.5,1.067,.920,.975,1.005,.026,.022,.0050,RF)
            for i in range(1,18): v=i/2; tick(ang(v),.920 if i%2==0 else .975,1.067,.026 if i%2==0 else .022,RI) if i>1 else None
            for a in(240.8,243.5,246.2,248.9): tick(a,1.005,1.067,.0050,RF)
        for v in(8.5,9): tick(ang(v),.920 if v==9 else .968,1.067,.026,RI)
        if HK:       # clear the thin quarter marks under the dotted band
            for v in(7.25,7.75,8.25,8.75): tick(ang(v),.99,1.08,.03,lin(.0082,.0082,.0080))
        for k in range((9-r8)*2):      # fine chequered block, five rows
            a,b=ang(r8+k/2)+1.6,ang(r8+k/2+.5)-1.6
            for i in range(11):
                for j in range(5): r=.978+j*.0195; tick(a+(b-a)*(i+.5)/11,r-.0068,r+.0068,.0145,RI)
        tick(ang(0),.905,1.067,.024,RI); tick(238.0,.950,1.067,.018,RI)
        N=[("0",330,657),("1",296,557),("2",288,387),("3",357,241),("4",493,145),("5",669,139),("6",820,214),("7",908,347),("8",925,497),("9",880,652)]; nums(N,.156,RI,wt=500)
        x,y=px(607,205); helv("x1000r/min",x,y,.060,.470,RI,"Avenir Next",600,"normal",.708); sti(*px(610,641),.388,lin(.62,.045,.17))
        x,y=px(605,301); out.append('<radialGradient id="l" cx=".5" cy=".42"><stop offset="0" stop-color="%s"/><stop offset=".6" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>'%((lin(.085,.040,.028),lin(.050,.022,.015),lin(.075,.035,.025)) if HK else (lin(.030,.028,.028),lin(.012,.011,.011),lin(.045,.042,.042)))); disc(x,y,.074 if HK else .066,"url(#l)")
        DARK+=[inbox(x,y,.16,.16)]      # shift light, off
    else:
        marks(180,20,2,10,1.062,.920,.970,1.002,.026,.022,.0050,RF)
        for v in range(20,190,10): tick(ang(v),.920 if v%20==0 else .970,1.062,.026 if v%20==0 else .022,RI)
        tick(ang(0),.905,1.062,.022,RI); tick(235.9,.955,1.062,.018,RI)
        for a in(238.6,241.4,244.1,246.8): tick(a,1.002,1.062,.0050,RF)
        nums([("0",341,640),("20",312,545),("40",295,402),("60",347,257),("80",479,152),("100",655,126),("120",812,208),("140",889,334),("160",911,478),("180",898,631)],.142,RI,wt=500,w={2:.195,3:.250}); x,y=px(602,242); helv("km/h",x,y,.078,.268,RI,"Avenir Next",500,"normal",.708)
        x,y=px(604,770); path("M%.4f %.4fH%.4fV%.4fQ%.4f %.4f %.4f %.4fZ"%(x-.368,y-.185,x+.368,y+.130,x,y+.255,x-.368,y+.130),fill=lin(.055,.030,.028)); lcd("175.5",px(646,0)[0],px(0,738)[1],.132,RI); lcd("178146",px(612,0)[0],px(0,803)[1],.098,RI,.94)
elif CAR in("sub_gr_tach","sub_gr_mph"):       # 2008 US car. Plain black face: a white fan in some photos is a long exposure of the needle sweep
    T=CAR=="sub_gr_tach"; RI=lin(.85,.092,.062); GY=lin(.42,.42,.41); GN=lin(.10,.62,.09); K0=lin(.0035,.0035,.0035)
    f=(lambda r:arcd(r,-152.5,152.5)+"Z") if T else (lambda r:"M0 %.4fA%.4f %.4f 0 1 1 -.0001 %.4fZ"%(-r,r,r,-r))
    def band(r1,r0,c): out.append('<path fill-rule="evenodd" fill="%s" d="%s%s"/>'%(c,f(r1),f(r0)))
    band(1.172,1.120,lin(.17,.175,.185)); path(f(1.166),lin(.50,.51,.53),.009); band(1.122,1.064,lin(.23,.012,.010)); path(f(1.118),lin(.10,.006,.005),.008)
    foot=math.cos(math.radians(27.5))*1.122; DARK+=[(lambda x,y:(np.hypot(x,y)>1.122)|(y>foot)) if T else (lambda x,y:np.hypot(x,y)>1.122)]     # metal rim is not lit
    a0,a1=(ang(0),ang(8)) if T else (ang(0),ang(160))
    path(arcd(1.040,a0-.5,a1+.5),RI,.019)
    def major(v,r0): tick(ang(v),1.028,1.052,.052,K0); tick(ang(v),r0,1.052,.024,RI)      # the line breaks at each long mark
    if T:
        q=lambda v:ang(v) if v>=1 else ang(0)+(ang(1)-ang(0))*v
        for i in range(1,80):
            v=i/10
            if i%10==0: continue
            if v>6.65: tick(q(v),.945,1.020,.013,RI)
            elif i%5==0: tick(q(v),.940,1.022,.017,RI)
        for v in range(0,7): tick(q(v+.25),1.000,1.022,.011,RI); tick(q(v+.75),1.000,1.022,.011,RI) if v<6 else None
        for v in range(0,9): major(v,.905)
        sq([("0",372,744),("1",313,605),("2",287,462),("3",308,315),("4",402,195),("5",552,137),("6",706,148),("7",831,229),("8",920,347)],.130,.118,.025,.021,RI,13)
        x,y=px(615,229); slant(x,y,12); helv("x1000r/min",x,y,.062,.510,RI,"Helvetica Neue",500,"normal"); end(); sti(*px(798,338),.325,lin(.80,.13,.42))
        x,y=px(613,338); disc(x,y,.062,lin(.035,.034,.033)); DARK+=[inbox(x,y,.15,.15)]     # shift light, off
        def lab(t,x,y,h,w,c): helv(t,x,y,h,w,c,"Avenir Next",600,"normal",.708)
        L=lambda *p:path("M"+"L".join("%.4f %.4f"%q for q in p),GY,.0085)
        lab("SI-DRIVE",.594,.275,.050,.265,GY); L((.270,.250),(.270,.280),(.435,.280)); L((.755,.280),(.960,.280))
        lab("C.DIFF",.416,.425,.050,.215,GY); L((-.010,.398),(-.010,.428),(.275,.428)); L((.555,.428),(.930,.428)); L((.416,.468),(.416,.512),(-.165,.512),(-.165,.556))
        lab("AUTO",.416,.350,.054,.225,GN); path("M.545 -.022H.525V.052H.545M.650 -.022H.670V.052H.650",GN,.011); tick_y=(-.018,.048); line(.5975,tick_y[0],.5975,tick_y[1],GN,.016)
        out.append('<ellipse cx=".5975" cy=".172" rx=".078" ry=".036" fill="none" stroke="%s" stroke-width=".011"/>'%GY); L((.510,.206),(.545,.196)); L((.685,.206),(.650,.196))
        path("M.5895 .078H.6055V.125H.6175L.5975 .170L.5775 .125H.5895Z",fill=GY)
        x,y=px(677,724); box(x,y,.890,.232,.022,lin(.02,.02,.02)); box(x,y,.868,.212,.016,lin(.29,.315,.27)); q=lin(.008,.008,.008); helv("ODO",x-.09,y-.066,.048,None,q,"Helvetica Neue",400,"normal"); lcd("1676",x+.24,y+.028,.100,q,.84); line(x-.21,y-.09,x-.21,y+.09,q,.007)
        for i in range(7): line(x-.415,y-.08+i*.026,x-.395,y-.08+i*.026,q,.010)
    else:
        q=lambda v:ang(v) if v>=20 else {0:ang(0),5:243.4,10:247.1,15:254.3}[v]
        for v in range(15,160,5): tick(q(v),.952,1.008,.013,RI) if v%10 else None
        for v in range(0,161,10):
            if v!=10: major(v,.930)
        tick(q(10),.930,1.040,.020,RI)
        sq([("0",325,650),("20",295,496),("40",315,329),("60",414,200),("80",575,132),("100",736,167),("120",863,274),("140",915,436),("160",880,615)],.122,.096,.021,.018,RI,13)
        path(arcd(.620,ang(5),ang(163)),RI,.0095)
        for v in range(10,265,10): tick(ang(v/1.609344),.585 if v%20 else .570,.620,.0080,RI)
        sq([("20",417,525),("40",409,460),("60",417,393),("80",448,335),("100",490,290),("120",555,252),("140",627,247),("160",694,268),("180",744,309),("200",778,364),("220",790,429),("240",795,494),("260",795,553)],.076,.054,.0115,.0105,RI,13)
        for t,u,v,h,w in(("km/h",775,597,.052,.170),("MPH",880,686,.072,.215)): x,y=px(u,v); slant(x,y,12); helv(t,x,y,h,w,RI,"Helvetica Neue",500,"normal"); end()
elif CAR in("sub_va_tach","sub_va_mph"):
    T=CAR=="sub_va_tach"; RI=lin(.95,.17,.035); BG=lin(.017,.0165,.0165); disc(0,0,1.055,BG)
    out.append('<circle r="1.100" fill="none" stroke="%s" stroke-width=".085"/>'%lin(.004,.003,.003))
    lo,hi=(ang(0)-26,ang(8)) if T else (ang(0)-26,ang(180))
    for i in range(480):
        a=lo+(hi-lo)*(i+.5)/480; s=.5+.28*math.sin(i*.42)+.22*math.sin(i*.171+1); q=lin(.055+.36*max(s,0)**1.5,.003,.004); band(1.064,1.128,a-.40,a+.40,q)
    out.append('<circle r="1.150" fill="none" stroke="%s" stroke-width=".030"/>'%lin(.42,.42,.43)); DARK+=[lambda x,y:np.hypot(x,y)>1.134]
    rd=.625 if T else .595; out.append('<circle r="%.3f" fill="%s" stroke="%s" stroke-width=".010"/>'%(rd,lin(.022,.0215,.0215),lin(.003,.003,.003)))
    def hol(x,y,a,L_,w=.030):
        t=math.radians(a); ux,uy=math.sin(t),-math.cos(t); nx,ny=-uy,ux; q=[(x+ux*s*L_/2+nx*k*w/2,y+uy*s*L_/2+ny*k*w/2) for s,k in((-1,-1),(1,-1),(1,1),(-1,1))]; path("M"+"L".join("%.4f %.4f"%p for p in q)+"Z",RI,.0085)
    if T:
        for i in range(1,68):
            v=i/10; a=ang(v)
            if i%10: tick(a,.948 if i%5==0 else 1.008,1.040,.0115 if i%5==0 else .0070,RI)
        for v in range(9): hol(*P(.992,ang(v)),ang(v),.105)
        path(arcd(.935,ang(6.55),ang(6.93)),RI,.0085); path(arcd(.935,ang(7.07),ang(7.93)),RI,.0085); path(arcd(1.032,ang(6.55),ang(7.93)),RI,.0085); tick(ang(6.55),.935,1.032,.0085,RI); tick(ang(7.5),.935,1.032,.012,RI)
        for i in range(1,28):
            v=6.55+i*.05
            if abs(v-7)>.06: tick(ang(v),.988,1.030,.0165,RI)
        sq([("0",279,455),("1",300,313),("2",407,182),("3",565,126),("4",734,153),("5",862,257),("6",930,408),("7",920,580),("8",818,713)],.118,.110,.0175,.0155,RI,11)
        sti(*px(612,267),.270,lin(.75,.045,.12)); x,y=px(612,332); slant(x,y,10); helv("x1000r/min",x,y,.056,.450,RI,"Helvetica Neue",400,"normal"); end()
        pv=(-.534,.265); M=[(221,556),(226,583),(245,631),(323,745),(374,787)]; LB=[("H",295,515),("C",420,711)]
    else:
        for v in range(10,180,5):
            if v%20: tick(ang(v) if v>=20 else {10:280.9,15:287.6}[v],.948 if v%10==0 else 1.008,1.040,.0115 if v%10==0 else .0075,RI)
        for v in range(0,181,20): hol(*P(.992,ang(v)),ang(v),.105)
        sq([("0",281,428),("20",303,317),("40",386,193),("60",520,125),("80",671,122),("100",803,189),("120",889,307),("140",918,455),("160",891,592),("180",812,711)],.104,.085,.0165,.0145,RI,11)
        path(arcd(.578,268,360+141.8),RI,.0085)
        for v in range(0,291,10): tick(ang(v/1.609344),.548 if v%20 else .528,.562,.0085,RI)
        sq([("0",412,433),("20",418,398),("40",438,352),("60",470,310),("80",507,278),("100",555,254),("120",617,252),("140",670,270),("160",709,299),("180",743,337),("200",763,384),("220",777,437),("240",775,487),("260",752,536),("280",721,580)],.062,.046,.0095,.0085,RI,11)
        for t,u,v,h,w in(("km/h",604,326,.054,.165),("MPH",795,760,.066,.195)): x,y=px(u,v); slant(x,y,10); helv(t,x,y,h,w,RI,"Helvetica Neue",400,"normal"); end()
        pv=(-.489,.260); M=[(218,526),(233,585),(265,647),(315,707),(371,762)]; LB=[("F",292,491),("E",414,688)]
    q0,q1=px(190,508),px(410,835); path("M%.3f %.3fL-.90 .135Q-.82 .16 -.80 .30Q-.72 .52 -.52 .66Q-.485 .70 -.485 .78L%.3f %.3f"%(*q0,*q1),lin(.003,.003,.003),.010)
    for u,v in M: x,y=px(u,v); hol(x,y,math.degrees(math.atan2(x-pv[0],pv[1]-y)),.105,.028)
    for t,u,v in LB: x,y=px(u,v); slant(x,y,10); helv(t,x,y,.072,None,RI,"Helvetica Neue",400,"normal"); end()
    disc(*pv,.150,lin(.003,.003,.003)); disc(pv[0],pv[1],.128,lin(.013,.013,.013))

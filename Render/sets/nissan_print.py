# Datsun and Nissan dials. Runs inside make_print_cars.py, drawn in measured units and scaled by U.
U=D.get("U",1); k=CAR[4:]; DIG=os.environ.get("DIGIT"); LAY=[]
WH,YE,RD,BK=lin(.78,.78,.73),lin(.84,.56,.030),lin(.72,.050,.040),lin(.0012,.0012,.0012)
out.append('<g transform="scale(%.4f)">'%U)
def num(s,x,y,h,dw,sv,sh,c=WH,rnd=.30,style="bold",slant=0,one=.36,gap=.0):     # squared stroke figures; dw = width of one digit, stroke included
    g=.24; a=[one if q=="1" else 1. for q in s]; n=len(s); sp=.24+gap; w=(dw-sv)*(sum(a)+sp*(n-1))+sv*n
    if slant: out.append('<g transform="translate(%.4f %.4f) skewX(%.1f)">'%(x,y,-slant)); x=y=0
    text(s,x,y,w,h,sv,sh,c,style,rnd,sp,one=one)
    if slant: out.append("</g>")
def slanted(s,x,y,h,w,c,slant,**f): out.append('<g transform="translate(%.4f %.4f) skewX(%.1f)">'%(x,y,-slant)); helv(s,0,0,h,w,c,**f); out.append("</g>")
def wheels(y,xs,s,w,h,last=None,div=False):                                     # last = colour of the tenths figure
    s=DIG*len(s) if DIG else s; LAY.append([[x*U,y*U,w*U,h*U] for x in xs])
    for i,(x,ch) in enumerate(zip(xs,s)):
        path("M%.4f %.4fh%.4fv%.4fh%.4fZ"%(x-w/2,y-h/2,w,h,-w),lin(.0035,.0035,.0035),.006,BK); c=last if last and i==len(s)-1 else WH
        helv(ch,x,y,h*.68,None if ch=="1" else w*.62,c,"Helvetica Neue",700,"normal",edge=(c,.0045))
    if div:
        for a,b in zip(xs,xs[1:]): line((a+b)/2,y-h*.42,(a+b)/2,y+h*.42,lin(.42,.42,.40),.006)
AN=dict(fam="Avenir Next Condensed",wt=500,stretch="normal")
def frame_(x0,x1,y,h): path("M%.4f %.4fH%.4fV%.4fH%.4fZ"%(x0,y-h/2,x1,y+h/2,x0),lin(.022,.022,.022),.012,BK)
def oilgauge(dy,r0,r1,col,num_,kg):                                             # marks point at the needle's pivot and end on the dial's own circle
    py=.40+dy
    for a,w,q in((-39,.027,0),(-25,.012,.6),(-12.5,.024,.25),(-2,.012,.6),(7.5,.027,0),(16.5,.012,.6),(24.5,.024,.25),(32,.012,.6),(39,.027,0)):
        t=math.radians(a); sx,sy=math.sin(t),math.cos(t); on=lambda R:-py*sy+math.sqrt(R*R-(py*sx)**2); s=r0+(r1-r0)*q; line(on(s)*sx,py+on(s)*sy,on(r1)*sx,py+on(r1)*sy,col,w)
    for s,x,y in(("0",-.455,.765),("4",.010,.805),("8",.455,.757)): num_(s,x,y+dy)
    kg(.300,.682+dy)
    out.append('<g transform="translate(-.010 %.4f) scale(1.35)">'%(.683+dy)); path("M-.036 -.010L.016 -.010L.054 -.026L.060 -.018L.026 .020L-.036 .020Z",col,.0075); path("M-.012 -.010L-.012 -.021M-.026 -.022L.002 -.022",col,.0065); path("M-.036 .002L-.058 -.010L-.060 -.020L-.036 -.008",col,.0065); path("M.066 -.010L.066 .006",col,.008); out.append("</g>")

if k=="240z_tach":
    for i in range(81):
        v=i/10
        if i%5: a=ang(v); tick(a,1.034,1.056,.020,WH)
    band(.940,1.020,ang(6.5),ang(7),YE); band(.940,1.020,ang(7),ang(8),RD)
    for i in range(17): tick(ang(i/2),.940,1.058,.040 if i%2==0 else .017,WH)
    for i,r in enumerate((.840,.815,.815,.830,.820,.800,.815,.830,.825)): x,y=P(r,ang(i)+(.5 if i<4 else 1)); num(str(i),x,y,.172,.092,.034,.024)
    num("1000",-.030,-.335,.120,.062,.018,.016); line(-.243,-.375,-.163,-.285,WH,.012); line(-.243,-.285,-.163,-.375,WH,.012); helv("rpm",.215,-.322,.125,.205,WH,**AN)
    GN=lin(.050,.066,.060)
    A=[(-.062,-.155),(-.046,-.078),(-.002,-.078),(-.002,.078),(-.046,.078),(-.062,.155),(-.162,.032),(-.162,-.032)]                       # turn signal windows
    for m in(1,-1): poly([(m*(x-.030),.765+y) for x,y in A],GN)
elif k=="240z_speedo":
    for v in range(0,161,10): tick(ang(v),.938,1.062,.046,WH)
    for v in range(15,160,10): tick(ang(v),.980,1.040,.042,WH)
    for v,r in zip(range(0,161,10),(.780,.815,.815,.830,.835,.820,.820,.825,.830,.820,.810,.800,.790,.795,.795,.790,.790)): x,y=P(r,ang(v)+{0:-1.3,10:4.0,20:3.6,30:2.4}.get(v,0)); num(str(v),x,y,.160,.082,.031,.022)
    frame_(-.315,.315,-.312,.150); wheels(-.312,(-.235,-.078,.078,.235),"5273",.108,.128,YE)
    wheels(.265,(-.222,-.111,0,.111,.222),"82314",.106,.128,div=True)
    path("M-.094 -.712H.094V-.676H-.094Z",fill=lin(.018,.050,.150))
    helv("mph",-.010,.615,.150,.235,WH,**AN)
    path("M-.170 .880H.170V.985H-.170Z",fill=lin(.085,.008,.008)); helv("BRAKE",0,.932,.052,.215,lin(.30,.10,.09))
elif k in("510_tach","510_speedo"):
    CR=lin(.70,.66,.55); F=dict(fam="DIN Condensed",wt=700,stretch="normal",cap=.712)
    path(arcd(.140,0,359.9)+"Z",CR,.012,lin(.0040,.0040,.0040))
    if k=="510_tach":
        for i in range(17): tick(ang(i/2),.938,1.062,.036 if i%2==0 else .016,WH)
        for i in range(9): x,y=P(.840,ang(i)); helv(str(i),x,y,.158,None,WH,**F)
        a0,a1=423.7,481.3
        for j in range(4): band(.635,.750,a0+j*3.9,a0+j*3.9+2.5,RD)
        band(.635,.750,a0+15.6,a1,RD)
        helv("x1000 rpm",0,.765,.074,.520,WH,"Helvetica Neue",600,"normal")
    else:
        for v in range(0,181,10): tick(ang(v),.942,1.058,.034 if v%20==0 else .017,WH)
        for v in range(0,181,20): x,y=P(.820 if v<120 else .800,ang(v)); helv(str(v),x,y,.158,None,WH,**F)
        frame_(-.350,.350,-.355,.215); wheels(-.355,(-.255,-.085,.085,.255),"0170",.150,.186,YE)
        frame_(-.350,.350,.330,.205); wheels(.330,(-.285,-.171,-.057,.057,.171,.285),"661079",.108,.180,div=True)
        helv("km/h",0,.775,.078,.290,WH,"Helvetica Neue",600,"normal")
elif k=="hako_tach":
    r0,r1=.885,1.115; Y2,R2=lin(.88,.50,.050),lin(.66,.030,.018)
    band(1.005,r1,ang(70),ang(75),Y2); band(1.005,r1,ang(75),ang(100),R2)
    for i in range(21): v=i*5; tick(ang(v),r0 if v%10==0 else .968,r1,.034 if v%10==0 else .017,WH)
    for v,r in zip(range(0,101,10),(1.285,1.285,1.290,1.300,1.300,1.290,1.285,1.300,1.310,1.290,1.360)): x,y=P(r,ang(v)); num(str(v),x,y,.215,.100,.0185,.0185,rnd=.24,one=.30,gap=.16)
    for a,c in((2.5,lin(.10,.27,.52)),(32.4,R2)): x,y=P(.820,a); out.append('<circle cx="%.4f" cy="%.4f" r=".027" fill="%s"/>'%(x,y,c))
    num("100",.060,.545,.165,.082,.0165,.0165,rnd=.24,one=.30,gap=.16); line(-.175,.470,-.110,.618,WH,.010); line(-.175,.618,-.110,.470,WH,.010)
    num("RPM",0,.875,.190,.100,.0195,.0195,rnd=.26); helv("BRAKE",0,1.300,.085,.270,WH,**AN)
    out.append('<circle cx="0" cy="1.500" r=".108" fill="%s" stroke="%s" stroke-width=".014"/>'%(lin(.33,.012,.010),BK))
elif k=="r33_tach":
    R3=lin(.74,.060,.040); b0,b1=.978,1.080
    band(b0,b1,ang(8),ang(10),R3)
    for i in range(51):
        v=i/5
        if v<8 and i%5: tick(ang(v),1.018,1.072,.0125,WH)
    for i in range(8): tick(ang(i),.938,1.072,.050,WH)
    for i in(8,9,10): tick(ang(i),.885,b1,.050 if i==9 else .050,R3)
    for a in(ang(8)+1.7,ang(9)-1.7,ang(9)+1.7,ang(10)-1.7): tick(a,b0-.01,b1+.005,.007,lin(.012,.012,.012))
    for i,r in enumerate((.790,.815,.810,.840,.840,.825,.820,.820,.830,.835,.800)): x,y=P(r,ang(i)); helv(str(i),x,y,.134,.188 if i==10 else None,WH,"Helvetica Neue",700,"normal")
    num("x1000r/min",.590,.185,.066,.062,.0125,.0125,style="thin",rnd=.34,one=.30)
    helv("GT",.510,.352,.066,.290,WH,"Helvetica Neue",900,"normal"); helv("R",.520,.462,.112,.272,R3,"Superclarendon",900,"normal",.70)
elif k=="r34_tach":
    R4=lin(.72,.085,.065)
    for i in range(51):
        v=i/5; c=R4 if v>=8 else WH; tick(ang(v),.930 if i%5==0 else .985,1.072,.040 if i%5==0 else .0135,c)
    for i in range(11): x,y=P((.815,.835,.840,.830,.835,.825,.825,.825,.840,.850,.825)[i],ang(i)); num(str(i),x,y,.152,.106,.0225,.0205,rnd=.36,slant=12)
    num("x1000r/min",.015,-.365,.088,.0655,.0130,.0130,style="thin",rnd=.36,slant=12,one=.30)
    oilgauge(.03,.905,1.020,WH,lambda s,x,y:num(s,x,y,.115,.082,.0165,.0155,rnd=.36,slant=12),lambda x,y:slanted("kg/cm²",x+.02,y,.050,.235,WH,12,wt=500,stretch="normal"))
elif k in("r34_nismo_black","r34_nismo_white"):
    W_=k.endswith("white"); CO=lin(.012,.012,.012) if W_ else lin(.80,.50,.105); R4=lin(.62,.028,.028) if W_ else lin(.80,.095,.050)
    if W_: path("M-.475 .575H.475L.640 .740L.655 .757A1 1 0 0 1 -.655 .757L-.640 .740Z",fill=lin(.0045,.0026,.0016))      # the oil gauge stays black
    b0,b1=.952,1.076; band(b0,b1,ang(9)+1.75,ang(10)-1.75,R4); band(b0,b1,ang(10)+1.75,ang(11)-1.75,R4)
    for i in range(46):
        v=i/5
        if i%5: tick(ang(v),.985 if v<8 else .965,1.072,.0125,R4 if v>8 else CO)
    for i in range(12):
        a=ang(i)
        tick(a,.930,1.072 if i<9 else b1,.036 if i<9 else .030,R4 if i>=8 else CO)
    for i in range(12):
        s=.80 if i<3 else 1; x,y=P((.850,.845,.840,.840,.850,.830,.820,.825,.835,.840,.825,.810)[i],ang(i)-(1.8 if i==0 else 0)); num(str(i),x,y,.136*s,.102*s,.0215 if s==1 else .0185,.0195 if s==1 else .0170,CO,rnd=.36)
    ink=lin(.012,.012,.012) if W_ else lin(.70,.70,.70); slanted("nısm",-.045,-.448,.071,.425,ink,8,fam="Helvetica Neue",wt=900,stretch="normal",cap=.523)
    out.append('<circle cx=".228" cy="-.446" r=".043" fill="%s"/>'%R4)
    num("x1000r/min",0,.350,.076,.0610,.0120,.0120,CO,style="thin",rnd=.36,one=.30)
    OC=lin(.80,.62,.40) if W_ else CO
    oilgauge(0,.862,.970,OC,lambda s,x,y:num(s,x,y,.118,.086,.0175,.0165,OC,rnd=.36),lambda x,y:helv("kg/cm²",x,y,.046,.240,OC,wt=500,stretch="normal"))
elif k=="r35_tach":
    R5=lin(.86,.070,.045); G=lin(.030,.030,.032)
    band(1.085,1.128,ang(0)-8,ang(8)+10,G)
    for i in range(64): v=i/8+.0625; band(.885,.912,ang(v)-1.05,ang(v)+1.05,G)
    band(.866,.886,ang(0),ang(8),G)
    def wedge(a,r0,r1,w0,w1,c):
        t=math.radians(a); s,q=math.sin(t),math.cos(t); poly([(r*s+d*q,-r*q+d*s) for r,d in((r0,-w0/2),(r0,w0/2),(r1,w1/2),(r1,-w1/2))],c)
    for i in range(33):
        v=i/4; c=R5 if v>=7 else WH
        if i%4==0: wedge(ang(v),.895,1.105,.022,.050,c)
        elif i%2==0: wedge(ang(v),.940,1.105,.018,.036,c)
        else: wedge(ang(v),1.020,1.105,.010,.013,c)
    for i in range(9): x,y=P(.780,ang(i)); helv(str(i),x,y,.143,None,WH,"Helvetica Neue",700,"normal")
    helv("x1000r/min",0,-.610,.054,.370,WH,"Helvetica Neue",600,"normal")
    AM=lin(.90,.23,.012); DK=lin(.012,.006,.003)
    path("M.095 .110H.885A.892 .892 0 0 1 .826 .336H-.120Z",lin(.040,.040,.042),.008,lin(.0025,.0025,.0025))                      # trip computer: a black strip and an amber screen
    path("M-.115 .350H.820A.892 .892 0 0 1 .540 .710H-.420Z",fill=AM)
    helv("42184",.640,.178,.066,None,AM,"Helvetica Neue",500,"normal"); helv("128.4",.640,.278,.066,None,AM,"Helvetica Neue",500,"normal"); helv("km",.355,.278,.050,None,AM,"Helvetica Neue",500,"normal")
    helv("OUTSIDE",.330,.418,.054,None,DK,"Helvetica Neue",600,"normal"); line(-.160,.468,.735,.468,DK,.006); helv("21°C",.330,.585,.120,None,DK,"Helvetica Neue",600,"normal")
    path("M-.060 .505L-.060 .610",DK,.030); out.append('<circle cx="-.060" cy=".630" r=".034" fill="%s"/>'%DK); path("M-.030 .530L.000 .530M-.030 .560L.000 .560M-.030 .590L.000 .590",DK,.008)
out.append("</g>")
if LAY and not DIG: __import__("json").dump([LAY[1],LAY[0]],open("wheels_%s.json"%CAR,"w"))      # odometer first, then trip: middle x, y, width, height

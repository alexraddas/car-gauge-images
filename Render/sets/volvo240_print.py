# Volvo 240 dials. Runs inside make_print_cars.py. Everything is drawn in measured units and scaled by U.
U=D["U"]; k=CAR[5:]; DIG=os.environ.get("DIGIT"); LAY=[]
WH,YE,OR,RD,BK=lin(.78,.78,.74),lin(.80,.66,.035),lin(.88,.27,.022),lin(.58,.050,.035),lin(.0012,.0012,.0012); CR=lin(.66,.58,.42); AM=lin(.70,.27,.045)
out.append('<g transform="scale(%.4f)">'%U)
R0,R1=.930,1.070
NB=dict(fam="Helvetica Neue",wt=700,stretch="condensed")                    # small print and km/h numbers
NL=dict(fam="Helvetica Neue",wt=500,stretch="normal")                       # the main numbers are lighter
def nums(vals,rs,angs,h,w,f=NL,special={}):                                 # w = width of a digit
    for v,r,a in zip(vals,rs,angs): x,y=P(r,a); s=str(v); helv(s,x,y,h,w*len(s) if f is NL else None,special.get(v,WH),**f)
def drum(y,h,win,xs,s,w,last=None):                                         # one long window with the wheels in it; last = (background, ink) of the tenths
    global LAY
    s=DIG*len(s) if DIG else s
    for x0,x1 in win: path("M%.4f %.4fH%.4fV%.4fH%.4fZ"%(x0,y-h/2,x1,y+h/2,x0),lin(.026,.026,.026),.010,BK)
    c=[]
    for i,(x,ch) in enumerate(zip(xs,s)):
        L=last if last and i==len(s)-1 else None; ww=w if not L or len(L)<3 else L[2]; hh=h-.012
        path("M%.4f %.4fh%.4fv%.4fh%.4fZ"%(x-ww/2,y-hh/2,ww,hh,-ww),lin(.0040,.0040,.0040) if not L else None,.006,L[0] if L else BK)
        ink=L[1] if L else WH; helv(ch,x,y,hh*.70,None if ch=="1" else min(ww*.74,hh*.52),ink,"Helvetica Neue",700,"normal",edge=(ink,.0060)); c.append([x*U,y*U,ww*U,hh*U])
    LAY.append(c)
def small(s,y,w,h,c=WH,x=0,f=NB): helv(s,x,y,h,w,c,**f)
MW,TW=.047,.0155
if k in("t7w","t7y","et7"):
    e=k=="et7"; r0,r1=(.935,1.065) if e else (.902,1.087)
    for i in range(0,12 if e else 11): tick(ang(i/2),r0,r1,(.058 if e else .050) if i%2==0 else (.022 if e else .017),WH)
    if e:
        band(.918,1.080,ang(6),ang(6.5),OR); band(.918,1.080,ang(6.5),ang(7),RD)
        nums(range(8),(1.257,1.220,1.262,1.256,1.244,1.265,1.248,1.243),(240.7,273.1,305.1,339.6,14.5,49.1,83.9,120.6),.300,.180)
        small("1/min x1000",.564,.680,.100); helv("VOLVO",0,.761,.118,.873,WH,"Superclarendon",900,"normal",.70)
    else:
        b0,b1=.905,1.090; w=.022; m=w/2
        if k=="t7w": band(b0+m,b1-m,ang(6),ang(7)-.6,WH)
        else: band(b0+m,b1-m,ang(6),ang(7)-.6,YE); tick(ang(6.5),b0,b1,w*.8,WH)
        path(arcd(b0+m,ang(5.5)+.6,ang(7)-.6)+arcd(b1-m,ang(7)-.6,ang(5.5)+.6,False)+"Z",WH,w); tick(ang(6),b0,b1,w*.8,WH)
        nums(range(8),(1.214,1.205,1.228,1.240,1.230,1.215,1.190,1.203),(239.2,266.4,301.1,337.4,13.6,51.6,86.0,121.4),.212,.130)
        small("1/min x1000",.955,.785,.106)
elif k=="clock":
    for h in range(12): tick(h*30,.900,1.100,.050 if h%3==0 else .019,WH)
    for s,x,y,w in(("12",0,-1.285,.250),("3",1.232,0,.142),("6",0,1.285,.142),("9",-1.232,0,.142)): helv(s,x,y,.238,w,WH,**NL)
    small("QUARTZ",.627,.460,.108,f=dict(fam="Helvetica Neue",wt=500,stretch="normal"))
else:
    odo=[-.5285+i*.2114 for i in range(6)]; KH=("km/h",)
    if k in("s200","l200","e200"):
        for v in range(20,201,10): tick(ang(v),R0,R1,MW if v%20==0 else TW,OR if v==50 and k!="l200" else WH)
        N=dict(l200=((1.227,1.222,1.234,1.232,1.205,1.210,1.257,1.249,1.270,1.236),(222.8,258.0,289.4,316.7,347.0,376.1,407.3,434.6,462.1,494.9)),
               s200=((1.237,1.222,1.217,1.237,1.213,1.232,1.264,1.252,1.267,1.225),(223.3,254.7,284.9,314.4,344.7,376.4,408.8,437.0,466.3,498.0)),
               e200=((1.237,1.238,1.248,1.250,1.212,1.227,1.300,1.247,1.243,1.321),(228.9,258.0,286.2,314.2,345.9,378.2,409.2,436.6,465.5,492.1)))[k]
        nums(range(20,201,20),*N,.182 if k!="e200" else .207,.112 if k!="e200" else .118)
        a={"l200":("K 24364",.877,.404),"s200":("r 0,585",.890,.293),"e200":("r 0,805",.881,.288)}[k]; small(a[0],a[1],a[2],.092)
        small("km/h",.704 if k=="e200" else 1.060,.305 if k=="e200" else .318,.125,f=NL)
    elif k in("s120","l120"):
        late=k=="l120"
        for v in list(range(0,121,10))+[55]: tick(ang(v),R0,R1,MW,OR if v==55 else WH)
        N=((1.230,1.219,1.233,1.193,1.238,1.250,1.221),(223.9,263.9,307.1,354.4,401.5,447.4,495.8)) if late else ((1.242,1.224,1.232,1.203,1.243,1.257,1.239),(224.6,260.8,306.2,354.7,402.1,449.6,498.5))
        nums(range(0,121,20),*N,.185,.119)
        for q in range(10,191,10):
            a=ang(q/1.609344)
            if q%20: x,y=P(.944,a); out.append('<circle cx="%.4f" cy="%.4f" r=".0165" fill="%s"/>'%(x,y,YE)); continue
            if q!=80: tick(a,R0,R1,.0150,YE)                                # the 80 mark is hidden by the 50 mph one
            x,y=P({140:.862}.get(q,.838 if q<140 else .820),a+{60:-2.3,140:1.5}.get(q,0)); helv(str(q),x,y,.104,None,YE,**NB)
        small("K 10042" if late else "r 0,980",.651,.348 if late else .309,.092); small("km/h",.850,.255,.105,YE); small("MPH",1.062,.296,.122)
    elif k in("s85","e85"):
        e=k=="e85"
        for v in[0]+list(range(15,86,5)): tick(ang(v),R0,R1,MW if v%10==5 or v==0 else TW,OR if v==55 else WH)
        N=((1.192,1.186,1.195,1.258,1.217,1.243,1.260,1.187,1.238),(224.7,245.2,277.2,313.3,350.0,385.8,422.7,459.0,492.2)) if e else ((1.244,1.212,1.231,1.242,1.200,1.222,1.233,1.194,1.233),(223.8,245.5,280.4,314.2,350.7,386.3,423.0,458.7,497.0))
        nums([0]+list(range(15,86,10)),*N,.205 if e else .182,.126 if e else .114,special={55:OR})
        Y=dict(zip((0,20,40,60,80,100,120,140),((.905,220.0),((.837,235.0) if e else (.850,238.2)),(.845,277.5),(.841,322.2),(.842,366.0 if e else 368.9),((.890,405.5) if e else (.845,407.2)),(.812,455.5),(.835,500.5 if e else 494.2))))
        for q,(r,a) in Y.items():
            if e or q!=0: x,y=P(r,a); helv(str(q),x,y,.108,None,YE,**NB)
            else: x,y=P(.800,225.3); helv("0",x,y,.108,None,YE,**NB)
            m=234.0 if q==20 else ang(q/1.609344)
            if q in(20,60,100,120) or e and q in(40,80): tick(m,.932,1.000,.0170,YE)
        if e: small("km/h",.757,.302,.118,YE); small("MPH",.915,.329,.135); small("r 0,980",1.209,.250,.072,x=1.090)
        else: small("r 0,980",.645,.309,.092); small("km/h",.865,.260,.105,YE); small("MPH",1.064,.302,.122)
    elif k=="e130":
        for v in range(10,131,5): tick(ang(v),R0,R1,.044 if v%10==0 else .017,WH)
        nums(range(10,131,10),(1.217,1.236,1.240,1.236,1.241,1.227,1.209,1.228,1.268,1.268,1.240,1.267,1.290),(228.1,251.5,273.0,295.3,316.1,338.8,361.9,385.0,408.6,429.9,452.1,473.2,493.8),.215,.110)
        small("m.p.h",.716,.280,.105); small("W 1,03",.878,.285,.105)
    if k[0]=="e":
        drum(-.415,.235,[(-.700,.700)],[-.600+i*.240 for i in range(6)],{"e85":"212857","e200":"257012","e130":"000001"}[k],.170)
        drum(.428,.235,[(-.545,.530)],[-.450,-.158,.134,.424],{"e85":"0652","e200":"8004","e130":"0005"}[k],.195,(CR,RD) if k=="e85" else (AM,BK if k=="e130" else RD))
    else:
        drum(-.395,.212,[(-.612,.600)],odo,{"s85":"200363","s120":"174681","s200":"215321","l120":"093603","l200":"000001"}[k],.152)
        if k[0]=="l": drum(.405,.190,[(-.335,.345)],[-.255,.012,.282,.550],"0000",.150,(CR,BK if k=="l120" else RD,.132))
        else: drum(.380,.225,[(-.465,.462)],[-.395,-.142,.115,.368],{"s85":"2761","s120":"3790","s200":"0000"}[k],.182,(CR,RD))
out.append("</g>")
if LAY and not DIG: __import__("json").dump(LAY,open("wheels_%s.json"%CAR,"w"))   # odometer first, then trip: middle x, y, width, height

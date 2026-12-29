"""VW Digifiz artwork. Writes dz_print.png (panel print), dz_seg.png (every LCD segment), dz_glow.png (what lights up at night),
_dz_windows.json for Blender and ../Resources/Gauge/digifiz.json (segment outlines the app uses as clip shapes, in units of the screen width).
Canvas is 600 x 780; the rev curve, digit shapes and labels are measured from photos, the rows are stacked to suit the watch."""
import json,math,os,subprocess
import numpy as np
from PIL import Image
W,H,Z=600,780,4; DX,DY=-40.5,65
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# --- rev bar edges measured off the photo (x, top, bottom)
M=np.array([(76.9,255.4,276),(98.3,243,263.2),(119.8,229.9,250.6),(141.2,217.3,237.6),(162.7,205,225.4),(184.1,192.8,213.2),(205.6,180.9,201.2),(227,169.3,189.6),(248.5,158,178.3),(269.9,147.4,167.6),(291.4,137.8,158),(312.8,129,148.9),
 (330.9,121.7,141.6),(352.4,114.2,133.6),(373.8,108,127),(395.3,102.6,121.4),(416.7,98.4,117),(438.2,95.4,113.8),(459.6,93.2,111.5),(481.1,91.8,110),(502.5,91,109),(524,90.6,108.4),(545.4,90.5,108),(604.4,90.5,107.8)])
def top(x): return np.interp(x,M[:,0],M[:,1])
def bot(x): return np.interp(x,M[:,0],M[:,2])
X=lambda v:78.2+65.6*v
smooth=lambda f,x:float(np.mean([f(np.clip(x+d,76.9,604)) for d in np.linspace(-14,14,15)])) if 95<x<585 else float(f(x))
def sh(p): return [(round(x+DX,2),round(y+DY,2)) for x,y in p]
rev=[]
for i in range(64):
    a,b=X(i/8)+.55,X((i+1)/8)-.55; rev.append(sh([(a,smooth(top,a)),(b,smooth(top,b)),(b,smooth(bot,b)),(a,smooth(bot,a))]))
# --- seven segments with rounded outer corners and mitred joints; order a b c d e f g
def digit(x,y,h):
    k=h/90; w,t,r,g,m=66*k,13*k,9*k,1.5*k,h/2; q=r*(1-math.sqrt(.5)); s=.72*g
    def arc(cx,cy,a,b,n=5): return [(cx+r*math.cos(math.radians(a+(b-a)*i/n)),cy+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
    A=[(q+s,q-s*.2)]+arc(r,r,240,270)+arc(w-r,r,270,300)+[(w-q-s,q-s*.2),(w-t-s,t),(t+s,t)]
    F=[(q-s*.2,q+s)]+arc(r,r,210,180)+[(0,m-6*k),(5*k,m-2.2*k),(t,m-t/2-1.6*k-s),(t,t+s)]
    B=[(w-a,b) for a,b in F]; E=[(a,h-b) for a,b in F]; C=[(w-a,h-b) for a,b in F]; D=[(a,h-b) for a,b in A]
    G=[(6.2*k+s,m),(t+s,m-t/2),(w-t-s,m-t/2),(w-6.2*k-s,m),(w-t-s,m+t/2),(t+s,m+t/2)]
    return [[(round(x+a,2),round(y+b,2)) for a,b in p] for p in(A,B,C,D,E,F,G)]
rect=lambda x,y,w,h:[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
speed=[digit(200+i*131.5,292,130) for i in range(3)]
clock=[digit(x,544,92) for x in(36,123,240,327)]; colon=[rect(212,570,10,10),rect(212,602,10,10)]
fuel=[digit(x,574,62) for x in(424,481)]
odo=[digit(166+i*46.4,664,49) for i in range(6)]
LX=[37+i*68.6 for i in range(8)]; lamp=lambda i:rect(LX[i],467,46,36)
# --- LCD windows: (outline, corner radius)
n=28; xs=[X(8*i/n) for i in range(n+1)]
bw=[(x,smooth(top,x)-3) for x in xs]+[(x,smooth(bot,x)+3) for x in xs[::-1]]; bw[0]=(bw[0][0]-3,bw[0][1]-1); bw[-1]=(bw[-1][0]-3,bw[-1][1]+1); bw[n]=(bw[n][0]+3,bw[n][1]); bw[n+1]=(bw[n+1][0]+3,bw[n+1][1])
def rr(x,y,w,h,r): return [(cx+r*math.cos(math.radians(a+15*i)),cy+r*math.sin(math.radians(a+15*i))) for cx,cy,a in((x+r,y+r,180),(x+w-r,y+r,270),(x+w-r,y+h-r,0),(x+r,y+h-r,90)) for i in range(7)]
win=[sh(bw),rr(190,283,377,148,11),rr(27,536,376,108,9),rr(416,566,122,78,8),rr(157,656,288,65,8)]
json.dump(win,open("_dz_windows.json","w"))
u=lambda P:[[round(a/W,5),round(b/W,5)] for a,b in P]
json.dump(dict(rev=[u(p) for p in rev],speed=[[u(p) for p in d] for d in speed],clock=[[u(p) for p in d] for d in clock],colon=[u(p) for p in colon],fuel=[[u(p) for p in d] for d in fuel],odo=[[u(p) for p in d] for d in odo],low=[u(lamp(2))],light=[u(lamp(5))]),open("../Resources/Gauge/digifiz.json","w"),separators=(",",":"))

def lin(*c): return "#"+"".join("%02x"%round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in c)
def poly(P,c): return '<polygon points="%s" fill="%s"/>'%(" ".join("%.2f,%.2f"%p for p in P),c)
def path(d,c="none",s=None,w=0,x=""): return '<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" %s/>'%(d,c,s or "none",w,x)
def txt(s,x,y,h,w,c,wt=500): return '<text x="%.2f" y="%.2f" text-anchor="middle" font-family="Helvetica Neue" font-weight="%d" font-size="%.2f" fill="%s"%s>%s</text>'%(x,y+h/2,wt,h/.714,c,' textLength="%.2f" lengthAdjust="spacingAndGlyphs"'%w if w else "",s)
def shot(body,f):
    open("_d.html","w").write('<meta charset=utf-8><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>'%(W*Z,H*Z,W,H,body))
    subprocess.run([CH,"--headless=new","--disable-gpu","--hide-scrollbars","--default-background-color=00000000","--window-size=%d,%d"%(W*Z,H*Z),"--virtual-time-budget=1500","--screenshot="+os.path.abspath("_d.png"),"file://"+os.path.abspath("_d.html")],stderr=subprocess.DEVNULL,timeout=120)
    im=Image.open("_d.png").convert("RGBA").crop((0,0,W*Z,H*Z)); a=im.getchannel("A")
    from PIL import ImageFilter
    c=Image.new("RGB",im.size); c.paste(im.convert("RGB"),(0,0),a.point(lambda v:255*(v>250)))
    for _ in range(3): g=c.filter(ImageFilter.MaxFilter(5)); g.paste(c,(0,0),a.point(lambda v:255*(v>250))); c=g
    c.putalpha(a); c.save(f); os.remove("_d.html"); os.remove("_d.png")
def icon_battery(x,y,c): return '<g transform="translate(%.1f %.1f)">'%(x,y)+path("M-13 -7H13V9H-13Z","none",c,2)+path("M-9 -7V-10H-4V-7M4 -7V-10H9V-7M-9 0H-4M4 0H9M6.5 -2.5V2.5","none",c,1.8)+"</g>"
def icon_beam(x,y,c): return '<g transform="translate(%.1f %.1f)">'%(x,y)+path("M1 -9H5Q14 -9 14 0Q14 9 5 9H1Q4 0 1 -9Z","none",c,2)+path("M-14 -4L-3 -8M-14 1.5L-2 -2.5M-14 7L-2 3M-12 11.5L-3 8.5","none",c,1.8)+"</g>"
# --- panel print
P_=lin(.42,.45,.36); R_=lin(.80,.045,.045); o=[]
ax=lambda x:smooth(bot,x)+10
o.append(path("M"+"L".join("%.2f %.2f"%p for p in sh([(x,ax(x)) for x in np.linspace(74.5,604,140)])),"none",P_,3.6))
for i in range(17):
    v=i/2; x=X(v); big=i%2==0; y=ax(x)
    if v<7: o.append(path("M%.2f %.2fV%.2f"%(x+DX,y+DY,y+DY+(11 if big else 7)),"none",P_,8.6 if big else 4.6))
o.append(poly(sh([(X(7),ax(X(7))+4),(604,ax(604)+4),(604,ax(604)+12),(X(7),ax(X(7))+12)]),R_))
for v in range(1,9): x=X(v); o.append(txt(str(v),x+DX+(1 if v<7 else -4),ax(x)+DY+(21.5 if v<7 else 22),15.5,None,P_))
o+=[txt("1/MIN×1000",119,356,13,107,P_),txt("KM/H",151,413,14,56,P_),txt("VDO",541,262,6.5,27,P_,700)]
for y in(451,519): o.append(path("M28 %d H572"%y,"none",lin(.40,.42,.40),1.3))
tint=[(.012,.026,.018),(.012,.026,.018),(.045,.014,.012),(.045,.020,.014),(.012,.016,.040),(.012,.030,.018),(.045,.012,.014),(.012,.020,.022)]
for i,c in enumerate(tint): o.append('<rect x="%.1f" y="467" width="46" height="36" rx="3" fill="%s"/>'%(LX[i],lin(*c)))
# VW badge: ring plus V over W
x,y,r=80,192,31; keep,o,P_0,P_=o,[],P_,'#ffffff'; o.append('<g transform="translate(%d %d)"><circle r="%.1f" fill="none" stroke="%s" stroke-width="1.4"/><circle r="25.2" fill="none" stroke="%s" stroke-width="5"/><clipPath id="c"><circle r="26"/></clipPath><g clip-path="url(#c)">'%(x,y,r-.7,P_,P_))
o.append(path("M-10.6 -26L0 -.8L10.6 -26","none",P_,5.4,'stroke-linejoin="miter"')+path("M-21.5 -17L-7.2 19L0 3L7.2 19L21.5 -17","none",P_,5.4,'stroke-linejoin="miter" stroke-miterlimit="8"')+"</g>"+"</g>")
shot("".join(o),"dz_logo.png"); o,P_=keep,P_0       # the badge is lit like the big digits, so it gets its own mask
o.append('<g transform="translate(556 607)">'+path("M-9 15V-13Q-9 -15 -7 -15H3Q5 -15 5 -13V15Z",P_)+path("M-6 -11H2V-3H-6Z","#050505")+path("M-11 15.5H7","none",P_,2)+path("M5 0H7.5Q9 0 9 2V9Q9 12 11 12Q13 12 13 9V-5L9 -10","none",P_,1.7)+"</g>")
shot("".join(o),"dz_print.png")
# --- lit segments: rows as at night, where the lower ones look yellower
G1,RR=lin(.52,.78,.20),lin(.80,.030,.035)
s=[poly(p,RR if i>=56 else G1) for i,p in enumerate(rev)]+[poly(p,G1) for d in speed for p in d]
G2=lin(.54,.74,.16); s+=[poly(p,G2) for d in clock+fuel+odo for p in d]+[poly(p,G2) for p in colon]
rl=lambda i,c:'<rect x="%.1f" y="467" width="46" height="36" rx="3" fill="%s"/>'%(LX[i],c)
s+=[rl(2,lin(.80,.030,.035)),icon_battery(LX[2]+23,485,lin(.95,.80,.62)),rl(5,lin(.12,.62,.16)),icon_beam(LX[5]+23,485,lin(.75,.95,.70))]
shot("".join(s),"dz_seg.png")
N1,N2,NR=lin(1,1,.62),lin(1,.66,.075),lin(1,.07,.06)
s=[poly(p,NR if i>=56 else N1) for i,p in enumerate(rev)]+[poly(p,N1) for d in speed for p in d]+[poly(p,N2) for d in clock+fuel+odo for p in d]+[poly(p,N2) for p in colon]
s+=[rl(2,lin(1,.06,.05)),icon_battery(LX[2]+23,485,lin(1,.85,.5)),rl(5,lin(.20,.90,.22)),icon_beam(LX[5]+23,485,lin(.9,1,.8))]
shot("".join(s),"dz_glow.png")
print("ok",len(rev),"rev segments")

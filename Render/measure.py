"""Finds the camera angle from marks read off a photo, so that a tilted picture still gives true positions.
from measure import Photo
p=Photo([(value,x,y),...],centre=(x,y),radius=pixels)      # pixel positions of scale marks, all at the same radius (the middle of the marks, radius 1)
p.step, p.zero   degrees per unit and angle of value 0;  p.rms  misfit in dial radii, good below .01
p.at(x,y)        true position in dial radii, x right, y down;  p.polar(x,y)  (radius, degrees clockwise from 12 o'clock)
Photo(...,linear=False) for an uneven scale: then only the roundness is used, and p.angles lists the true angle of every mark."""
import numpy as np
class Photo:
    def __init__(s,marks,centre,radius,linear=True):
        m=np.array(marks,float); s.c=np.array(centre,float); s.s=float(radius); q=(m[:,1:]-s.c)/s.s; v=m[:,0]; a=np.unwrap(np.arctan2(q[:,0],-q[:,1])); n=len(m)
        assert n>=(5 if linear else 6),"read more marks"
        k,b=np.polyfit(v,a,1) if linear else (0,0); x0=np.concatenate([[1,0,0,0,1,0,0,0],[k,b] if linear else a])
        def proj(x,X,Y): w=1+x[6]*X+x[7]*Y; return (x[0]*X+x[1]*Y+x[2])/w,(x[3]*X+x[4]*Y+x[5])/w
        def res(x):
            t=x[8]*v+x[9] if linear else x[8:]; X,Y=proj(x,np.sin(t),-np.cos(t))
            r=[X-q[:,0],Y-q[:,1],.03*np.array([x[1],x[3],x[0]-x[4],2*x[6],2*x[7]]),[.3*(x[1]-x[3])]]      # prefer a camera that looks straight on and level
            return np.concatenate(r+([] if linear else [.01*(t-a)]))
        x=x0; lam=1e-3
        for _ in range(400):
            r=res(x); J=np.stack([(res(x+e)-r)/1e-6 for e in np.eye(len(x))*1e-6],1); A=J.T@J; y=x+np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),-J.T@r)
            if (res(y)**2).sum()<(r**2).sum(): x=y; lam*=.5
            else: lam*=3
            if lam>1e12: break
        s.rms=float(np.sqrt((res(x)[:2*n]**2).mean())); s.H=np.linalg.inv(np.array([[x[0],x[1],x[2]],[x[3],x[4],x[5]],[x[6],x[7],1]]))
        t=x[8]*v+x[9] if linear else x[8:]; s.angles=[round(float(np.degrees(u))%360,2) for u in t]
        if linear: s.step=float(np.degrees(x[8])); s.zero=float(np.degrees(x[9]))%360
    def at(s,x,y): w=s.H@np.array([(x-s.c[0])/s.s,(y-s.c[1])/s.s,1]); return float(w[0]/w[2]),float(w[1]/w[2])
    def polar(s,x,y): X,Y=s.at(x,y); return float(np.hypot(X,Y)),float(np.degrees(np.arctan2(X,-Y)))%360

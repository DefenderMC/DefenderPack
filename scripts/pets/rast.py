"""A small drawer for boxes and for the polygons in wolf.txt. Those come out of the game itself, so they are not in here."""
import numpy as np
from PIL import Image
def load(p):
    d={};cur=None
    for l in open(p):
        if l.startswith('pose'): _,n,k=l.split(); cur=d[n]=[]
        else: cur.append([float(x) for x in l.split()])
    return {k:np.array(v).reshape(-1,4,5) for k,v in d.items()}
def cam(yaw,pitch):
    a,b=np.radians(yaw),np.radians(pitch); y=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); p=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); return p@y
def draw(things,size,scale,center,yaw,pitch,bg=(0,0,0,0),ss=2):
    """things: (quads[n,4,5] in blocks, texture RGBA array). Looks along -z of the camera."""
    W,H=size[0]*ss,size[1]*ss; s=scale*ss; img=np.zeros((H,W,4)); img[:]=np.array(bg)/255.; z=np.full((H,W),-1e9); R=cam(yaw,pitch); L=np.array([.35,.8,.5]); L/=np.linalg.norm(L)
    for q,t in things:
        th,tw=t.shape[:2]; T=t/255.
        for f in q:
            n=np.cross(f[1,:3]-f[0,:3],f[2,:3]-f[0,:3]); ln=np.linalg.norm(n)
            if ln<1e-9: continue
            n/=ln; lit=.62+.38*abs(n@L) if n@L>0 else .55+.12*abs(n[0]); lit=min(1,lit+.05)
            P=(f[:,:3]-np.array(center))@R.T; X=P[:,0]*s+W/2; Y=H/2-P[:,1]*s
            for tri in((0,1,2),(0,2,3)):
                x,y=X[list(tri)],Y[list(tri)]; x0,x1=max(int(x.min()),0),min(int(x.max())+2,W); y0,y1=max(int(y.min()),0),min(int(y.max())+2,H)
                if x0>=x1 or y0>=y1: continue
                d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
                if abs(d)<1e-9: continue
                gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); a=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d; b=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d; c=1-a-b
                m=(a>=-1e-6)&(b>=-1e-6)&(c>=-1e-6)
                if not m.any(): continue
                g=np.stack([a,b,c]); zz=np.tensordot(P[list(tri),2],g,1); uv=np.tensordot(f[list(tri),3:].T,g,1)
                tx=T[np.clip((uv[1]*th).astype(int),0,th-1),np.clip((uv[0]*tw).astype(int),0,tw-1)]
                v=z[y0:y1,x0:x1]; ok=m&(zz>v)&(tx[...,3]>.1); v[ok]=zz[ok]; o=img[y0:y1,x0:x1]; o[ok,:3]=tx[ok,:3]*lit; o[ok,3]=1
    im=Image.fromarray((np.clip(img,0,1)*255).astype('uint8')); return im.resize(size,Image.LANCZOS)
def tex(p): return np.array(Image.open(p).convert('RGBA')).astype(float)
def move(q,x=0,y=0,z=0,yaw=0,scale=1):
    q=q.copy(); q[...,:3]*=scale; a=np.radians(yaw); X=q[...,0]*np.cos(a)+q[...,2]*np.sin(a); Z=-q[...,0]*np.sin(a)+q[...,2]*np.cos(a); q[...,0]=X+x; q[...,1]+=y; q[...,2]=Z+z; return q
FULL=[(0,0),(1,0),(1,1),(0,1)]
def box(a,b,col=(128,128,128)):
    (x0,y0,z0),(x1,y1,z1)=a,b; f=[[(x0,y1,z1),(x1,y1,z1),(x1,y0,z1),(x0,y0,z1)],[(x1,y1,z0),(x0,y1,z0),(x0,y0,z0),(x1,y0,z0)],[(x0,y1,z0),(x0,y1,z1),(x0,y0,z1),(x0,y0,z0)],[(x1,y1,z1),(x1,y1,z0),(x1,y0,z0),(x1,y0,z1)],[(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],[(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)]]
    # winding: outward normals, so the light is right
    q=np.array([[list(p)+list(u) for p,u in zip(g[::-1],FULL[::-1])] for g in f]); return q,np.array([[list(col)+[255]]],float)

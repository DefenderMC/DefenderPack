"""Draws a scene of flat plates like the game does, for the pictures of the items."""
import math
import numpy as np
from PIL import Image
SS=2
v=lambda *a:np.array(a,float)
class Scene:
    def __init__(s): s.q=[]
    def poly(s,p,c,tex=None,uv=None,a=1,lit=True,back=None): s.q.append((np.array(p,float),c,tex,None if uv is None else np.array(uv,float),a,lit,back))
    def box(s,a,b,c,lit=True):
        (x,y,z),(X,Y,Z)=a,b
        for p in([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)],[(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(x,y,z),(x,y,Z),(x,Y,Z),(x,Y,z)],[(X,y,z),(X,y,Z),(X,Y,Z),(X,Y,z)],[(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],[(x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)]): s.poly(p,c,lit=lit)
    def pic(s,o,u,w,im,lit=False,a=1): o,u,w=v(*o),v(*u),v(*w); s.poly([o,o+u,o+u+w,o+w],None,np.asarray(im.convert('RGBA'),float),[(0,1),(1,1),(1,0),(0,0)],a,lit)
def render(sc,eye,at,fov,size):
    W,H=size[0]*SS,size[1]*SS; eye,at=v(*eye),v(*at); f=at-eye; f/=np.linalg.norm(f); r=np.cross(f,v(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,f); k=H/2/math.tan(math.radians(fov)/2)
    yy,xx=np.mgrid[0:H,0:W]; d=f+((xx-W/2)/k)[...,None]*r-((yy-H/2)/k)[...,None]*u; e=np.clip(d[...,1]/np.linalg.norm(d,axis=2)*1.7,0,1)[...,None]
    img=v(176,208,238)*(1-e)+v(92,146,216)*e; zb=np.full((H,W),1e9); sun=v(-.45,.8,-.4); sun/=np.linalg.norm(sun)
    def tri(P,q,a):
        nonlocal img
        (_,c,tex,_,alpha,lit,back)=q[:7]; pts=[]
        for i in range(len(P)):      # cut at the near plane
            A,B=P[i],P[(i+1)%len(P)]; da,db=(A[:3]-eye)@f-.06,(B[:3]-eye)@f-.06
            if da>0: pts.append(A)
            if da*db<0: pts.append(A+(B-A)*da/(da-db))
        for i in range(1,len(pts)-1):
            T=np.array([pts[0],pts[i],pts[i+1]]); R=T[:,:3]-eye; z=R@f; X=W/2+R@r/z*k; Y=H/2-R@u/z*k
            x0,x1=max(0,int(X.min())),min(W,int(X.max())+2); y0,y1=max(0,int(Y.min())),min(H,int(Y.max())+2)
            if x0>=x1 or y0>=y1: continue
            D=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if abs(D)<1e-9: continue
            gx,gy=xx[y0:y1,x0:x1]+.5,yy[y0:y1,x0:x1]+.5; a0=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D; a1=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D; a2=1-a0-a1
            iz=a0/z[0]+a1/z[1]+a2/z[2]; ok=(a0>=-1e-6)&(a1>=-1e-6)&(a2>=-1e-6)&(iz>0); Z=np.where(ok,1/np.where(iz>0,iz,1),1e9); ok&=Z<zb[y0:y1,x0:x1]
            if not ok.any(): continue
            w=np.stack([a0/z[0],a1/z[1],a2/z[2]],-1)[ok]*Z[ok][:,None]; I=w@T; n=np.cross(T[1,:3]-T[0,:3],T[2,:3]-T[0,:3]); n/=np.linalg.norm(n)+1e-12; s_=1 if n@(eye-T[0,:3])>0 else -1; n=n*s_
            al=np.full(len(I),alpha,float)
            if tex is not None:
                h,wd=tex.shape[:2]; t=tex[np.clip((I[:,4]*h).astype(int),0,h-1),np.clip((I[:,3]*wd).astype(int),0,wd-1)]; col=t[:,:3].copy(); al=al*t[:,3]/255
                if back is not None and s_*np.sign(back[1])>0: col[t[:,3]>250]=back[0]
            else: col=np.tile(np.array(c,float),(len(I),1))
            if lit:
                g=np.floor(I[:,:3]*16+1e-3); h_=np.sin(g@v(12.9898,78.233,37.719))*43758.5453; col=col*(.62+.42*max(0,n@sun)+.05*n[1])[...,None] if False else col*(.64+.42*max(0,n@sun)+.05*n[1]); col+=((h_-np.floor(h_))-.5)[:,None]*9
            if q[7]=='g': fog=np.clip((Z[ok]-40)/110,0,.75)[:,None]; col=col*(1-fog)+v(176,208,238)*fog
            sub=img[y0:y1,x0:x1]; zs=zb[y0:y1,x0:x1]; m=np.where(ok)
            if a: keep=(al>.02)&(al<.98); A_=al[keep][:,None]; i2=(m[0][keep],m[1][keep]); sub[i2]=sub[i2]*(1-A_)+col[keep]*A_
            else: keep=al>=.98; i2=(m[0][keep],m[1][keep]); sub[i2]=col[keep]; zs[i2]=Z[ok][keep]
    Q=[(*q,'g' if (abs(q[0]).max()>45) else '') for q in sc.q]; full=lambda q:np.hstack([q[0],q[3] if q[3] is not None else np.zeros((len(q[0]),2))])
    for q in Q:
        if q[4]>=.98: tri(full(q),q,False)
    for q in sorted([q for q in Q if q[4]<.98 or q[2] is not None and ((q[2][...,3]>5)&(q[2][...,3]<250)).any()],key=lambda q:-np.linalg.norm(q[0].mean(0)-eye)): tri(full(q),q,True)
    return Image.fromarray(np.clip(img,0,255).astype('uint8')).resize(size,Image.LANCZOS)

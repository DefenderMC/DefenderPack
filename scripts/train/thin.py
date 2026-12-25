"""Leaves out the faces of a model that nobody can ever see. From many points on each face it looks in many directions: a face stays if some look reaches a place where an eye can be.
It uses the game's rules: the back of a face is not drawn, and holes in a texture can be looked through."""
import math
import numpy as np
from PIL import Image
C={'north':[(1,1,0),(0,1,0),(0,0,0),(1,0,0)],'south':[(0,1,1),(1,1,1),(1,0,1),(0,0,1)],'east':[(1,1,1),(1,1,0),(1,0,0),(1,0,1)],'west':[(0,1,0),(0,1,1),(0,0,1),(0,0,0)],'up':[(0,1,0),(1,1,0),(1,1,1),(0,1,1)],'down':[(0,0,1),(1,0,1),(1,0,0),(0,0,0)]}
def corners(e,f):
    a,b=np.array(e['from'],float),np.array(e['to'],float); P=np.array([a+(b-a)*np.array(w) for w in C[f]])
    if 'rotation' in e:
        r=e['rotation']; g=math.radians(r['angle']); c,s=math.cos(g),math.sin(g); o=np.array(r['origin'],float); M=np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[r['axis']]); P=(P-o)@M.T+o
    return P
def thin(els,R,rooms=(),extra=(),n=5,looks=90):
    """rooms: boxes (from, to) in model units where an eye can be. Outside of the model it can be everywhere. extra: quads (4 corners) that hide things too."""
    al={}
    def alpha(t):
        if t not in al:
            im=Image.open(R+f'textures/item/train_{t}.png').convert('RGBA'); a=np.asarray(im)[...,3]
            al[t]=a[:im.width*3//2 if 'smoke' in t else im.width] if im.height>im.width and t.startswith('p_') else a
        return al[t]
    Q=[(i,f,corners(e,f),alpha(q['texture'][1:]),np.array(q['uv'])/16) for i,e in enumerate(els) for f,q in e['faces'].items()]
    O=[(P,a,u) for _,_,P,a,u in Q]+[(np.array(p,float),None,None) for p in extra]
    P0=np.array([p[0] for p,_,_ in O]); U=np.array([p[1]-p[0] for p,_,_ in O]); V=np.array([p[3]-p[0] for p,_,_ in O]); N=np.cross(V,U); L=np.linalg.norm(N,axis=1); N/=L[:,None]; UU,VV=(U*U).sum(1),(V*V).sum(1)
    holes=[]
    for p,a,u in O:
        if a is None: holes.append(False); continue
        h,w=a.shape; x=sorted((u[0]*w,u[2]*w)); y=sorted((u[1]*h,u[3]*h)); holes.append(bool((a[int(y[0]):max(int(y[0])+1,math.ceil(y[1])),int(x[0]):max(int(x[0])+1,math.ceil(x[1]))]<255).any()))
    allp=np.concatenate([p for _,_,p,_,_ in Q]); lo,hi=allp.min(0)-.05,allp.max(0)+.05
    k=np.arange(looks)+.5; z=1-2*k/looks; g=k*math.pi*(3-5**.5); D=np.stack([np.sqrt(1-z*z)*np.cos(g),z,np.sqrt(1-z*z)*np.sin(g)],1)
    s=np.linspace(.04,.96,n); keep=[]; X,Y=[q.ravel() for q in np.meshgrid(s,s)]
    def slab(o,d,a,b):
        with np.errstate(divide='ignore',invalid='ignore'): p,q=(a-o)/d,(b-o)/d
        return np.minimum(p,q).max(1),np.maximum(p,q).min(1)
    for j in range(len(Q)):
        pts=P0[j]+X[:,None]*U[j]+Y[:,None]*V[j]; nn=N[j]
        if holes[j]: a,u=O[j][1:]; h,w=a.shape; ok=a[np.clip(((u[1]+(u[3]-u[1])*Y)*h).astype(int),0,h-1),np.clip(((u[0]+(u[2]-u[0])*X)*w).astype(int),0,w-1)]>0; pts=pts[ok]
        d=D[D@nn>.05]; o=np.repeat(pts+nn*.004,len(d),0); r=np.tile(d,(len(pts),1)); hit=np.full(len(o),1e9)
        if not len(o): keep.append(False); continue
        dn=r@N.T; front=dn>1e-6                          # an eye out there looks at the front of that face
        t=np.where(front,((P0*N).sum(1)-o@N.T)/np.where(front,dn,1),1e9); t[t<1e-4]=1e9; t[:,j]=1e9
        ru=(o@U.T+t*(r@U.T)-(P0*U).sum(1))/UU; rv=(o@V.T+t*(r@V.T)-(P0*V).sum(1))/VV; t[(ru<0)|(ru>1)|(rv<0)|(rv>1)]=1e9
        for i in np.nonzero(holes)[0]:
            m=np.nonzero(t[:,i]<1e9)[0]
            if len(m): a,u=O[i][1:]; h,w=a.shape; see=a[np.clip(((u[1]+(u[3]-u[1])*rv[m,i])*h).astype(int),0,h-1),np.clip(((u[0]+(u[2]-u[0])*ru[m,i])*w).astype(int),0,w-1)]<255; t[m[see],i]=1e9
        hit=t.min(1); _,out=slab(o,r,lo,hi); ok=(out<hit).any()
        for a,b in rooms:
            if ok: break
            p,q=slab(o,r,np.array(a,float),np.array(b,float)); ok=((q>0)&(np.maximum(p,0)<np.minimum(q,hit))).any()
        keep.append(bool(ok))
    was=len(Q)
    for (i,f,_,_,_),yes in zip(Q,keep):
        if not yes: del els[i]['faces'][f]
    els[:]=[e for e in els if e['faces']]; return was,sum(keep)

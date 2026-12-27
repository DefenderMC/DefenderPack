"""Draws the finished model files of the lift, the way the game puts them: with the half turn that every item picture gets."""
import io,json,math,os,sys,zipfile
import numpy as np
from PIL import Image
from train.thin import corners
ro=lambda q:np.array([[1-2*(q[1]**2+q[2]**2),2*(q[0]*q[1]-q[2]*q[3]),2*(q[0]*q[2]+q[1]*q[3])],[2*(q[0]*q[1]+q[2]*q[3]),1-2*(q[0]**2+q[2]**2),2*(q[1]*q[2]-q[0]*q[3])],[2*(q[0]*q[2]-q[1]*q[3]),2*(q[1]*q[2]+q[0]*q[3]),1-2*(q[0]**2+q[1]**2)]])
class Pack:
    def __init__(s,zip=None,folder=None): s.z=zip and zipfile.ZipFile(zip); s.d=folder; s.m={}
    def read(s,n): return open(s.d+n,'rb').read() if s.d else s.z.read('assets/stalin/'+n)
    def model(s,n):
        if n not in s.m:
            m=json.loads(s.read(json.loads(s.read(f'items/lift_{n}.json'))['model']['model'].replace('stalin:','models/')+'.json')); s.m[n]=m['elements'],{k:np.asarray(Image.open(io.BytesIO(s.read('textures/'+v[7:]+'.png'))).convert('RGBA'),float) for k,v in m['textures'].items()}
        return s.m[n]
    def put(s,sc,n,at,turn,size,eye,half=True,light=None):
        """turn: a quaternion x y z w or None. light: (glow) -> colour, for the night."""
        E,tx=s.model(n); L=ro(turn) if turn is not None else np.eye(3); S=np.ones(3)*np.array(size,float); H=np.diag((-1.,1,-1)) if half else np.eye(3)
        for e in E:
            g=e.get('light_emission',0)
            for f,q in e['faces'].items():
                P=((corners(e,f)-8)/16@H.T)*S@L.T+np.array(at,float); n_=np.cross(P[1]-P[0],P[2]-P[0])
                if n_@(np.array(eye)-P[0])>=0: continue
                x=tx[q['texture'][1:]]; k=not g
                if light is not None:
                    n_=-n_/np.linalg.norm(n_); d=min(1,sum(max(0,n_@np.array(v)/np.linalg.norm(v)) for v in((.2,1,-.7),(-.2,1,.7)))*.6+.4); x=x.copy(); x[...,:3]*=light(g)*(1 if g else d); k=False
                u=np.array(q['uv'])/16; sc.poly(P,None,x,[(u[0],u[1]),(u[2],u[1]),(u[2],u[3]),(u[0],u[3])],lit=k)

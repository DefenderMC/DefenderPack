"""Draws a model file from the side, for the pictures of the items."""
import json,numpy as np
from PIL import Image
R='build/train/assets/stalin/'
def render(name,yaw,pitch,sc,size,extra=()):
    W,H=size; img=np.zeros((H,W,4),np.uint8); Z=np.full((H,W),-1e9); y,p=np.radians(yaw),np.radians(pitch)
    RM=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])@np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
    for nm,off,scl in ((name,(0,0,0),(1,1,1)),)+tuple(extra):
        m=json.load(open(R+f'models/item/{nm}.json')); tx={k:np.asarray(Image.open(R+'textures/'+v[7:]+'.png').convert('RGB')) for k,v in m['textures'].items()}
        for e in m['elements']:
            a,b=np.array(e['from'],float),np.array(e['to'],float)
            for f,fc in e['faces'].items():
                ax={'x':0,'y':1,'z':2}[{'north':'z','south':'z','east':'x','west':'x','up':'y','down':'y'}[f]]; hi=f in('south','east','up'); st=.45/sc
                U,V=[i for i in range(3) if i!=ax]; gu,gv=np.meshgrid(np.arange(a[U],b[U]+st/2,st),np.arange(a[V],b[V]+st/2,st)); P=np.zeros((gu.size,3)); P[:,ax]=b[ax] if hi else a[ax]; P[:,U]=gu.ravel(); P[:,V]=gv.ravel()
                fr=lambda i:(P[:,i]-a[i])/max(b[i]-a[i],1e-6)
                s,t={'north':lambda:(1-fr(0),1-fr(1)),'south':lambda:(fr(0),1-fr(1)),'east':lambda:(1-fr(2),1-fr(1)),'west':lambda:(fr(2),1-fr(1)),'up':lambda:(fr(0),fr(2)),'down':lambda:(fr(0),1-fr(2))}[f]()
                T=tx[fc['texture'][1:]]; n=T.shape[0]; uv=np.array(fc['uv'])/16*n; c=T[np.clip((uv[1]+t*(uv[3]-uv[1])).astype(int),0,n-1),np.clip((uv[0]+s*(uv[2]-uv[0])).astype(int),0,n-1)].astype(float)*{'up':1,'north':.86,'south':.86,'east':.65,'west':.65,'down':.5}[f]
                if 'rotation' in e:
                    o=np.array(e['rotation']['origin'],float); g=np.radians(e['rotation']['angle']); P=(P-o)@np.array([[1,0,0],[0,np.cos(g),-np.sin(g)],[0,np.sin(g),np.cos(g)]]).T+o
                q=((P-8)*scl+np.array(off)*16)@RM.T; X=(W/2+q[:,0]*sc).astype(int); Y=(H/2-q[:,1]*sc).astype(int); k=(X>=0)&(X<W)&(Y>=0)&(Y<H); X,Y,z,c=X[k],Y[k],q[k,2],c[k]
                o=np.argsort(z); X,Y,z,c=X[o],Y[o],z[o],c[o]; k=z>Z[Y,X]-1e-6; Z[Y[k],X[k]]=z[k]; img[Y[k],X[k],:3]=c[k]; img[Y[k],X[k],3]=255
    return Image.fromarray(img)

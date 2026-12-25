"""Draws the finished model files with the game's rules, for the pictures of the items: any angle, and the back of a face is not drawn."""
import json,os
import numpy as np
from PIL import Image
from train.arrow_car import U
R='build/train/assets/stalin/'
def add(sc,name,eye,off=(0,0,0),unit=U,mid=0,yo=0,yaw=0,zs=1):
    Q=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]])
    m=json.load(open(R+f'models/item/train_{name}.json')); tx={}
    for k,v in m['textures'].items():
        im=Image.open(R+'textures/'+v[7:]+'.png').convert('RGBA')
        if os.path.exists(R+'textures/'+v[7:]+'.png.mcmeta'): im=im.crop((0,0,im.width,im.width*3//2 if 'smoke' in v else im.width))
        tx[k]=np.asarray(im,float)
    C={'north':[(1,1,0),(0,1,0),(0,0,0),(1,0,0)],'south':[(0,1,1),(1,1,1),(1,0,1),(0,0,1)],'east':[(1,1,1),(1,1,0),(1,0,0),(1,0,1)],'west':[(0,1,0),(0,1,1),(0,0,1),(0,0,0)],'up':[(0,1,0),(1,1,0),(1,1,1),(0,1,1)],'down':[(0,0,1),(1,0,1),(1,0,0),(0,0,0)]}
    for e in m['elements']:
        a,b=np.array(e['from'],float),np.array(e['to'],float); M=np.eye(3); o=np.zeros(3)
        if 'rotation' in e:
            r=e['rotation']; g=np.radians(r['angle']); c,s=np.cos(g),np.sin(g); o=np.array(r['origin'],float); M=np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[r['axis']])
        for f,q in e['faces'].items():
            P=np.array([a+(b-a)*np.array(w) for w in C[f]]); P=(P-o)@M.T+o; P=((P-8)*unit*np.array([1,1,zs]))@Q.T+np.array(off)+np.array([0,yo,mid]); n=np.cross(P[1]-P[0],P[2]-P[0])
            if np.dot(n,np.array(eye)-P[0])>=0: continue  # this side faces away (corners go clockwise)
            u=np.array(q['uv'])/16; sc.poly(P,None,tx[q['texture'][1:]],[(u[0],u[1]),(u[2],u[1]),(u[2],u[3]),(u[0],u[3])],lit=not e.get('light_emission'))
def car(s,eye,kind,c,yaw,doors,flip=False):
    y=yaw+(np.pi if flip else 0); f=lambda x,z:np.array([x*np.cos(y)+z*np.sin(y),0,-x*np.sin(y)+z*np.cos(y)]); c=np.array(c,float); d=-1 if kind=='mid' else 0
    add(s,kind+('_open' if doors else '_shut'),eye,c,yaw=y)
    if doors:
        for n in('left','right'):
            for k,o in((0,-.97),(1,.97)): add(s,'leaf_'+n,eye,c+f(0,d+k+o),yaw=y)

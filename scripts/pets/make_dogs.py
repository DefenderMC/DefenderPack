"""python scripts/pets/make_dogs.py <old pack>.zip [<new pack>.zip]. Like make_pets.py it needs wolf.txt.
The bodies of the real dogs (DefenderPets 2). Only adds files, all names begin with pets_dog_ or dog_.
Every part of a dog is one model that turns around its middle (8,8,8), the same point as in Body.java. Numbers here are 16ths of a block, x to the left of the dog, y up, z to its nose."""
import hashlib,json,os,re,shutil,sys,zipfile; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE]
import numpy as np
import make_pets as mp
from make_pets import noise,mix,check
from PIL import Image
A='assets/stalin/'; SIZE=128
P=lambda *c:np.array(c,float)
# corners of each side and the way it looks, as the game counts them: first corner is the top left of the picture. In model space, where x and z are the other way round.
SIDES=dict(north=((1,1,0),(0,1,0),(0,0,0),(1,0,0)),south=((0,1,1),(1,1,1),(1,0,1),(0,0,1)),west=((0,1,0),(0,1,1),(0,0,1),(0,0,0)),east=((1,1,1),(1,1,0),(1,0,0),(1,0,1)),up=((0,1,0),(1,1,0),(1,1,1),(0,1,1)),down=((0,0,1),(1,0,1),(1,0,0),(0,0,0)))
LOOK=dict(north=(0,0,1),south=(0,0,-1),west=(1,0,0),east=(-1,0,0),up=(0,1,0),down=(0,-1,0))
class Atlas:
    def __init__(s): s.im=np.zeros((SIZE,SIZE,4)); s.x=s.y=s.row=0
    def room(s,w,h):
        if s.x+w>SIZE: s.x=0; s.y+=s.row; s.row=0
        assert s.y+h<=SIZE,'the picture is full'; at=(s.x,s.y); s.x+=w; s.row=max(s.row,h); return at
class Part:
    """name, where its middle is on the standing dog (for the colours), and its boxes"""
    def __init__(s,at,paint,atlas): s.at=P(*at); s.paint=paint; s.a=atlas; s.e=[]
    def copy(s): p=Part(s.at,s.paint,s.a); p.e=list(s.e); return p
    def box(s,c,size,tag,turn=None,skip=(),flat=None,tint=None):
        """turn: (axis, degrees, around)"""
        c,size=P(*c),P(*size); lo=8+P(-1,1,-1)*c-size/2; hi=lo+size; F={}
        for n,K in SIDES.items():
            if n in skip: continue
            C=[np.where(np.array(k)==1,hi,lo) for k in K]; w,h=np.linalg.norm(C[1]-C[0]),np.linalg.norm(C[3]-C[0]); W,H=max(1,int(np.ceil(w-.01))),max(1,int(np.ceil(h-.01)))
            if flat is not None: W=H=1
            x,y=s.a.room(W,H)
            for j in range(H):
                for i in range(W):
                    u,v=min(1,(i+.5)/max(w,.01)) if flat is None else .5,min(1,(j+.5)/max(h,.01)) if flat is None else .5; p=(C[0]+(C[1]-C[0])*u+(C[3]-C[0])*v-8)*P(-1,1,-1)
                    if flat is not None: col=flat
                    else: col=s.paint(tag,p+s.at,P(*LOOK[n]),p-c,size); k=1+.11*noise(x+i,y+j,3)+.05*noise((x+i)//2,(y+j)//2,7); col=[max(0,min(255,q*k)) for q in col]
                    s.a.im[y+j,x+i]=(*col,255)
            k=16/SIZE; e=.02; F[n]={'uv':[round((x+e)*k,4),round((y+e)*k,4),round((x+(w if flat is None else 1)-e)*k,4),round((y+(h if flat is None else 1)-e)*k,4)],'texture':'#0',**({'tintindex':tint} if tint is not None else {})}
        e={'from':[round(float(v),4) for v in lo],'to':[round(float(v),4) for v in hi],'faces':F}
        if turn: ax,g,o=turn; e['rotation']={'origin':[round(float(v),4) for v in 8+P(-1,1,-1)*P(*o)],'axis':ax,'angle':g if ax=='y' else -g}
        s.e.append(e); return s
INK=(30,26,28); WHITE=(250,250,250)
# ---- labrador
def lab_colour(tag,p,n,q,size):
    D,M,W,G=(206,156,88),(226,186,122),(246,222,176),(186,132,70); x,y,z=p
    if tag=='ear': return mix(G,D,.35*(q[1]>1))
    if tag=='snout': return mix(W,M,.25+.5*(n[1]>.5))
    if tag=='skull': return mix(M,W,.5) if n[2]>.5 and abs(x)<1.2 else mix(M,D,.35*(n[1]>.5)) if n[1]>-.5 else W
    if tag=='paw': return W
    if tag=='leg': return mix(W,M,(y-1)/5)
    if tag=='thigh': return mix(M,D,.2)
    if tag=='tail': return mix(D,W,.75*(n[1]<-.5)+.15*(q[2]<-2))
    if tag=='chest' and n[2]>.5: return mix(W,M,(y-9)/5)
    return W if n[1]<-.5 else mix(D,M,.3+.4*noise(int(x*2),int(z*2),5)) if n[1]>.5 else mix(W,mix(M,D,(y-9)/8),(y-7.2)/2.6)
def lab(a):
    N=lambda at:Part(at,lab_colour,a); m={}
    b=N((0,10.5,0)); m['body']=b
    b.box((0,.1,3.7),(7.6,7.8,6.6),'chest'); b.box((0,.45,-2.2),(6.8,6.7,6),'belly'); b.box((0,.3,-5.4),(7.2,6.8,3.4),'rump')
    b.box((0,1.7,6.4),(5.6,4.4,4),'neck',('x',-22.5,(0,2.4,6.2))); b.box((0,1.9,7.0),(6.1,1.5,4.2),'collar',('x',-22.5,(0,2.4,6.2)),flat=(255,255,255),tint=0); b.box((0,.3,9.2),(1.4,1.5,.5),'tag',('x',-22.5,(0,2.4,6.2)),flat=(240,196,72))
    m['body_armor']=armour(b,((0,.35,3.6),(8.4,8.1,6)),((0,.7,-2.2),(7.6,7.1,5.4)))
    for kind in('head','head_shut','head_pant'):
        h=N((0,13.7,7.2)); m[kind]=h
        h.box((0,2.9,2.4),(7,6.2,5.8),'skull'); h.box((0,.1,-.3),(5,3.4,2.4),'neck')
        h.box((0,2.1,6.6),(4.2,2.5 if kind=='head_pant' else 3.1,3.6),'snout') if kind!='head_pant' else h.box((0,2.4,6.6),(4.2,2.5,3.6),'snout')
        h.box((0,3.45,8.2),(2,1.3,1),'nose',flat=INK)
        if kind=='head_pant':
            h.box((0,.75,6.0),(3.5,.9,3.2),'snout',('x',12,(0,.9,4.8))); h.box((0,1.15,6.7),(1.9,.45,3.4),'tongue',('x',12,(0,.9,4.8)),flat=(236,120,132)); h.box((0,.35,8.35),(1.9,1.5,.45),'tongue',('x',12,(0,.9,4.8)),flat=(228,108,122))
        else: h.box((0,1.35,8.42),(.45,1.4,.1),'line',flat=(120,84,60)); h.box((0,.75,8.42),(2.6,.35,.1),'line',flat=(120,84,60))
        for s in(-1,1):
            if kind=='head_shut': h.box((s*2,3.3,5.33),(1.8,.4,.12),'eye',flat=(74,48,34))
            else: h.box((s*2,3.6,5.33),(1.7,1.9,.12),'eye',flat=INK); h.box((s*2,3.35,5.4),(1.1,1.1,.1),'eye',flat=(92,56,30)); h.box((s*2+.4,4.1,5.46),(.6,.6,.1),'eye',flat=WHITE)
            h.box((s*1.9,5.0,5.33),(1.6,.4,.2),'brow',flat=(198,146,82))
            h.box((s*3.8,3.1,2.3),(1.1,5.6,3.6),'ear',('z',s*12,(s*3.6,5.6,2.3)))
    t=N((0,13,-7)); m['tail']=t; t.box((0,0,-2),(2.3,2.3,4.6),'tail'); t.box((0,.05,-6.2),(1.9,1.9,4.2),'tail'); t.box((0,.1,-8.9),(1.4,1.4,1.4),'tail')
    f=N((2.2,7,4.7)); m['front']=f; f.box((0,-2.6,0),(2.7,6.8,2.8),'leg'); f.box((0,-6.35,.35),(3,1.3,3.5),'paw')
    r=N((2.2,7,-4.6)); m['back']=r; r.box((0,-.3,.2),(2.9,4.6,4),'thigh',('x',15,(0,1,0))); r.box((0,-4,-.7),(2.4,4.4,2.3),'leg',('x',-10,(0,-4,-.7))); r.box((0,-6.35,.1),(3,1.3,3.5),'paw')
    return m
def armour(b,*shells):
    """The body once more with the armour of a wolf on it: plates in the second colour of the item."""
    p=b.copy(); paint=p.paint
    def plate(tag,q,n,r,size): k=.62 if abs(r[1]+size[1]/2)<.9 and abs(n[1])<.5 else .74 if int(abs(r[2])*1.0+.5)%3==0 and abs(n[2])<.5 else 1.0-.12*(n[1]<.5); return (250*k,)*3
    p.paint=plate
    for c,s in shells: p.box(c,s,'plate',skip=('down',),tint=1)
    p.paint=paint; return p
def eyes(h,kind,x,y,z,iris,brow,wide=1.7,lid=(40,36,40)):
    for s in(-1,1):
        if kind=='head_shut': h.box((s*x,y-.3,z),(wide+.1,.4,.12),'eye',flat=lid)
        else: h.box((s*x,y,z),(wide,1.8,.12),'eye',flat=INK); h.box((s*x,y-.2,z+.07),(1.15,1.15,.1),'eye',flat=iris); h.box((s*x,y-.2,z+.12),(.5,.6,.1),'eye',flat=INK); h.box((s*x+.4,y+.5,z+.14),(.55,.55,.1),'eye',flat=WHITE)
        if brow: h.box((s*(x-.05),y+1.35,z),(1.5,.45,.2),'brow',flat=brow)
def mouth(h,kind,y,z,w,l,line):
    """y: top of the lower jaw, z: where it begins, w and l: how wide and long"""
    if kind=='head_pant':
        t=('x',13,(0,y+.1,z)); h.box((0,y-.35,z+l/2),(w*.84,.9,l*.92),'snout',t); h.box((0,y+.12,z+l/2+.6),(w*.46,.4,l),'tongue',t,flat=(236,120,132)); h.box((0,y-.6,z+l+1.05),(w*.46,1.4,.4),'tongue',t,flat=(228,108,122))
    else: h.box((0,y+.45,z+l+.02),(.4,1.1,.1),'line',flat=line); h.box((0,y-.05,z+l+.02),(w*.6,.32,.1),'line',flat=line)
# ---- husky
def husky_colour(tag,p,n,q,size):
    D,W,G=(80,90,108),(240,242,246),(128,138,154); x,y,z=p; dark=mix(D,G,.35+.5*noise(int(x*2),int(z*2),5))
    if tag in('snout','paw'): return W
    if tag=='ear': return D
    if tag=='pink': return (222,160,158)
    if tag=='skull': return mix(D,G,.2) if n[1]>.5 or n[2]<-.5 else W if n[1]<-.5 else (D if abs(q[0])<.9 and q[1]>-.6 or q[1]>1.9 else W) if n[2]>.5 else mix(W,D,(q[1]+1.6)/1.2)
    if tag=='leg': return mix(W,G,(y-5)/3)
    if tag=='thigh': return mix(W,D,(q[1]+1.2)/1.6)
    if tag=='tail': return mix(D,W,.9*(n[1]<-.5 or n[2]>.5))
    if tag=='tip': return mix(W,D,.8*(n[2]<-.5 or n[1]>.5))
    if tag in('chest','neck') and n[2]>.5: return W
    return W if n[1]<-.5 else dark if n[1]>.5 else mix(W,dark,(y-9.4)/1.5)
def husky(a):
    N=lambda at:Part(at,husky_colour,a); m={}; b=N((0,11,0)); m['body']=b; T=('x',-25,(0,2.4,5.9))
    b.box((0,.1,3.3),(8,8.2,6.6),'chest'); b.box((0,.5,-2.3),(7,6.8,5.8),'belly'); b.box((0,.3,-5.2),(7.4,7,3.2),'rump')
    b.box((0,1.9,6.0),(6.6,5.2,4),'neck',T); b.box((0,1.7,6.7),(7,1.5,4.2),'collar',T,flat=(255,255,255),tint=0); b.box((0,0,8.9),(1.4,1.5,.5),'tag',T,flat=(214,218,226))
    m['body_armor']=armour(b,((0,.4,3.2),(8.8,8.5,6)),((0,.75,-2.3),(7.8,7.2,5.2)))
    for kind in('head','head_shut','head_pant'):
        h=N((0,14.4,6.8)); m[kind]=h
        h.box((0,2.9,2.3),(7.4,6.2,5.6),'skull'); h.box((0,.1,-.3),(5.4,3.6,2.4),'neck')
        for s in(-1,1): h.box((s*3.6,1.4,1.9),(1.2,3.2,3.4),'snout')
        up=kind=='head_pant'; h.box((0,2.1 if up else 1.75,6.5),(3.6,2.2 if up else 2.9,3.6),'snout'); h.box((0,2.95,8.1),(1.7,1.2,.9),'nose',flat=INK); mouth(h,kind,.95 if up else .7,4.8,3.6,3.5,(120,122,132))
        eyes(h,kind,1.95,3.5,5.13,(110,196,240),None)
        for s in(-1,1): h.box((s*1.7,5.15,5.13),(1.1,.7,.2),'spot',flat=(240,242,246))
        for s in(-1,1): t=('z',-s*8,(s*2.4,6,2)); h.box((s*2.4,6.9,2),(2.7,2.2,1.3),'ear',t); h.box((s*2.4,8.6,2),(1.5,1.5,1.2),'ear',t); h.box((s*2.4,6.9,2.7),(1.4,1.7,.1),'pink',t)
    t=N((0,14,-6.6)); m['tail']=t; t.box((0,.6,-1),(3,3,3.4),'tail'); t.box((0,3.2,-1.6),(3.4,4.4,3.2),'tail'); t.box((0,5.6,-.3),(3.2,2.8,4),'tail'); t.box((0,4.9,2),(2.8,2.6,2),'tip')
    f=N((2.3,7.5,4.4)); m['front']=f; f.box((0,-2.9,0),(2.7,7.2,2.8),'leg'); f.box((0,-6.85,.35),(3,1.3,3.5),'paw')
    r=N((2.3,7.5,-4.4)); m['back']=r; r.box((0,-.4,.2),(3,5,4.2),'thigh',('x',15,(0,1,0))); r.box((0,-4.4,-.7),(2.4,4.6,2.3),'leg',('x',-10,(0,-4.4,-.7))); r.box((0,-6.85,.1),(3,1.3,3.5),'paw')
    return m
# ---- dachshund
def dachs_colour(tag,p,n,q,size):
    D,M,T=(110,56,34),(138,74,44),(196,124,72); x,y,z=p
    if tag=='ear': return mix((78,40,26),D,.3*(q[1]>1))
    if tag=='snout': return mix(T,M,.8*(n[1]>.5))
    if tag=='skull': return mix(M,D,.4*(n[1]>.5)) if n[1]>-.5 else T
    if tag=='paw': return T
    if tag=='leg': return mix(T,M,(y-1)/2)
    if tag=='thigh': return M
    if tag=='tail': return mix(D,M,.4*(n[1]<-.5))
    if tag=='chest' and n[2]>.5: return mix(T,M,(y-4.5)/3)
    return T if n[1]<-.5 else mix(D,M,.4+.4*noise(int(x*2),int(z*2),5)) if n[1]>.5 else mix(T,mix(M,D,(y-5)/6),(y-3.6)/1.4)
def dachs(a):
    N=lambda at:Part(at,dachs_colour,a); m={}; b=N((0,5.9,0)); m['body']=b; T=('x',-25,(0,1.6,7.4))
    b.box((0,0,5.2),(6,5.8,6.2),'chest'); b.box((0,.3,-1.4),(5.4,5,7.4),'belly'); b.box((0,.2,-6.6),(5.8,5.2,3.4),'rump')
    b.box((0,1.4,7.4),(4.4,4.2,4),'neck',T); b.box((0,1.4,8.1),(4.8,1.3,4),'collar',T,flat=(255,255,255),tint=0); b.box((0,.1,10.1),(1.2,1.3,.4),'tag',T,flat=(240,196,72))
    m['body_armor']=armour(b,((0,.3,5),(6.8,6.1,5.6)),((0,.55,-1.4),(6.2,5.4,7)))
    for kind in('head','head_shut','head_pant'):
        h=N((0,8.7,8.4)); m[kind]=h
        h.box((0,2.4,2.1),(5.4,5.1,5.2),'skull'); h.box((0,.1,-.3),(4.2,3.2,2.4),'neck')
        up=kind=='head_pant'; h.box((0,1.75 if up else 1.5,6.9),(2.9,1.9 if up else 2.4,5),'snout'); h.box((0,2.45,9.3),(1.5,1.1,.8),'nose',flat=INK); mouth(h,kind,.75 if up else .6,4.6,2.9,4.85,(74,40,26))
        eyes(h,kind,1.45,3.1,4.73,(70,38,20),(190,120,70),1.5,(44,24,16))
        for s in(-1,1): h.box((s*3.0,2.0,1.6),(1,6,3.3),'ear',('z',s*9,(s*2.8,4.8,1.6)))
    t=N((0,7.4,-8)); m['tail']=t; t.box((0,0,-1.8),(1.7,1.7,4),'tail'); t.box((0,.05,-5.2),(1.3,1.3,3.4),'tail'); t.box((0,.1,-7.7),(.9,.9,2),'tail')
    f=N((1.8,3.3,5.8)); m['front']=f; f.box((0,-1.1,0),(2.2,3.4,2.4),'leg'); f.box((0,-2.75,.35),(2.5,1.1,3),'paw')
    r=N((1.8,3.3,-6.1)); m['back']=r; r.box((0,.2,.2),(2.4,3.6,3.4),'thigh',('x',12,(0,.6,0))); r.box((0,-1.7,-.4),(2,2.2,2),'leg'); r.box((0,-2.75,.1),(2.5,1.1,3),'paw')
    return m
# ---- the puppy of the labrador, with its own shape
def pup_colour(tag,p,n,q,size):
    D,M,W,G=(218,172,106),(236,202,142),(250,230,190),(200,148,86); x,y,z=p
    if tag=='ear': return mix(G,D,.35*(q[1]>1))
    if tag=='snout': return mix(W,M,.25+.4*(n[1]>.5))
    if tag=='skull': return mix(M,W,.5) if n[2]>.5 and abs(x)<1 else mix(M,D,.35*(n[1]>.5)) if n[1]>-.5 else W
    if tag=='paw': return W
    if tag=='leg': return mix(W,M,(y-.8)/2)
    if tag=='thigh': return mix(M,D,.15)
    if tag=='tail': return mix(D,W,.7*(n[1]<-.5))
    if tag=='chest' and n[2]>.5: return mix(W,M,(y-3.6)/3)
    return W if n[1]<-.5 else mix(D,M,.35+.4*noise(int(x*2),int(z*2),5)) if n[1]>.5 else mix(W,mix(M,D,(y-4)/5),(y-3.3)/1.6)
def pup(a):
    N=lambda at:Part(at,pup_colour,a); m={}; b=N((0,5,0)); m['body']=b; T=('x',-20,(0,1.1,3))
    b.box((0,.1,1.7),(4.9,4.7,4),'chest'); b.box((0,-.1,-1.2),(5.1,4.7,2.6),'belly'); b.box((0,.1,-2.9),(4.7,4.5,2.2),'rump')
    b.box((0,1.1,3.2),(3.8,3.2,2.4),'neck',T); b.box((0,1.0,3.7),(4.2,1.1,2.6),'collar',T,flat=(255,255,255),tint=0); b.box((0,-.1,5.05),(1.1,1.1,.4),'tag',T,flat=(240,196,72))
    for kind in('head','head_shut','head_pant'):
        h=N((0,6.3,3.5)); m[kind]=h; up=kind=='head_pant'
        h.box((0,2.5,1.7),(6,5.3,4.9),'skull'); h.box((0,.2,-.5),(3.6,2.6,1.6),'neck')
        h.box((0,1.45 if up else 1.2,4.9),(3.2,1.7 if up else 2.2,1.9),'snout'); h.box((0,2.1,5.7),(1.5,1,.8),'nose',flat=INK); mouth(h,kind,.5 if up else .35,4.0,3.2,1.85,(120,84,60))
        eyes(h,kind,1.65,2.9,4.17,(92,56,30),None,1.7,(74,48,34))
        for s in(-1,1): h.box((s*1.6,4.45,4.17),(1.2,.35,.2),'brow',flat=(212,164,102)); h.box((s*3.3,2.5,1.5),(1,4.6,3.2),'ear',('z',s*14,(s*3.1,4.7,1.5)))
    t=N((0,6.5,-4)); m['tail']=t; t.box((0,0,-1.1),(1.5,1.5,2.6),'tail'); t.box((0,.05,-2.9),(1.1,1.1,1.2),'tail')
    f=N((1.6,2.7,2.3)); m['front']=f; f.box((0,-.8,0),(1.9,2.9,1.9),'leg'); f.box((0,-2.15,.3),(2.5,1.1,2.8),'paw')
    r=N((1.6,2.7,-2.3)); m['back']=r; r.box((0,.1,.1),(2.1,2.8,2.6),'thigh'); r.box((0,-1.3,-.2),(1.7,1.9,1.7),'leg'); r.box((0,-2.15,.2),(2.5,1.1,2.8),'paw')
    return m
def small(paint,leg,high,LEG,HIGH):
    """The colours of the grown dog on a puppy: leg and high of the puppy, then of the grown one."""
    def f(tag,p,n,q,size): y=p[1]; return paint(tag,P(p[0],y/leg*LEG if y<leg else LEG+(y-leg)/high*HIGH,p[2]),n,q*1.2,size)
    return f
def pup_legs(N,m,x,leg,z,z2,w,paw):
    f=N((x,leg,z)); m['front']=f; f.box((0,-(leg-1)/2+.4,0),(w,leg-.2,w),'leg'); f.box((0,.55-leg,.3),(paw,1.1,paw+.3),'paw')
    r=N((x,leg,z2)); m['back']=r; r.box((0,.2,.1),(w+.3,min(2.9,leg+.5),w+.8),'thigh'); r.box((0,-(leg-1)/2-.2,-.2),(w-.1,leg-.9,w-.1),'leg'); r.box((0,.55-leg,.2),(paw,1.1,paw+.3),'paw')
# ---- the puppy of the husky: a ball of fluff with its mask
def huskypup(a):
    N=lambda at:Part(at,small(husky_colour,2.9,4.8,7.5,7),a); m={}; b=N((0,5.3,0)); m['body']=b; T=('x',-20,(0,1.3,2.9))
    b.box((0,.1,1.6),(5.6,5.2,4.2),'chest'); b.box((0,0,-1.2),(5.3,5,2.6),'belly'); b.box((0,.2,-2.8),(5.4,5,2.5),'rump')
    b.box((0,1.3,3.0),(4.8,3.8,2.6),'neck',T); b.box((0,1.1,3.6),(5.1,1.1,2.8),'collar',T,flat=(255,255,255),tint=0); b.box((0,-.1,5.05),(1.1,1.1,.4),'tag',T,flat=(214,218,226))
    for kind in('head','head_shut','head_pant'):
        h=N((0,6.8,3.5)); m[kind]=h; up=kind=='head_pant'
        h.box((0,2.5,1.7),(6.2,5.3,4.9),'skull'); h.box((0,.2,-.5),(4,2.8,1.6),'neck')
        for s in(-1,1): h.box((s*3.05,1.2,1.5),(1.1,2.8,3),'snout')
        h.box((0,1.45 if up else 1.2,4.9),(3,1.7 if up else 2.2,1.9),'snout'); h.box((0,2.1,5.7),(1.4,1,.8),'nose',flat=INK); mouth(h,kind,.5 if up else .35,4.0,3,1.85,(120,122,132))
        eyes(h,kind,1.65,2.9,4.17,(110,196,240),None,1.7)
        for s in(-1,1): h.box((s*1.4,4.4,4.17),(1,.6,.2),'spot',flat=(240,242,246))
        for s in(-1,1): t=('z',-s*14,(s*2,5.1,1.5)); h.box((s*2.1,5.8,1.5),(2.2,1.7,1.2),'ear',t); h.box((s*2.1,7,1.5),(1.2,1,1.1),'ear',t); h.box((s*2.1,5.8,2.15),(1.1,1.2,.1),'pink',t)
    t=N((0,7,-3.9)); m['tail']=t; t.box((0,.4,-.6),(2.1,2.1,2.2),'tail'); t.box((0,1.9,-.9),(2.3,2.2,2.2),'tail'); t.box((0,2.6,.5),(1.9,1.8,1.4),'tip')
    pup_legs(N,m,1.7,2.9,2.3,-2.3,2,2.6); return m
# ---- the puppy of the dachshund: already long and low
def dachspup(a):
    N=lambda at:Part(at,small(dachs_colour,1.7,3.7,3.3,5.2),a); m={}; b=N((0,3.55,0)); m['body']=b; T=('x',-20,(0,1,4.1))
    b.box((0,0,2.7),(4.4,4.1,4),'chest'); b.box((0,-.05,-.9),(4.2,3.8,3.8),'belly'); b.box((0,.05,-3.8),(4.3,3.9,2.4),'rump')
    b.box((0,1,4.2),(3.4,2.9,2.4),'neck',T); b.box((0,.95,4.7),(3.7,1,2.5),'collar',T,flat=(255,255,255),tint=0); b.box((0,0,6),(1,1,.4),'tag',T,flat=(240,196,72))
    for kind in('head','head_shut','head_pant'):
        h=N((0,4.85,4.6)); m[kind]=h; up=kind=='head_pant'
        h.box((0,2.2,1.5),(5.2,4.6,4.3),'skull'); h.box((0,.2,-.4),(3.2,2.4,1.5),'neck')
        h.box((0,1.35 if up else 1.1,5),(2.5,1.5 if up else 2,3),'snout'); h.box((0,1.9,6.4),(1.3,.9,.7),'nose',flat=INK); mouth(h,kind,.5 if up else .35,3.6,2.5,2.9,(74,40,26))
        eyes(h,kind,1.4,2.7,3.67,(70,38,20),(190,120,70),1.5,(44,24,16))
        for s in(-1,1): h.box((s*2.85,1.8,1.2),(.9,4.9,2.9),'ear',('z',s*12,(s*2.7,4.2,1.2)))
    t=N((0,4.55,-5)); m['tail']=t; t.box((0,0,-1),(1.3,1.3,2.4),'tail'); t.box((0,.05,-2.8),(.9,.9,1.4),'tail')
    pup_legs(N,m,1.4,1.7,3.2,-3.4,1.7,2.1); return m
DOGS=dict(lab=lab,husky=husky,dachs=dachs,pup=pup,huskypup=huskypup,dachspup=dachspup)
# The wolf with the fur of a dachshund: for the moment before it has its body, and when bodies are turned off.
def dachs_wolf():
    old=mp.fur; mp.EYES['dachshund']=(92,52,28)
    def fur(kind,p,n,part,baby):
        if kind!='dachshund': return old(kind,p,n,part,baby)
        low=p[1]/(9 if baby else 13); D,M,T=(104,52,32),(134,72,44),(190,118,68)
        return T if part=='snout' else (74,38,26) if part=='ear' else mix(T,M,low*2) if part=='leg' else D if part=='tail' else T if n[1]<-.5 else mix(M,D,(low-.5)*2)
    mp.fur=fur; import io; out={}
    for b in(False,True):
        for m in('wild','tame','angry','sleep'): im=mp.shut(mp.skin('dachshund','wild',b),b) if m=='sleep' else mp.skin('dachshund',m,b); f=io.BytesIO(); im.save(f,'PNG'); out[A+f"textures/entity/pets/dachshund_{m}{'_baby' if b else ''}.png"]=f.getvalue()
    mp.fur=old; return out
def make():
    out={}
    for k,f in DOGS.items():
        a=Atlas(); m=f(a); import io; b=io.BytesIO(); Image.fromarray(a.im.astype('uint8'),'RGBA').save(b,'PNG'); out[A+f'textures/item/pets_dog_{k}.png']=b.getvalue()
        for n,p in m.items():
            i=f'pets_dog_{k}_{n}'; out[A+f'models/item/{i}.json']=json.dumps({'textures':{'0':f'stalin:item/pets_dog_{k}','particle':f'stalin:item/pets_dog_{k}'},'elements':p.e}).encode()
            out[A+f'items/{i}.json']=json.dumps({'model':{'type':'minecraft:model','model':f'stalin:item/{i}',**({'tints':[{'type':'minecraft:custom_model_data','index':0,'default':10631458},{'type':'minecraft:custom_model_data','index':1,'default':10981002}][:2 if n=='body_armor' else 1]} if n.startswith('body') else {})}}).encode()
    import io
    # The wolf below is shown with nothing on it.
    for n,s in(('',(64,32)),('_baby',(32,32))): b=io.BytesIO(); Image.new('RGBA',s).save(b,'PNG'); out[A+f'textures/entity/pets/dog_none{n}.png']=b.getvalue()
    
    if 'dachs' in DOGS: out.update(dachs_wolf())
    return out
if __name__=='__main__':
    z=zipfile.ZipFile(sys.argv[1]); was={n:z.read(n) for n in z.namelist() if not n.endswith('/')}; new=make(); assert not set(new)&set(was),'a file of the old pack has this name'; assert all(re.fullmatch(A+r'((items|models/item|textures/item)/pets_dog_\w+\.(json|png)|textures/entity/pets/(dog|dachshund)_\w+\.png)',n) for n in new); al={**was,**new}; check(al,new)
    shutil.rmtree(HERE+'/dogs',ignore_errors=True)
    for n,d in new.items(): os.makedirs(os.path.dirname(f'{HERE}/dogs/{n}'),exist_ok=True); open(f'{HERE}/dogs/{n}','wb').write(d)
    open(HERE+'/added-files-2.txt','w',newline='\n').write('\n'.join(sorted(new))+'\n'); print(len(new),'new files,',sum(map(len,new.values()))//1024,'KB')
    if len(sys.argv)>2:
        out=sys.argv[2]; assert not os.path.exists(out),'that pack exists already'
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as o:
            for n in sorted(al): o.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),al[n],zipfile.ZIP_DEFLATED)
        b=open(out,'rb').read(); now=zipfile.ZipFile(out); assert all(now.read(n)==d for n,d in was.items()); print('all',len(was),'old files are the same,',len(al),'now; sha1',hashlib.sha1(b).hexdigest())

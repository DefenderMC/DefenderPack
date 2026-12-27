"""Faces that no one can ever see, because solid cubes of the same model cover them. faces.py in.zip -> counts"""
import zipfile,io,json,sys; from PIL import Image; import numpy as np
AX={'west':(0,0),'east':(0,1),'down':(1,0),'up':(1,1),'north':(2,0),'south':(2,1)}
def texs(m,read,seen=()):
    t={}; q=m
    while q is not None:
        for k,v in q.get('textures',{}).items(): t.setdefault(k,v if isinstance(v,str) else v.get('sprite'))
        p=q.get('parent'); q=read(p) if p else None
    return t
def opaque(e,t,pic):
    for f in e.get('faces',{}).values():
        k=f['texture']; n=0
        while k and k.startswith('#') and n<9: k=t.get(k[1:]); n+=1
        a=pic(k)
        if a is None: return False
        h,w=a.shape; h0=h; u=f.get('uv')
        if u is None: r=a
        else:
            fr=w if h%w==0 and h>w and pic(k,True) else h
            x=sorted((u[0]*w/16,u[2]*w/16)); y=sorted((u[1]*fr/16,u[3]*fr/16)); r=a[:, int(np.floor(x[0]+1e-6)):max(int(np.ceil(x[1]-1e-6)),int(x[0])+1)]
            r=r[int(np.floor(y[0]+1e-6)):max(int(np.ceil(y[1]-1e-6)),int(y[0])+1)] if fr==h else r
        if r.size==0 or r.min()<255: return False
    return True
def rest(rect,holes):
    out=[rect]
    for a,b,c,d in holes:
        n=[]
        for p,q,r,s in out:
            if a>=r or c<=p or b>=s or d<=q: n.append((p,q,r,s)); continue
            if p<a: n.append((p,q,a,s))
            if c<r: n.append((c,q,r,s))
            x,y=max(p,a),min(r,c)
            if q<b: n.append((x,q,y,b))
            if d<s: n.append((x,d,y,s))
        out=n
        if not out: break
    return out
def hidden(m,read,pic):
    E=m.get('elements') or []; t=texs(m,read); B=[(np.minimum(e['from'],e['to']).tolist(),np.maximum(e['from'],e['to']).tolist()) for e in E]
    flat=[not e.get('rotation') or not e['rotation'].get('angle',0) and 'x' not in e['rotation'] for e in E]; op=[flat[i] and min(b-a for a,b in zip(*B[i]))>0 and opaque(E[i],t,pic) for i in range(len(E))]
    def cov(i,f,S):
        ax,s=AX[f]; lo,hi=B[i]; p=hi[ax] if s else lo[ax]; j,k=[q for q in range(3) if q!=ax]
        H=[(B[o][0][j],B[o][0][k],B[o][1][j],B[o][1][k]) for o in S if o!=i and (B[o][0][ax]<=p<B[o][1][ax] if s else B[o][0][ax]<p<=B[o][1][ax])]
        return not rest((lo[j],lo[k],hi[j],hi[k]),H)
    S=[i for i in range(len(E)) if op[i]]
    while True:                                     # a cube with a missing face that is open counts as see-through
        n=[i for i in S if all(f in E[i].get('faces',{}) or cov(i,f,S) for f in AX)]
        if n==S: break
        S=n
    return [(i,f) for i in range(len(E)) if flat[i] for f in E[i].get('faces',{}) if cov(i,f,S)]
class Pack:
    def __init__(s,p):
        s.z=zipfile.ZipFile(p); s.N=set(s.z.namelist()); s.P={}
    def read(s,p):
        a,b=p.split(':') if ':' in p else('minecraft',p); n=f'assets/{a}/models/{b}.json'; return json.loads(s.z.read(n)) if n in s.N else None
    def pic(s,k,anim=False):
        if not k: return None
        a,b=k.split(':') if ':' in k else('minecraft',k); n=f'assets/{a}/textures/{b}.png'
        if anim: return n+'.mcmeta' in s.N
        if n not in s.N: return None
        if n not in s.P: s.P[n]=np.asarray(Image.open(io.BytesIO(s.z.read(n))).convert('RGBA'))[...,3]
        return s.P[n]
if __name__=='__main__':
    p=Pack(sys.argv[1]); R=[]
    for n in p.N:
        if '/models/' in n and n.endswith('.json'):
            m=json.loads(p.z.read(n)); c=sum(len(e.get('faces',{})) for e in m.get('elements') or []); R.append((len(hidden(m,p.read,p.pic)) if c else 0,c,n.split('models/')[1]))
    print('faces',sum(r[1] for r in R),'never seen',sum(r[0] for r in R)); print(sorted(R,reverse=True)[:30])

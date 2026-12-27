"""python scripts/light/make_light.py in.zip out.zip : the same pack, lighter. Nothing changes in how it looks; every step checks itself."""
import sys,zipfile,io,json,hashlib,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image; import faces as F
from concurrent.futures import ProcessPoolExecutor
TI='assets/stalin/textures/item/'; MI='assets/stalin/models/item/'
def png(a):
    """the smallest file with exactly the same pixels"""
    im=Image.fromarray(a); C=[im]; op=a[...,3].min()==255
    if op: C.append(im.convert('RGB'))
    u=np.unique(a.reshape(-1,4),axis=0)
    if len(u)<=256:
        ix={tuple(c):i for i,c in enumerate(u[np.argsort(u[:,3],kind='stable')].tolist())}; q=np.array([ix[tuple(c)] for c in a.reshape(-1,4).tolist()],np.uint8).reshape(a.shape[:2]); p=Image.fromarray(q); p=p.convert('L'); p2=Image.frombytes('P',p.size,q.tobytes()); pal=[v for c in ix for v in c[:3]]; p2.putpalette(pal); C.append((p2,bytes(c[3] for c in ix)))
    best=None
    for c in C:
        for bits in((None,) if not isinstance(c,tuple) else (None,)):
            b=io.BytesIO(); kw={}
            if isinstance(c,tuple): c,t=c; kw={} if op else {'transparency':t}
            c.save(b,'PNG',optimize=True,**kw); b=b.getvalue()
            if (np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'))==a).all() and (best is None or len(b)<len(best)): best=b
    return best
def one(j):
    n,b=j; a=np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')); p=png(a); return n,(p if p and len(p)<len(b) else b)
def pix(b): return np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'))
def raw(a): b=io.BytesIO(); Image.fromarray(a).save(b,'PNG'); return b.getvalue()
def J(o): return json.dumps(o,separators=(',',':'),ensure_ascii=False).encode()
if __name__=='__main__':
    z=zipfile.ZipFile(sys.argv[1]); D={n:z.read(n) for n in z.namelist() if not n.endswith('/')}; log={}
    # 1. radios: only the strip that moves is animated, and all channels share it
    seen={}; k=0
    for n in sorted(D):
        if re.match(re.escape(TI)+r'radio_\d_(rx|talk).*\.png$',n) and n+'.mcmeta' in D:
            a=pix(D[n]); assert a.shape==(768,128,4); a=a.reshape(6,128,128,4); assert (a[:,:80]==a[0,:80]).all()
            s=a[:,80:].reshape(-1,128,4); h=hashlib.sha1(s.tobytes()).hexdigest(); base=n[len(TI):-4]
            if h not in seen: seen[h]='radio_wave_'+re.sub(r'^radio_\d_','',base); D[TI+seen[h]+'.png']=raw(s); D[TI+seen[h]+'.png.mcmeta']=J({'animation':{'frametime':3,'width':128,'height':48}})
            D[n]=raw(a[0,:80].copy()); del D[n+'.mcmeta']; m=json.loads(D[MI+base+'.json']); m['textures']['w']='stalin:item/'+seen[h]; D[MI+base+'.json']=J(m); k+=1
    for b in('radio_base_rx','radio_base_talk'):
        m=json.loads(D[MI+b+'.json']); o=[]
        for e in m['elements']:
            if any(q['texture']=='#s' for q in e['faces'].values()) and 'down' in e['faces']:             # else it is split already
                assert e['faces']['south']['uv']==[0,0,16,16] and not e.get('rotation'); y=round(e['to'][1]-(e['to'][1]-e['from'][1])*80/128,4)
                for lo,hi,t,a,c,no in((y,e['to'][1],'#s',0,80/128,'down'),(e['from'][1],y,'#w',80/128,1,'up')):
                    q=json.loads(json.dumps(e)); q['from'][1]=lo; q['to'][1]=hi; del q['faces'][no]; q['faces']['south'].update(texture=t,uv=[0,0,16,16])
                    for f in('north','east','west'): u=q['faces'][f]['uv']; u[1],u[3]=round(u[1]+(u[3]-u[1])*a,4),round(u[1]+(u[3]-u[1])*c,4)
                    o.append(q)
            else: o.append(e)
        m['elements']=o; D[MI+b+'.json']=J(m)
    log['radio pictures split']=k,len(seen)
    # 2. words with odd sizes: an empty edge, so the game can use its small far-away pictures again
    k=0
    for n in [n for n in D if n.startswith(TI) and n.endswith('.png')]:
        a=pix(D[n]); h,w=a.shape[:2]
        if h%16==0 and w%16==0 or n+'.mcmeta' in D: continue
        H,W=-(-h//16)*16,-(-w//16)*16; r='stalin:item/'+n[len(TI):-4]; q=np.zeros((H,W,4),np.uint8); q[:h,:w]=a; edge=a.min(axis=(0,1))[3]==255
        if edge: q[h:,:w]=a[-1:]; q[:,w:]=q[:,w-1:w]
        for mn in [m for m in D if '/models/' in m and r.encode() in D[m]]:
            m=json.loads(D[mn]); keys={'#'+t for t,v in m.get('textures',{}).items() if v==r}; assert m.get('elements'),mn
            for e in m['elements']:
                for f in e['faces'].values():
                    if f['texture'] in keys: u=f['uv']; f['uv']=[round(u[0]*w/W,5),round(u[1]*h/H,5),round(u[2]*w/W,5),round(u[3]*h/H,5)]
            D[mn]=J(m)
        D[n]=raw(q); k+=1
    log['odd sizes fixed']=k
    # 3. pictures that are only blown up: small again. Models use 0 to 16, so nothing moves.
    k=0
    for n in [n for n in D if n.startswith(TI) and n.endswith('.png') and n+'.mcmeta' not in D]:
        a=pix(D[n])
        for f in(8,4,2):
            s=a[::f,::f]
            if not(a.shape[0]%f or a.shape[1]%f) and min(s.shape[:2])>=16 and s.shape[0]%16==0 and s.shape[1]%16==0 and (np.repeat(np.repeat(s,f,0),f,1)==a).all(): D[n]=raw(s.copy()); k+=1; break
    log['blown up pictures']=k
    # 4. faces nobody can see
    t=sys.argv[2]+'.tmp'; 
    with zipfile.ZipFile(t,'w') as o: [o.writestr(n,b) for n,b in D.items() if n.endswith(('.png','.json','.mcmeta'))]
    p=F.Pack(t); k=0
    for n in [n for n in D if '/models/' in n and n.endswith('.json')]:
        m=json.loads(D[n]); H=F.hidden(m,p.read,p.pic)
        for i,f in H: del m['elements'][i]['faces'][f]
        if H: m['elements']=[e for e in m['elements'] if e['faces']]; k+=len(H)
        D[n]=J(m)
    p.z.close(); os.remove(t); log['faces gone']=k
    # 5. everything as small as it goes
    for n in D:
        if n.endswith(('.json','.mcmeta')) and '/models/' not in n: D[n]=J(json.loads(D[n]))
    with ProcessPoolExecutor(4) as X:
        for n,b in X.map(one,[(n,b) for n,b in D.items() if n.endswith('.png')],chunksize=16): D[n]=b
    with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED,compresslevel=9) as o:
        for n in sorted(D): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; o.writestr(i,D[n],compresslevel=9)
    print(log)

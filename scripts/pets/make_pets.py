"""The furs, models and item pictures of DefenderPets:  python scripts/pets/make_pets.py <old pack>.zip [<new pack>.zip]
It needs the file wolf.txt with the shape of the wolf, so that the fur fits. That shape is out of the game, so it is not in here. The finished files are in ../../pack.
Models: everything is in blocks, y 0 is the floor, the front is at low z. The game turns every item picture half round, so the front looks to where the display looks."""
import hashlib,io,json,os,re,shutil,sys,tempfile,zipfile; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE]
import numpy as np, rast
from PIL import Image,ImageDraw
A='assets/stalin/'
WOLF=rast.load(HERE+'/wolf.txt'); FURS=('husky','golden','shepherd','black')
DYES=dict(white=(233,236,236),orange=(240,118,19),magenta=(189,68,179),light_blue=(58,175,217),yellow=(248,197,39),lime=(112,185,25),pink=(237,141,172),gray=(62,68,71),light_gray=(142,142,134),cyan=(21,137,145),purple=(121,42,172),blue=(53,57,157),brown=(114,71,40),green=(84,109,27),red=(161,39,34),black=(26,27,31))
# ---- fur
def noise(x,y,s=0): v=(x*73856093^y*19349663^s*83492791)&0xffffffff; v=(v^v>>13)*1274126177&0xffffffff; return ((v^v>>16)&255)/255-.5
def mix(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def places(q,W,H):
    """texel -> where it is on the standing dog, in 16ths of a block (x, y up, z to the front), and where its side looks"""
    m={}
    for f in q:
        u,v=f[:,3]*W,f[:,4]*H; n=np.cross(f[1,:3]-f[0,:3],f[2,:3]-f[0,:3]); n/=np.linalg.norm(n) or 1
        B=np.linalg.lstsq(np.c_[u,v,np.ones(4)],f[:,:3]*16,rcond=None)[0]
        for y in range(int(round(v.min())),int(round(v.max()))):
            for x in range(int(round(u.min())),int(round(u.max()))): m.setdefault((x,y),(np.array([x+.5,y+.5,1])@B,n))
    return m
def fur(kind,p,n,part,baby):
    x,y,z=p; h=9 if baby else 13; low=y/h; up=n[1]; ear=part=='ear'
    if kind=='husky':
        D,W,G=(74,82,96),(236,238,242),(112,120,134)
        if part=='snout': return W
        if ear: return D
        if part=='head': return mix(W,D,1 if up>.5 or n[2]<-.5 else (1.9 if abs(x)<1.1 else .1)*(low>(1.02 if not baby else 1)) + (abs(n[0])>.5)*(low>1.0)*1.2)
        if part=='leg': return mix(W,G,.55*(low>.5))
        if part=='tail': return mix(D,W,(9-y)/4 if not baby else .3)
        return W if up<-.5 else mix(W,D,(low-.64)*6)
    if kind=='golden':
        D,W,G=(214,158,82),(242,212,156),(190,126,56)
        if part=='snout': return mix(D,W,.55)
        if ear: return G
        if part=='tail': return mix(D,W,.6*(n[2]<-.4))
        if part=='leg': return mix(W,D,low*1.3)
        return W if up<-.5 else mix(W,D,(low-.45)*3.2) if part!='head' else mix(D,W,.35*(n[2]>.5 and low<1))
    if kind=='shepherd':
        T,K,B=(186,128,74),(44,38,36),(150,96,54)
        if part=='snout': return mix(K,B,.25)
        if ear: return K
        if part=='head': return mix(T,K,1.0 if up>.5 else .75 if n[2]>.5 and abs(x)<1.1 and low>.95 else .15)
        if part=='leg': return mix(T,K,.0+.25*(low>.52))
        if part=='tail': return mix(K,T,(8-y)/6 if not baby else .2)
        return T if up<-.5 else mix(T,K,(low-.66)*5)
    K,S,W=(40,38,42),(66,66,76),(206,204,204)
    if not baby and part in('body','mane') and n[2]>.8 and abs(x)<1.6 and low<.8: return W
    return mix(K,S,.55*(up>.5)+.2*(part=='snout'))
EYES=dict(husky=(120,196,236),golden=(96,58,30),shepherd=(146,92,34),black=(120,76,36))
def skin(kind,mood,baby):
    W,H=(32,32) if baby else (64,32); q=WOLF['babystand' if baby else 'stand']; pl=places(q,W,H); im=Image.new('RGBA',(W,H)); px=im.load()
    def part(x,y):
        if baby: return 'head' if y>=12 and x<17 and y<22 else 'snout' if y>=12 and x>=17 and y<16 or (17<=x and 12<=y<16) else 'ear' if y in(22,23) else 'leg' if y>=24 else 'tail' if x>=20 and y>=16 else 'body'
        return 'snout' if x<14 and 10<=y<17 else 'ear' if 16<=x<22 and 14<=y<17 else 'mane' if x>=21 and y<13 else 'leg' if x<8 and y>=18 else 'tail' if x<17 and y>=18 else 'head' if x<20 and y<10 else 'body'
    for (x,y),(p,n) in pl.items():
        t=part(x,y); c=fur(kind,p,n,t,baby); k=1+.13*noise(x,y,len(kind))+.05*noise(x//2,y,7); px[x,y]=tuple(int(max(0,min(255,v*k))) for v in c)+(255,)
    put=lambda x,y,c:px.__setitem__((x,y),tuple(int(v) for v in c)+(255,)); at=lambda x,y:px[x,y][:3]; ink=(20,20,24); light=(248,248,248)
    if baby:
        put(20,14,ink); E=((6,19),(9,19)); brow=[(6,18),(9,18)]; side=[]
    else:
        put(5,14,ink); put(5,13,mix(ink,at(5,13),.35)); [put(x,16,mix(ink,at(x,16),.25)) for x in range(1,10)]; [put(x,y,(206,140,132) if kind!='black' else (126,86,88)) for x,y in((17,16),) if kind!='shepherd']; E=((5,6),(8,6)); side=[(4,6),(9,6)]; brow=[(5,5),(8,5)]
    iris=EYES[kind]
    if mood=='angry':
        for e in E: put(*e,(228,46,46))
        for e in side: put(*e,(182,15,15))
        for e in brow: put(*e,ink)
    else:
        for e in E: put(*e,mix(ink,iris,.0 if not baby else (.45 if kind=='husky' else .15)))
        for e in side: put(*e,mix(iris,light,.25))
        if mood=='tame':
            for e in brow: put(*e,mix(at(*e),(255,232,200) if kind in('shepherd','black') else light,.55 if kind!='black' else .35))
    return im
def shut(im,baby):
    """The same dog with its eyes closed, twice as fine so the line of the eyelid is thin."""
    W,H=im.size; s=im.convert('RGBA'); p=s.load(); e=[((6,19),(6,18)),((9,19),(9,18))] if baby else [((4,6),(4,4)),((5,6),(6,5)),((8,6),(7,5)),((9,6),(9,4))]
    for to,by in e: c=p[by]; p[to]=c
    if not baby:
        for to,by in(((5,5),(5,4)),((8,5),(8,4))): p[to]=p[by]
    b=s.resize((W*2,H*2),Image.NEAREST); q=b.load(); dark=sum(p[(6,18) if baby else (5,4)][:3])<230; line=(150,150,158,255) if dark else (34,28,28,255)
    for (x,y),_ in e:
        for i in(0,1): q[x*2+i,y*2+1]=line
    return b
def furs(R):
    D=R+'textures/entity/pets/'; os.makedirs(D)
    for k in FURS:
        for b in(False,True):
            for m in('wild','tame','angry'): skin(k,m,b).save(D+f"{k}_{m}{'_baby' if b else ''}.png")
            shut(skin(k,'wild',b),b).save(D+f"{k}_sleep{'_baby' if b else ''}.png")
# ---- models
def tile(c,kind='flat',s=0,n=32):
    im=Image.new('RGB',(n,n),c); p=im.load()
    for x in range(n):
        for y in range(n):
            k=1+.07*noise(x,y,s)
            if kind=='wool': k=1+.13*noise(x//2,y//2,s)+.05*((x//2+y//2)%2)
            if kind=='wood': k=(1+.06*noise(x//9,y,s)+.05*noise(x,y,s))*(.72 if y%8==0 else 1)
            if kind=='roof': k=(1+.09*noise(x//4,y//8,s))*(.7 if y%8==7 or (x+(y//8%2)*4)%8==0 else 1)
            p[x,y]=tuple(max(0,min(255,int(v*k))) for v in c)
    return im
class Model:
    def __init__(s): s.e=[]
    def box(s,a,b,t,faces=None,turn=None):
        lo=[round(v,4) for v in(a[0]*16+8,a[1]*16,a[2]*16+8)]; hi=[round(v,4) for v in(b[0]*16+8,b[1]*16,b[2]*16+8)]; f={}
        for n,(u,v) in dict(north=(0,1),south=(0,1),east=(2,1),west=(2,1),up=(0,2),down=(0,2)).items():
            if faces and n not in faces: continue
            w,h=(16,16) if t in('paw','ball') else (min(16,hi[u]-lo[u]),min(16,hi[v]-lo[v])); f[n]={'uv':[0,0,round(max(.5,w),3),round(max(.5,h),3)],'texture':'#'+t}
        e={'from':lo,'to':hi,'faces':f}
        if turn: e['rotation']={'origin':[turn[0][0]*16+8,turn[0][1]*16,turn[0][2]*16+8],'axis':turn[1],'angle':turn[2]}
        s.e.append(e); return s
    def save(s,R,name,tex):
        json.dump({'textures':{**tex,'particle':next(iter(tex.values()))},'elements':s.e},open(R+f'models/item/{name}.json','w')); item(R,name)
def item(R,name): json.dump({'model':{'type':'minecraft:model','model':f'stalin:item/{name}'}},open(R+f'items/{name}.json','w'))
T=lambda n:f'stalin:item/pets_{n}'
def paw(c,bg):
    im=tile(bg,'wool',5); d=ImageDraw.Draw(im); [d.ellipse(b,fill=c) for b in((10,16,21,26),(5,10,10,16),(11,5,15,12),(17,5,21,12),(22,10,27,16))]; return im
def bed():
    m=Model(); b=m.box; w,f,k=.62,-.88,.72
    b((-w+.1,0,f+.1),(w-.1,.15,k-.1),'pillow')
    b((-w,0,f),(-w+.14,.3,k),'wool'); b((w-.14,0,f),(w,.3,k),'wool'); b((-w+.14,0,k-.14),(w-.14,.34,k),'wool'); b((-w+.14,0,f),(w-.14,.19,f+.14),'wool'); b((-.16,.005,f-.012),(.16,.185,f),'paw',faces=('north',))
    b((-w+.03,.3,f+.05),(-w+.11,.33,k-.03),'wool'); b((w-.11,.3,f+.05),(w-.03,.33,k-.03),'wool'); return m
def bowl(fill):
    m=Model(); b=m.box; r=.21
    b((-r,0,-r),(r,.03,r),'steel'); b((-r-.03,0,-r-.03),(r+.03,.015,r+.03),'rubber')
    for a,c in(((-r,.03,-r),(r,.14,-r+.04)),((-r,.03,r-.04),(r,.14,r)),((-r,.03,-r+.04),(-r+.04,.14,r-.04)),((r-.04,.03,-r+.04),(r,.14,r-.04))): b(a,c,'steel')
    b((-.09,.045,-r-.004),(.09,.125,-r),'paw',faces=('north',))
    if fill: b((-r+.04,.03,-r+.04),(r-.04,(.08,.115)[fill-1],r-.04),'meat')
    if fill==2: [b((x-.06,.1,z-.05),(x+.06,.17,z+.05),'meat') for x,z in((-.07,-.06),(.08,.02),(-.03,.09))]
    return m
def house():
    m=Model(); b=m.box; w,f,k,h=.72,-.86,.82,.82; d=.36
    b((-w,0,f),(w,.06,k),'plank'); b((-w+.08,.06,f+.06),(w-.08,.13,k-.08),'pillow')
    b((-w,.06,f),(-w+.07,h,k),'plank'); b((w-.07,.06,f),(w,h,k),'plank'); b((-w+.07,.06,k-.07),(w-.07,h,k),'plank')
    b((-w+.07,.06,f),(-d,h,f+.07),'plank'); b((d,.06,f),(w-.07,h,f+.07),'plank')
    for x in(-d,d-.05): b((x,.06,f-.02),(x+.05,.78,f+.08),'beam')
    b((-d,.74,f-.02),(d,.8,f+.08),'beam')
    n=6                                                                    # the gable, in steps that the roof hides
    for i in range(n): x=w*(1-(i+.5)/n)-.02; y=h+i*w/n; [b((-x,y,z),(x,y+w/n,z+.06),'plank') for z in(f+.01,k-.07)]
    b((-.40,.84,f-.035),(.40,1.06,f-.005),'beam')                          # the name goes on this
    L=(w+.16)*2**.5
    for s in(-1,1): o=(0,h+w+.02,0); a,c=((-L,h+w-.05,f-.12),(0,h+w+.03,k+.1)) if s<0 else ((0,h+w-.05,f-.12),(L,h+w+.03,k+.1)); b(a,c,'roof',turn=(o,'z',45*(-s)))
    b((-.05,h+w-.03,f-.13),(.05,h+w+.07,k+.11),'beam'); return m
def ball():
    m=Model(); r=.125; q=.085
    for a in((r,q,q),(q,r,q),(q,q,r)): m.box(tuple((-v if i!=1 else r-v) for i,v in enumerate(a)),tuple((v if i!=1 else r+v) for i,v in enumerate(a)),'ball')
    return m
def quads(m,look):
    """A model as polygons, the way it stands in the world: the front to +z."""
    out={}
    for e in m.e:
        a,b=np.array(e['from']),np.array(e['to']); C=lambda x,y,z:(b[0] if x else a[0],b[1] if y else a[1],b[2] if z else a[2])
        F=dict(north=((1,1,0),(0,1,0),(0,0,0),(1,0,0)),south=((0,1,1),(1,1,1),(1,0,1),(0,0,1)),west=((0,1,0),(0,1,1),(0,0,1),(0,0,0)),east=((1,1,1),(1,1,0),(1,0,0),(1,0,1)),up=((0,1,0),(1,1,0),(1,1,1),(0,1,1)),down=((0,0,1),(1,0,1),(1,0,0),(0,0,0)))
        for n,f in e['faces'].items():
            P=np.array([C(*c) for c in F[n]],float)
            if 'rotation' in e: r=e['rotation']; t=np.radians(r['angle']); o=np.array(r['origin']); P=(P-o)@np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]).T+o
            P=(P-(8,0,8))/16*(-1,1,-1); u,v,U,V=np.array(f['uv'])/16; q=np.c_[P,[(u,v),(U,v),(U,V),(u,V)]][::-1]; out.setdefault(f['texture'][1:],[]).append(q)
    return [(np.array(q),look[t]) for t,q in out.items()]
def flat(R,name,im): im.save(R+f'textures/item/{name}.png'); json.dump({'parent':'minecraft:item/generated','textures':{'layer0':f'stalin:item/{name}'}},open(R+f'models/item/{name}.json','w')); item(R,name)
def pixels(rows,pal):
    im=Image.new('RGBA',(16,16)); [im.putpixel((x,y),pal[c]+(255,)) for y,r in enumerate(rows) for x,c in enumerate(r) if c in pal]; return im
def make(R):
    for d in('models/item','items','textures/item'): os.makedirs(R+d)
    furs(R); look={}; S=lambda n,im:(im.save(R+f'textures/item/pets_{n}.png'),look.__setitem__(n,np.array(im.convert('RGBA')).astype(float)))
    S('steel',tile((186,192,200),s=1)); S('rubber',tile((48,50,56),s=2)); S('plank',tile((176,134,84),'wood',3)); S('beam',tile((104,72,44),'wood',4)); S('roof',tile((150,58,48),'roof',5)); S('meat',tile((150,72,52),'wool',6)); S('steelpaw',paw((70,74,82),(186,192,200))); S('pillow',tile((222,208,184),'wool',8))
    im=tile((198,224,58),'wool',9); d=ImageDraw.Draw(im); [d.line((x,0,x,31),fill=(244,246,236)) for x in(5,6)]; S('ball',im)
    for c,rgb in DYES.items():
        S('wool_'+c,tile(rgb,'wool',3)); S('paw_'+c,paw((40,40,46) if sum(rgb)>300 else (232,226,214),rgb))
    icon=lambda q,sc,c,yaw=-32,p=24:rast.draw(q,(64,64),sc,c,yaw,p,ss=4)
    b=bed(); b.save(R,'pets_bed',{'wool':T('wool_red'),'pillow':T('pillow'),'paw':T('paw_red')}); os.remove(R+'items/pets_bed.json')
    for c in DYES:
        json.dump({'parent':'stalin:item/pets_bed','textures':{'wool':T('wool_'+c),'pillow':T('pillow'),'paw':T('paw_'+c),'particle':T('wool_'+c)}},open(R+f'models/item/pets_bed_{c}.json','w')); item(R,'pets_bed_'+c)
        flat(R,'pets_item_bed_'+c,icon(quads(b,{'wool':look['wool_'+c],'pillow':look['pillow'],'paw':look['paw_'+c]}),33,(0,.15,0)))
    for i in range(3):
        tx={'steel':T('steel'),'rubber':T('rubber'),'paw':T('steelpaw'),**({'meat':T('meat')} if i else {})}; m=bowl(i); m.save(R,f'pets_bowl_{i}',tx)
        if i==0: flat(R,'pets_item_bowl',icon(quads(m,{**look,'paw':look['steelpaw']}),92,(0,.07,0),p=32))
    h=house(); h.save(R,'pets_house',{k:T(k) for k in('plank','pillow','beam','roof')}); flat(R,'pets_item_house',icon(quads(h,look),27,(0,.82,0),p=16))
    m=ball(); m.save(R,'pets_ball',{'ball':T('ball')}); flat(R,'pets_item_ball',icon(quads(m,look),170,(0,.125,0)))
    flat(R,'pets_item_whistle',pixels(['','','','      cc','     c  c','     c  c   ss','   ooooccoosss','  oyyyyyyyyyys','  oydddyyyyyys','  oydddyyoooo','  oyyyyyo','   oooooo'],dict(c=(150,154,162),s=(120,124,132),o=(120,84,24),y=(240,190,64),d=(66,44,18))))
    flat(R,'pets_item_treat',pixels(['','','           ob','          obbo','          obbbo','         obbbbo','        obbbo','       obbbo','      obbbo','     obbbo','  oobbbo','  obbbbo','   obbbo','    obbo','     oo'],dict(o=(124,78,38),b=(214,158,92))))
    flat(R,'pets_item_brush',pixels(['','','           ww','          wWWw','         wWWw','        wWWw','    b  wWWw','   bwwwWWw','    wWWWWw','  b wWWWw','   bwWWWw','  b wwww','   b b b','    b b',],dict(w=(96,62,36),W=(170,118,70),b=(52,50,56))))
def files(R): return {os.path.relpath(os.path.join(a,f),R).replace('\\','/'):open(os.path.join(a,f),'rb').read() for a,_,F in os.walk(R) for f in F}
def check(al,new):
    bad=[]
    for n,d in new.items():
        if not n.endswith('.json'): continue
        j=json.loads(d)
        if '/items/' in n: w=[A+'models/'+j['model']['model'][7:]+'.json']
        else: w=[A+'textures/'+v[7:]+'.png' for v in j['textures'].values()]+([A+'models/'+j['parent'][7:]+'.json'] if j.get('parent','').startswith('stalin:') else []); bad+=[(n,'too big for the game') for e in j.get('elements',[]) if not all(-16<=v<=32 for v in e['from']+e['to'])]; bad+=[(n,f['texture']) for e in j.get('elements',[]) for f in e['faces'].values() if f['texture'][1:] not in j['textures']]
        bad+=[(n,q) for q in w if q not in al]
    assert not bad,bad
if __name__=='__main__':
    z=zipfile.ZipFile(sys.argv[1]); was={n:z.read(n) for n in z.namelist() if not n.endswith('/')}; t=tempfile.mkdtemp(); make(f'{t}/{A}'); new=files(t); shutil.rmtree(t)
    assert not set(new)&set(was),'a file of the old pack has this name'; assert all(re.fullmatch(A+r'((items|models/item|textures/item)/pets_\w+\.(json|png)|textures/entity/pets/\w+\.png)',n) for n in new),list(new); al={**was,**new}; check(al,new)
    shutil.rmtree(HERE+'/assets',ignore_errors=True)
    for n,d in new.items(): os.makedirs(os.path.dirname(f'{HERE}/{n}'),exist_ok=True); open(f'{HERE}/{n}','wb').write(d)
    print(len(new),'new files,',sum(map(len,new.values()))//1024,'KB')
    if len(sys.argv)>2:
        out=sys.argv[2]; assert not os.path.exists(out),'that pack exists already'
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as o:
            for n in sorted(al): o.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),al[n],zipfile.ZIP_DEFLATED)
        now={n:zipfile.ZipFile(out).read(n) for n in zipfile.ZipFile(out).namelist()}; assert all(now[n]==d for n,d in was.items()) and set(now)==set(al)
        b=open(out,'rb').read(); print('all',len(was),'old files are the same,',len(now),'files now,',len(b)//1024,'KB'); print('sha1  ',hashlib.sha1(b).hexdigest()); print('sha256',hashlib.sha256(b).hexdigest())

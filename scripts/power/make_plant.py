"""The models of the realistic power house (DefenderPower 2.0).
Everything is in blocks: x across (it grows to the left for someone in front of it), y up from the floor, z from the front to the back. SIZE and PORTS have to be the same in the plugin.
Things that change (needles, lamps, fire) are parts of one picture. The plugin only sets numbers and flags in custom_model_data, so a boiler or a control wall is one entity."""
import hashlib,json,math,os,random,re,shutil,sys,tempfile,time,zipfile
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
import pixelfont as font
from train.build_power import M,grain,pictures_of
from train.thin import thin
A='assets/stalin/'
# name: across, deep, high (the solid part), and how many times its size the plugin shows the picture
SIZE={'boiler':(5,5,8,6),'turbine':(12,5,5,5),'chimney':(3,3,17,10),'bunker':(7,7,3,3),'cooler':(13,13,16,9),'pump':(3,5,2,3),'wall':(9,3,5,4)}
LIFT={'boiler':4,'turbine':3,'chimney':14,'bunker':1.5,'cooler':12,'pump':0,'wall':2.5}      # how high over the floor the middle of the picture is
# where something joins, in blocks from the front left corner of the floor
PORTS={'boiler':{'steam':(2.5,8.4,1.5),'coal':(2.5,8.3,3.5),'smoke':(2.5,4.2,5),'water':(4.4,.5,0)},'turbine':{'steam':(1.5,5.1,2.5),'out':(6.5,1.6,5)},'chimney':{'smoke':(1.5,4.2,0)},'bunker':{'coal':(5.6,.9,3.5)},'cooler':{'in':(6.5,1.6,.8)},'pump':{'water':(1.5,.5,5)}}
STEPS=11                                                 # how many places a needle has
COL=dict(frame=(58,62,70),silver=(170,176,184),blue=(52,98,152),pale=(134,158,176),yellow=(206,164,44),green=(62,92,78),greend=(44,66,58),red=(168,44,38),dark=(34,36,42),rust=(120,76,52),blade=(176,182,190),brass=(190,150,70),desk=(150,156,164),black=(20,22,26))
LAMPS=dict(lred=(255,70,54),lgreen=(96,240,120),lamber=(255,184,60),lwhite=(255,246,214))

def textures(R):
    os.makedirs(R+'textures/item',exist_ok=True)
    S=lambda im,n:im.save(R+f'textures/item/train_p_plant_{n}.png')
    k=lambda c,q:tuple(max(0,min(255,int(v*q))) for v in c)
    def wear(im,c,seed,n=26,rust=0):
        """scratches, dirt and a little rust, so it looks used"""
        d=ImageDraw.Draw(im); r=random.Random(seed)
        for _ in range(n): x,y,l=r.randint(0,63),r.randint(0,63),r.randint(1,5); d.line((x,y,x+l,y) if r.random()<.6 else (x,y,x,y+l),fill=k(c,r.choice((.84,.9,1.1,1.16))))
        for _ in range(rust):
            x,y=r.randint(1,62),r.randint(0,50); q=r.choice(((122,86,64),(112,82,66),(132,96,70)))
            for i in range(r.randint(3,9)): d.point((x,y+i),fill=q)
            d.rectangle((x-1,y,x+1,y+1),fill=q)
        return im
    c=(122,127,135); im=Image.new('RGB',(64,64),c); d=ImageDraw.Draw(im)                  # steel plates with rivets
    for x in range(0,64,32):
        for y in range(0,64,32):
            q=k(c,random.Random(x*7+y).uniform(.95,1.05)); d.rectangle((x,y,x+31,y+31),fill=q); d.line((x,y,x+31,y),fill=k(c,1.17)); d.line((x,y,x,y+31),fill=k(c,1.1)); d.line((x,y+31,x+31,y+31),fill=k(c,.68)); d.line((x+31,y,x+31,y+31),fill=k(c,.74))
            for i in range(4,31,8): [d.point(p,fill=k(c,.62)) or d.point((p[0],p[1]-1),fill=k(c,1.2)) for p in((x+i,y+3),(x+i,y+28))]
    S(grain(wear(im,c,3,34,5),3,3),'steel')
    for i,(n,c) in enumerate(COL.items()):
        im=Image.new('RGB',(64,64),c); d=ImageDraw.Draw(im)
        if n in('silver','pale','blue'): [d.line((0,y,63,y),fill=k(c,.93)) for y in range(5,64,11)]
        if n=='frame': [d.point((x,y),fill=k(c,1.4)) for x in range(3,64,8) for y in range(3,64,8)]
        S(grain(wear(im,c,i+20,18,2 if n in('silver','blue','yellow') else 0),i+40,3),n)
    c=(156,155,151); im=Image.new('RGB',(64,64),c); d=ImageDraw.Draw(im)                  # concrete, with the lines of its boards
    [d.line((0,y,63,y),fill=k(c,.86)) for y in(15,31,47,63)]; [d.point((x,y),fill=k(c,.72)) for x in range(8,64,16) for y in range(7,64,16)]; S(grain(wear(im,c,8,20),8,4),'concrete')
    c=(178,178,174); im=Image.new('RGB',(64,64),c); d=ImageDraw.Draw(im); r=random.Random(5)  # the cooling tower: rain has run down on it
    for x in range(64): q=r.uniform(.9,1.03); d.line((x,0,x,63),fill=k(c,q))
    [d.line((0,y,63,y),fill=k(c,.88)) for y in(15,31,47,63)]; S(grain(im,9,3),'shell')
    im=Image.new('RGB',(64,64),(206,164,44)); d=ImageDraw.Draw(im); [d.polygon([(x,0),(x+4,0),(x-4,8),(x-8,8)],fill=(30,30,34)) for x in range(0,80,8)]; im.paste(im.crop((0,0,64,8)),(0,8)); [im.paste(im.crop((0,0,64,16)),(0,y)) for y in(16,32,48)]; S(grain(im,10,4),'hazard')
    im=Image.new('RGB',(64,64),(52,56,64)); d=ImageDraw.Draw(im); [d.line((x,0,x,63),fill=(78,84,94)) for x in range(0,64,4)]; [d.line((0,y,63,y),fill=(78,84,94)) for y in range(0,64,4)]; S(grain(im,11,3),'grate')
    im=Image.new('RGB',(64,64),(88,94,104)); d=ImageDraw.Draw(im); [d.line((0,y,63,y),fill=(56,60,68)) for y in range(1,64,3)]; S(grain(im,12,3),'vent')
    for n,c in LAMPS.items(): S(Image.new('RGB',(16,16),c),n)
    S(grain(Image.new('RGB',(16,16),(66,60,62)),13,3),'loff')
    def coal(w=64):
        """Lumps that fit together at every edge."""
        im=Image.new('RGB',(w,w),(22,22,25)); p=im.load(); r=random.Random(6)
        for _ in range(170):
            x,y,a,b=r.randrange(w),r.randrange(w),r.randint(2,6),r.randint(2,5); q=r.choice(((40,41,46),(31,32,36),(54,56,62),(26,26,30)))
            for i in range(a):
                for j in range(b): p[(x+i)%w,(y+j)%w]=k(q,1.5) if j==0 and i<a-1 else k(q,.6) if j==b-1 else q
        return im
    C=coal(); S(C,'coal')
    def moving(n,F,t,smooth=False):
        w=F[0].width; o=Image.new('RGBA',(w,w*len(F))); [o.paste(f,(0,i*w)) for i,f in enumerate(F)]; S(o,n); json.dump({'animation':{'frametime':t,'interpolate':smooth}},open(R+f'textures/item/train_p_plant_{n}.png.mcmeta','w'))
    def roll(im,dy): o=Image.new(im.mode,im.size); w=im.height; o.paste(im,(0,dy%w)); o.paste(im,(0,dy%w-w)); return o
    moving('coalrun',[roll(C,-i*2).convert('RGBA') for i in range(32)],2)                 # the coal on the belt drives by itself, the server does nothing
    b=Image.new('RGB',(64,64),(40,42,48)); d=ImageDraw.Draw(b); [d.line((0,y,63,y),fill=(26,27,31)) for y in range(0,64,8)]; [d.line((0,y+1,63,y+1),fill=(58,60,68)) for y in range(0,64,8)]; S(grain(b,14,2),'belt')
    F=[]
    for f in range(8):
        r=random.Random(f); im=Image.new('RGBA',(32,32),(150,40,14,255)); d=ImageDraw.Draw(im)
        for x in range(0,32,2): h=r.randint(10,29); d.rectangle((x,31-h,x+1,31),fill=(236,104,24,255)); d.rectangle((x,31-int(h*.72),x+1,31),fill=(255,160,44,255)); d.rectangle((x,31-int(h*.36),x+1,31),fill=(255,226,122,255))
        F.append(im)
    moving('fire',F,3)
    for n,c,many,op,wide in(('smoke',(84,86,92),9,205,1.0),('smokethin',(150,152,158),5,95,.6),('steam',(238,241,246),9,190,1.25),('steamthin',(240,243,248),6,90,.95)):    # puffs that rise for ever and drift away
        r=random.Random(many*7+op); P=[(i/many,r.uniform(-.045,.045),r.uniform(.8,1.15),r.uniform(.88,1.12)) for i in range(many)]; F=[]
        for f in range(24):
            im=Image.new('RGBA',(64,64),(*c,0)); p=im.load(); L=[]
            for t0,dx,s,q in P: h=(t0+f/24)%1; L.append((32+dx*64+math.sin(h*4+dx*60)*h*5,63-h*66,(5+h*13)*s*wide,op*min(1,h*9)*min(1,(1-h)*1.7),q))
            for x in range(0,64,2):
                for y in range(0,64,2):
                    a=0; v=0
                    for X,Y,g,o,q in L:
                        e=1-math.hypot(x+1-X,(y+1-Y)*1.12)/g
                        if e>0: n_=o*min(1,e*2.2); w=(1-a/255)*n_; a+=w; v+=w*(q+.16*(Y-y)/g)
                    if a>9: q=k(c,v/a); [p.__setitem__((x+i,y+j),(*q,int(min(235,a)))) for i in(0,1) for j in(0,1)]
            F.append(im)
        moving(n,F,3,True)
    def dial(n,label,red):
        """a clean face with marks. The red part is at the end."""
        im=Image.new('RGBA',(48,48)); d=ImageDraw.Draw(im); d.ellipse((0,0,47,47),fill=(30,32,38,255)); d.ellipse((3,3,44,44),fill=(232,231,222,255)); g=lambda t:math.radians(210-240*t)
        for a,b,q in((0,red,(70,120,84)),(red,1,(196,48,40))):
            for i in range(80):
                t=a+(b-a)*i/79; [d.point((23.5+rr*math.cos(g(t)),23.5-rr*math.sin(g(t))),fill=(*q,255)) for rr in(17.5,18.2,19)]
        for i in range(11): t=g(i/10); r0=13 if i%5==0 else 15; d.line((23.5+r0*math.cos(t),23.5-r0*math.sin(t),23.5+17*math.cos(t),23.5-17*math.sin(t)),fill=(30,30,34,255))
        t=Image.new('RGBA',(80,12)); font.text(t,1,1,label,(30,30,34),1,False,False); t=t.crop(t.getbbox()); im.alpha_composite(t,(24-t.width//2,32)); S(im,'dial_'+n)
    for n,l,r in(('heat','HEAT',.85),('steam','STEAM',.85),('power','MADE',.9),('use','USED',.8),('store','STORE',1)): dial(n,l,r)
    def plate(n,t,c=(24,26,32),f=(236,232,214)):
        g=Image.new('RGBA',(200,12)); font.text(g,1,1,t,f,1,False,False); g=g.crop(g.getbbox()); im=Image.new('RGB',(g.width+6,g.height+4),c); ImageDraw.Draw(im).rectangle((0,0,im.width-1,im.height-1),outline=k(c,1.9)); im.paste(g,(3,2),g); S(im,'text_'+n); return im.width/im.height
    WIDE.update({n:plate(n,*v) for n,v in dict(boilers=('BOILERS',),stop=('EMERGENCY STOP',(170,34,30),(255,250,240)),fuse=('FUSE',),water=('WATER',),coal=('COAL',),fire=('FIRE',),b1=('1',),b2=('2',),b3=('3',),b4=('4',),danger=('HOT STEAM',(206,164,44),(26,26,30))).items()})
WIDE={}

class P(M):
    """M with our names, and round things."""
    def __init__(s,name): size=SIZE[name] if name in SIZE else None; k=size[3]; super().__init__(16/k,(size[0]/2,LIFT[name],size[1]/2)); s.flip=size[0] if name in('boiler','wall') else None
    @classmethod
    def free(cls,k,o=(0,0,0)): s=cls.__new__(cls); M.__init__(s,16/k,o); s.flip=None; return s
    def box(s,a,b,c,faces=None,rot=None,glow=0,uv=None):
        """Who stands in front sees x grow to the left. The boiler and the wall are written the way people read, so they are turned over here."""
        if s.flip:
            w=s.flip; a,b=(w-b[0],*a[1:]),(w-a[0],*b[1:])
            if rot: rot=(rot[0],rot[1] if rot[0]=='x' else -rot[1],(w-rot[2][0],*rot[2][1:]))
            if faces: faces=tuple({'east':'west','west':'east'}.get(q,q) for q in faces)
        return M.box(s,a,b,c,faces=faces,rot=rot,glow=glow,uv=uv)
    def b(s,a,b,c,**o): s.box(a,b,'plant_'+c,**o); return s
    def cyl(s,ax,p,L,r,c,n=12,faces=None,turn=0):
        """a round thing from p along x, y or z, with n sides. Its ends are a hair different, so they do not flicker."""
        i='xyz'.index(ax); w=r*math.tan(math.pi/n); j,k=[q for q in range(3) if q!=i]
        for q in range(n//2):
            a,b=list(p),list(p); a[i]-=q*.004; b[i]+=L+q*.004; a[j]-=r; b[j]+=r; a[k]-=w; b[k]+=w; g=turn+q*360/n
            s.box(tuple(a),tuple(b),'plant_'+c,rot=(ax,g if g<=180 else g-360,p) if g else None,faces=faces)
        return s
    def ring(s,ax,p,L,r,t,c,n=16,skip=()):
        """a hollow one made of n planks, t thick. skip: planks that are left out, counted from the top (x) or the back (y)."""
        i='xyz'.index(ax); w=r*math.tan(math.pi/n)+.004; up,side={'x':(1,2),'y':(2,0)}[ax]
        for q in range(n):
            if q in skip: continue
            a,b=list(p),list(p); b[i]+=L; a[up]+=r-t; b[up]+=r; a[side]-=w; b[side]+=w; g=q*360/n; g=g-360 if g>180 else g
            s.box(tuple(a),tuple(b),'plant_'+c,rot=(ax,g,p) if g else None)
        return s
    def pic(s,x,y,z,w,h,c,glow=0): s.box((x-w/2,y-h/2,z-.01),(x+w/2,y+h/2,z),'plant_'+c,faces=('north',),uv=(0,0,16,16),glow=glow); return s
    def label(s,x,y,z,h,n): return s.pic(x,y,z,h*WIDE[n],h,'text_'+n)
    def gauge(s,x,y,z,r,n): s.cyl('z',(x,y,z-.02),.12,r+.05,'frame',12); return s.pic(x,y,z-.05,2*r,2*r,'dial_'+n)
    def needle(s,x,y,z,r,i):
        g=210-240*i/(STEPS-1); s.box((x-.12*r,y-.055*r,z-.105),(x+.8*r,y+.055*r,z-.085),'plant_red',rot=('z',g if -180<=g<=180 else g-360,(x,y,z-.09))); s.b((x-.1*r,y-.1*r,z-.125),(x+.1*r,y+.1*r,z-.085),'black'); return s
    def smoke(s,R,name,c,x,y,z,w,h):
        """the same picture with smoke, two crossed planes. The back of a plane is turned over, so both sides show the same."""
        for a,b,f in(((x-w/2,y,z-.01),(x+w/2,y+h,z+.01),('north','south')),((x-.01,y,z-w/2),(x+.01,y+h,z+w/2),('east','west'))): M.box(s,a,b,'plant_'+c,faces=f,uv=(0,0,16,16)); s.e[-1]['faces'][f[1]]['uv']=[16,0,0,16]
        s.write(R,name,True); del s.e[-2:]
    def save(s,R,name,item=True,n=4,looks=70):
        """like M.save, but it looks from fewer points at the very big ones"""
        w=thin(s.e,R,n=n,looks=looks)
        if re.match('(pipe_[a-z]+|duct|belt)_[1248]',name):                                      # their ends are always in a corner or in the next piece, so nobody sees them
            a,b=min(e['from'][2] for e in s.e)+.2,max(e['to'][2] for e in s.e)-.2
            for e in s.e:
                if e['from'][2]<a: e['faces'].pop('north',None)
                if e['to'][2]>b: e['faces'].pop('south',None)
            s.e[:]=[e for e in s.e if e['faces']]; w=(w[0],sum(len(e['faces']) for e in s.e))
        print(f'{name}: {len(s.e)} boxes, {w[1]} of {w[0]} faces can be seen',flush=True); s.write(R,name,item)
    def write(s,R,name,item):
        T=sorted({f['texture'][1:] for e in s.e for f in e['faces'].values()})
        json.dump({'textures':{**{t:'stalin:item/train_'+t for t in T},'particle':'stalin:item/train_'+T[0]},'elements':s.e},open(R+f'models/item/train_plant_{name}.json','w'))
        if item: write(R,name,model(name))
model=lambda n:{'type':'minecraft:model','model':'stalin:item/train_plant_'+n}
CMD='minecraft:custom_model_data'
def write(R,name,m): json.dump({'model':m},open(R+f'items/train_plant_{name}.json','w'))
def flag(i,yes,no=None): return {'type':'minecraft:condition','property':CMD,'index':i,'on_true':model(yes),'on_false':model(no) if no else {'type':'minecraft:empty'}}
def needles(i,name): return {'type':'minecraft:range_dispatch','property':CMD,'index':i,'entries':[{'threshold':round((q-.5)/(STEPS-1),3),'model':model(f'{name}_{q}')} for q in range(1,STEPS)],'fallback':model(f'{name}_0')}
def all_of(*m): return {'type':'minecraft:composite','models':list(m)}

def boiler(R):
    m=P('boiler'); b=m.b
    b((0,0,0),(5,.4,5),'concrete'); b((.3,.4,.3),(4.7,6.6,4.7),'steel')
    for y in(.4,2.9,5.0,6.4): b((.2,y,.2),(4.8,y+.22,4.8),'frame')                          # beams around it
    for x in(.14,4.6):
        for z in(.14,4.6): b((x,.4,z),(x+.26,6.75,z+.26),'frame')
    for x in(1.35,3.4): b((x,.62,4.62),(x+.2,6.4,4.8),'frame')
    b((1.35,.8,.12),(3.65,2.72,.3),'frame'); b((1.5,.95,.06),(3.5,2.6,.12),'dark')          # the fire door
    for x in(1.45,3.42): b((x,1.05,.02),(x+.14,1.35,.08),'silver'); b((x,2.2,.02),(x+.14,2.5,.08),'silver')
    b((1.2,.4,-.02),(3.8,.62,.2),'hazard')
    b((.42,.95,.24),(1.05,2.6,.3),'vent'); b((3.95,.95,.24),(4.58,2.6,.3),'vent')
    b((1.3,3.22,.2),(3.7,4.86,.3),'frame'); m.gauge(1.92,4.02,.2,.5,'heat'); m.gauge(3.08,4.02,.2,.5,'steam')
    b((.45,3.3,.2),(1.08,4.7,.3),'rust'); b((.5,3.36,.17),(1.03,4.64,.2),'vent')              # the switch box, and the lamps
    b((3.92,3.3,.2),(4.55,4.7,.3),'frame'); m.label(4.235,4.42,.19,.17,'water'); m.label(4.235,3.72,.19,.17,'fire')
    m.label(2.5,5.75,.29,.3,'danger')
    m.cyl('x',(.5,7.35,1.5),4,.85,'silver',12)                                                # the steam drum
    for x in(.95,2.4,3.85): m.cyl('x',(x,7.35,1.5),.2,.9,'frame',12)
    for x in(.8,3.9): b((x,6.6,.9),(x+.3,7,2.1),'frame')
    for x in(.45,4.55): m.cyl('y',(x,5.2,1.5),1.6,.14,'silver',8)
    m.cyl('y',(2.5,8.1,1.5),.3,.42,'frame',12)
    b((1.7,6.6,2.75),(3.3,7.3,4.25),'steel'); b((1.45,7.3,2.6),(3.55,7.95,4.4),'frame'); b((1.6,7.96,2.75),(3.4,8.0,4.25),'coal')      # coal falls in here
    b((1.7,3.4,4.7),(3.3,5.0,5),'frame'); m.cyl('z',(.6,.5,0),.4,.3,'frame',8)
    for i in range(12): b((4.8,.7+i*.5,2.2),(4.86,.78+i*.5,2.8),'yellow')                     # a ladder
    for z in(2.14,2.78): b((4.8,.4,z),(4.9,7.4,z+.08),'yellow')
    m.save(R,'boiler_body',False)
    def part(n,f): q=P('boiler'); f(q); q.save(R,n,False)
    bars=lambda q,t,g:(q.b((1.62,1.08,.04),(3.38,2.46,.06),t,uv=(0,0,16,16),glow=g),[q.b((x,1.02,-.03),(x+.09,2.52,.04),'dark') for x in(1.86,2.17,2.455,2.74,3.05)])
    part('boiler_fire',lambda q:(bars(q,'fire',15),q.b((4.12,3.42,.15),(4.35,3.6,.2),'lamber',glow=15))); part('boiler_cold',lambda q:(bars(q,'dark',0),q.b((4.12,3.42,.15),(4.35,3.6,.2),'loff')))
    part('boiler_wet',lambda q:q.b((4.12,4.08,.15),(4.35,4.28,.2),'lgreen',glow=15)); part('boiler_dry',lambda q:q.b((4.12,4.08,.15),(4.35,4.28,.2),'lred',glow=15))
    for i in range(STEPS): part(f'boiler_heat_{i}',lambda q:q.needle(1.92,4.02,.2,.5,i)); part(f'boiler_steam_{i}',lambda q:q.needle(3.08,4.02,.2,.5,i))
    write(R,'boiler',all_of(model('boiler_body'),flag(0,'boiler_fire','boiler_cold'),flag(1,'boiler_wet','boiler_dry'),needles(0,'boiler_heat'),needles(1,'boiler_steam')))

STAGE=((.7,1.2,1.2),(1.9,1.3,1.5),(3.2,1.4,1.8),(4.6,1.2,2.05))           # where a part of the turbine begins, how long and how wide it is
AXIS=2.85
def turbine(R):
    m=P('turbine'); b=m.b; c=lambda x:(x,AXIS,2.5)
    b((0,0,0),(12,.6,5),'concrete'); b((0,.6,0),(12,.68,.16),'hazard'); b((0,.6,4.84),(12,.68,5),'hazard')
    for x,L,r in STAGE:                                                                       # the cover is open at the front, so everyone sees the blades. Plank 0 is up, 4 is the back, 12 the front
        m.ring('x',c(x),L,r,.14,'steel',16,skip=(11,12,13,14)); m.ring('x',c(x-.09),.18,r+.12,.3,'frame',16,skip=(11,12,13,14))
    m.ring('x',c(5.7),.18,2.17,.3,'frame',16,skip=(11,12,13,14))
    for g in(0,45,90,135): m.b((.6,AXIS-1.05,2.5-.43),(.72,AXIS+1.05,2.5+.43),'steel',rot=('x',g,c(.6)))       # the closed small end
    for g in(0,45,90,135): m.b((5.8,AXIS-1.95,2.5-.81),(5.95,AXIS+1.95,2.5+.81),'steel',rot=('x',g,c(5.8)))
    b((.9,.6,1.2),(5.6,1.15,3.8),'frame'); b((.45,.6,.35),(6.0,1.0,.5),'yellow')
    for x in(.45,2.25,4.05,5.85): b((x,.6,.35),(x+.15,1.5,.5),'yellow')
    b((.45,1.4,.38),(6.0,1.5,.47),'yellow')
    m.cyl('y',(1.5,3.8,2.5),1.05,.42,'silver',12); m.cyl('y',(1.5,4.8,2.5),.3,.55,'frame',12)          # steam comes in from above
    b((5.8,1.0,3.9),(7.2,2.2,4.75),'frame'); m.cyl('z',(6.5,1.6,4.5),.5,.6,'frame',12)
    b((6.0,.6,1.6),(6.9,1.6,3.4),'frame'); m.cyl('x',c(5.95),1.05,.4,'brass',12); m.cyl('x',c(6.3),.35,.72,'red',12)
    b((7.1,.6,.8),(11.4,1.3,4.2),'frame'); m.cyl('x',c(7.0),4.4,1.72,'green',16)                 # the generator
    for x in(7.35,8.05,8.75,9.45,10.15,10.85): m.cyl('x',c(x),.18,1.84,'greend',16)
    m.cyl('x',c(11.4),.25,1.1,'greend',12)
    b((8.2,4.4,1.7),(10.2,4.95,3.3),'frame'); [b((8.45+i*.62,4.95,2.4),(8.65+i*.62,5.5,2.6),'rust') for i in range(3)]; b((7.6,1.7,.66),(8.6,2.5,.8),'yellow'); b((7.68,1.78,.64),(8.52,2.42,.66),'dark')
    m.save(R,'turbine',n=3,looks=60)
    m=P.free(4,(0,0,0)); m.cyl('x',(-2.75,0,0),5.6,.26,'brass',8)                              # what turns: x 0 is 3.35 blocks from the left end
    for i,(x,r) in enumerate(((-2.35,.95),(-1.75,1.0),(-1.05,1.25),(-.45,1.3),(.25,1.52),(.95,1.6),(1.65,1.8),(2.2,1.85))):
        m.cyl('x',(x-.08,0,0),.2,.5+i*.03,'frame',8)
        for q in range(8): g=q*22.5+i*6; m.b((x-.05+q*.003,-r,-.1),(x+.07+q*.003,r,.1),'blade',rot=('x',g,(x,0,0)))
    m.save(R,'rotor',n=3,looks=60)

def chimney(R):
    m=P('chimney'); b=m.b; b((0,0,0),(3,2.2,3),'concrete'); b((.1,2.2,.1),(2.9,2.4,2.9),'frame'); b((.7,3.4,0),(2.3,5.0,.5),'frame')
    for i in range(7): y=2.4+i*2.1; m.cyl('y',(1.5,y,1.5),2.1,1.25-i*.055,'red' if i in(4,6) else 'concrete',12)
    for i in(2,4,6): m.cyl('y',(1.5,2.4+i*2.1-.08,1.5),.14,1.32-i*.055,'frame',12)
    m.cyl('y',(1.5,17.05,1.5),.03,.7,'black',12)
    for i in range(26): b((2.72,2.8+i*.5,1.25),(2.78,2.86+i*.5,1.75),'dark')
    for z in(1.2,1.72): b((2.72,2.4,z),(2.8,15.6,z+.07),'dark')
    m.save(R,'chimney',n=3,looks=60); m.smoke(R,'chimney_thin','smokethin',1.5,16.4,1.5,9,9); m.smoke(R,'chimney_thick','smoke',1.5,16.4,1.5,10,10.5)

def cooler(R):
    H=15.4; n=20; wide=lambda t:4.0+2.35*((t-.7)/.7)**2*(1 if t<.7 else 1.6)                  # the shape of a real one
    m=P('cooler'); c=(6.5,0,6.5); k=11; h=(H-1.4)/k
    for i in range(k):
        m.ring('y',(6.5,1.4+i*h,6.5),h+.01,min(6.35,wide((i+.5)/k)),.32,'shell',n)
    m.ring('y',(6.5,1.25,6.5),.3,6.42,.5,'frame',n); m.ring('y',(6.5,H-.12,6.5),.3,wide(1)+.12,.5,'concrete',n)
    for i in range(10):
        g=i*36; g=g-360 if g>180 else g; m.b((6.3,0,6.5+5.75),(6.7,1.5,6.5+6.2),'concrete',rot=('y',g,c) if g else None)
    m.ring('y',(6.5,0,6.5),.45,6.4,.3,'concrete',n); m.cyl('y',(6.5,.02,6.5),.25,6.12,'blue',n); m.cyl('z',(6.5,1.6,.05),1.6,.6,'frame',12)
    m.save(R,'cooler',n=2,looks=50); m.smoke(R,'cooler_thin','steamthin',6.5,14.6,6.5,13,10.5); m.smoke(R,'cooler_thick','steam',6.5,14.6,6.5,15,10.8)

def bunker(R):
    def body(full):
        m=P('bunker'); b=m.b; b((0,0,0),(7,.3,7),'concrete')
        for a,q in(((0,.3,0),(7,1.5,.5)),((0,.3,6.5),(7,2.6,7)),((0,.3,.5),(.5,2.6,6.5)),((6.5,.3,.5),(7,1.5,2.6)),((6.5,.3,4.4),(7,1.5,6.5))): b(a,q,'concrete')
        b((0,1.5,0),(7,1.62,.52),'hazard'); b((0,2.6,6.48),(7,2.7,7),'frame'); b((0,2.6,.5),(.52,2.7,6.5),'frame'); b((2.9,.3,-.06),(4.1,1.35,0),'frame'); m.label(3.5,1.12,-.05,.2,'coal')
        if full:
            r=random.Random(4)
            for i,(q,h) in enumerate(((.5,.75),(.95,1.25),(1.4,1.75),(1.9,2.2),(2.45,2.55))): b((q,.3,q+.15*i*0),(6.5-i*.28,h,6.5-q+.4 if i else 6.5),'coal')
            for _ in range(46):
                x,z=r.uniform(.8,6.0),r.uniform(.8,6.1); q=min(x-.5,z-.5,6.6-x,6.6-z); h=.55+min(1.95,q*.95); w=r.uniform(.16,.34); b((x-w,h-.2,z-w),(x+w,h+r.uniform(.08,.24),z+w),'coal')
        else: b((.5,.3,.5),(6.5,.42,6.5),'coal')
        return m
    body(True).save(R,'bunker'); body(False).save(R,'bunker_empty')

def pump(R):
    def body(on):
        m=P('pump'); b=m.b; b((0,0,1),(3,.35,5),'concrete'); b((.7,.35,1.5),(2.3,.6,4.2),'frame')
        m.cyl('z',(1.5,1.15,1.6),1.1,.72,'blue',12); m.cyl('z',(1.5,1.15,1.5),.18,.84,'frame',12); m.cyl('z',(1.5,1.15,2.65),.18,.84,'frame',12)
        m.cyl('z',(1.5,1.15,2.8),1.3,.5,'steel',12); [m.cyl('z',(1.5,1.15,3.0+i*.27),.1,.57,'frame',12) for i in range(4)]
        m.cyl('z',(1.5,1.15,-.6),2.2,.32,'blue',12); m.cyl('y',(1.5,-3,-.6),4.4,.32,'blue',12); m.cyl('y',(1.5,-3.2,-.6),.5,.5,'grate',12); m.cyl('z',(1.5,1.15,.6),.2,.44,'silver',12)
        b((2.35,.35,2.2),(2.6,1.9,2.5),'frame'); b((2.2,1.4,2.1),(2.75,2,2.16),'frame'); b((2.36,1.6,2.05),(2.58,1.82,2.1),'lgreen' if on else 'lred',glow=15)
        m.cyl('z',(1.5,.5,4.0),1,.26,'blue',8); m.cyl('z',(1.5,.5,4.8),.2,.36,'silver',8); return m
    body(True).save(R,'pump'); body(False).save(R,'pump_off')

def wall(R):
    """The screens in the middle are texts that the plugin writes. Flags 0-3: boiler is on, 4: running, 5: fuse blown. Flags 6-9: there is such a boiler. Numbers: heat, steam, made, used, store."""
    DIAL=(('heat',6.15,3.95,.48),('steam',7.25,3.95,.48),('power',8.3,3.95,.48),('use',6.65,2.72,.48),('store',7.8,2.72,.48))
    m=P('wall'); b=m.b; b((0,0,2.3),(9,4.7,3),'steel'); b((0,4.7,2.2),(9,4.85,3),'frame'); b((0,0,2.2),(9,.25,2.3),'frame')
    for x in(0,2.55,5.5,8.88): b((x,.25,2.2),(x+.12,4.7,2.3),'frame')
    b((2.78,1.95,2.2),(5.4,4.55,2.3),'dark'); b((2.86,2.03,2.16),(5.32,4.47,2.2),'black')                 # the screen
    b((.3,1.9,2.22),(2.4,4.5,2.3),'frame'); m.label(1.35,4.25,2.21,.24,'boilers')
    for i in range(4): m.label(.62,3.72-i*.5,2.21,.24,f'b{i+1}')
    for n,x,y,r in DIAL: m.gauge(x,y,2.24,r,n)
    b((0,0,.35),(9,.95,1.9),'steel'); b((0,0,.25),(9,.2,.35),'frame'); m.b((-.05,1.02,.2),(9.05,1.14,1.95),'desk',rot=('x',-9,(0,1.05,.2))); b((-.06,.86,.16),(9.06,1.02,.24),'hazard')
    for x in(.0,2.44,4.86,8.9): b((x,.2,.3),(x+.1,.95,.35),'frame')
    b((2.9,1.15,.55),(4.3,1.24,1.55),'yellow'); m.cyl('y',(3.6,1.2,1.05),.16,.3,'dark',12); m.label(3.6,.55,.34,.24,'stop')                    # the red button
    b((6.6,1.2,.8),(8.4,1.3,1.5),'frame'); b((5.0,1.2,.7),(5.9,1.32,1.5),'frame'); m.label(5.45,.55,.34,.24,'fuse')
    for i in range(6): b((6.75+i*.27,1.3,.95),(6.93+i*.27,1.36,1.1),('desk','red','desk','yellow','desk','desk')[i]); b((6.75+i*.27,1.33,1.2),(6.93+i*.27,1.39,1.35),'desk')
    for i in range(4): b((.35+i*.6,1.16,.6),(.75+i*.6,1.25,1.3),'dark'); m.label(.55+i*.6,.72,.34,.2,f'b{i+1}')
    m.save(R,'wall_body',False,n=3)
    def part(n,f): q=P('wall'); f(q); q.save(R,n,False)
    for i in range(4):
        x=.55+i*.6; y=3.72-i*.5
        part(f'wall_on_{i}',lambda q:(q.b((x-.05,1.2,.9),(x+.05,1.72,1.0),'silver',rot=('x',28,(x,1.2,.95))),q.b((x-.1,1.68,.85),(x+.1,1.86,1.05),'lgreen',glow=12,rot=('x',28,(x,1.2,.95))),q.b((1.0,y-.13,2.18),(2.2,y+.13,2.23),'lgreen',glow=15)))
        part(f'wall_off_{i}',lambda q:(q.b((x-.05,1.2,.9),(x+.05,1.72,1.0),'silver',rot=('x',-28,(x,1.2,.95))),q.b((x-.1,1.68,.85),(x+.1,1.86,1.05),'red',rot=('x',-28,(x,1.2,.95))),q.b((1.0,y-.13,2.18),(2.2,y+.13,2.23),'loff')))
    part('wall_stop_up',lambda q:q.cyl('y',(3.6,1.34,1.05),.2,.4,'red',12)); part('wall_stop_down',lambda q:(q.cyl('y',(3.6,1.26,1.05),.12,.4,'lred',12)))
    part('wall_fuse_ok',lambda q:(q.b((5.36,1.3,.95),(5.54,1.75,1.1),'green'),q.b((5.36,1.34,1.25),(5.54,1.42,1.4),'lgreen',glow=15))); part('wall_fuse_out',lambda q:(q.b((5.36,1.3,.85),(5.54,1.42,1.2),'red'),q.b((5.36,1.34,1.25),(5.54,1.42,1.4),'lred',glow=15)))
    for n,x,y,r in DIAL:
        for i in range(STEPS): part(f'wall_{n}_{i}',lambda q:q.needle(x,y,2.24,r,i))
    both=lambda i:{'type':'minecraft:condition','property':CMD,'index':6+i,'on_true':flag(i,f'wall_on_{i}',f'wall_off_{i}'),'on_false':{'type':'minecraft:empty'}}
    write(R,'wall',all_of(model('wall_body'),*[both(i) for i in range(4)],flag(4,'wall_stop_up','wall_stop_down'),flag(5,'wall_fuse_out','wall_fuse_ok'),*[needles(i,'wall_'+d[0]) for i,d in enumerate(DIAL)]))

RUNS=(8,4,2,1)
def pipes(R):
    """Pieces that lie along z with their middle at 0. A long way is made of a few of them, stretched a little."""
    for n,r,c,ring,rc,sides in(('steam',.42,'silver',.52,'yellow',12),('water',.26,'blue',.33,'silver',8),('out',.6,'pale',.72,'blue',12)):
        for L in RUNS:
            m=P.free(3); m.cyl('z',(0,0,-L/2),L,r,c,sides)
            for i in range(max(1,L//2)): m.cyl('z',(0,0,-L/2+(1 if L>1 else .5)+i*2-.09),.18,ring,rc,sides)
            m.save(R,f'pipe_{n}_{L}')
        m=P.free(3); q=r*1.18; m.b((-q,-q,-q),(q,q,q),c); m.b((-q-.05,-.1,-q-.05),(q+.05,.1,q+.05),rc); m.save(R,f'pipe_{n}_join')
    for L in RUNS:                                                                              # the smoke pipe, square
        m=P.free(3); m.b((-.75,-.75,-L/2),(.75,.75,L/2),'rust'); [m.b((-.83,-.83,-L/2+z),(.83,.83,-L/2+z+.16),'frame') for z in([0,L-.16] if L<3 else [0,L/2-.08,L-.16])]; m.save(R,f'duct_{L}')
    m=P.free(6); m.b((-.12,-8,-.12),(.12,0,.12),'frame'); m.b((-.35,-8,-.35),(.35,-7.8,.35),'concrete'); m.save(R,'post')          # 8 high under a pipe or a belt, the plugin makes it as high as needed

def belts(R):
    """The top of the belt is y 0. It drives to the front, that is low z. The coal moves in the texture."""
    for full in(1,0):
        for L in RUNS:
            m=P.free(3); b=m.b; b((-.72,-.08,-L/2),(.72,0,L/2),'belt'); b((-.6,-.42,-L/2),(.6,-.34,L/2),'belt')
            for x in(-.9,.72): b((x,-.34,-L/2),(x+.18,.16,L/2),'yellow')
            for i in range(L): z=-L/2+i+.5; m.cyl('x',(-.78,-.21,z),1.56,.12,'silver',8); b((-.96,-.28,z-.1),(-.9,-.08,z+.1),'dark'); b((.9,-.28,z-.1),(.96,-.08,z+.1),'dark')
            if full:
                n=max(1,L//4)
                for i in range(n):                                                               # two heaps, one on the other. The uv is as long as the piece, so the coal runs on into the next one
                    l=L/n; z=-L/2+i*l
                    for w,h,o in((.62,.16,0),(.38,.3,.02)):
                        p=lambda f,uv:m.box((-w,0,z),(w,h,z+l),'plant_coalrun',faces=(f,),uv=uv)
                        p('up',(o*16,0,o*16+w*8,l*4))
                        for f in('east','west'): p(f,(0,0,h*4,l*4)); m.e[-1]['faces'][f]['rotation']=90 if f=='east' else 270
            m.save(R,f"belt_{L}{'' if full else '_empty'}")
    m=P.free(3); b=m.b; m.cyl('x',(-.8,-.2,0),1.6,.34,'frame',12); b((-1,-.55,-.45),(-.85,.3,.45),'frame'); b((.85,-.55,-.45),(1,.3,.45),'frame'); m.save(R,'belt_end')
    m=P.free(3); b=m.b; b((-.5,-.9,-.5),(.5,-.34,.5),'frame'); m.save(R,'belt_drop')

def items(R):
    s=lambda n:SIZE[n][3]/16
    at=lambda n,*parts:[(q,(0,LIFT[n],0),s(n),1) for q in parts]
    pictures_of(R,{'plant_boiler':(at('boiler','plant_boiler_body','plant_boiler_fire','plant_boiler_wet','plant_boiler_heat_7','plant_boiler_steam_6'),(-9,8,-16),(0,4,0),36),'plant_turbine':(at('turbine','plant_turbine')+[('plant_rotor',(-2.65,AXIS,0),4/16,1)],(-7,9,-18),(0,2.6,0),38),
        'plant_chimney':(at('chimney','plant_chimney'),(-14,16,-30),(0,8.5,0),34),'plant_bunker':(at('bunker','plant_bunker'),(-8,8,-12),(0,.8,0),40),'plant_cooler':(at('cooler','plant_cooler'),(-16,16,-34),(0,7.6,0),32),'plant_pump':(at('pump','plant_pump'),(-6,4.6,-7),(0,.2,0),46),
        'plant_wall':(at('wall','plant_wall_body',*[f'plant_wall_on_{i}' for i in range(4)],'plant_wall_stop_up','plant_wall_fuse_ok','plant_wall_heat_7','plant_wall_steam_6','plant_wall_power_5','plant_wall_use_4','plant_wall_store_8'),(-6,6,-11),(0,2.1,0),44)})

def make(R):
    textures(R)
    with ProcessPoolExecutor(6) as e: list(e.map(one,[(f.__name__,R,WIDE) for f in(cooler,turbine,chimney,wall,boiler,bunker,pump,pipes,belts)]))
    items(R)
def one(a): WIDE.update(a[2]); globals()[a[0]](a[1])

if __name__=='__main__': make('build/train/assets/stalin/')

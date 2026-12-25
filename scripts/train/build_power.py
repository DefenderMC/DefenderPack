"""The power station's machines, wire poles, wire and cable, the control screen and the item pictures. Called by make_train_pack.py.
Machines are in blocks: x across, y up, z from the front to the back, 16 texture pixels a block. The plugin shows them 4 times their size, poles 6 times, wires 3 times."""
import json,math,os,random
from PIL import Image,ImageDraw
import pixelfont as u
from train.thin import thin
GOLD,RED,DARK,STEEL=(248,196,60),(176,30,34),(30,28,32),(126,132,142)
AX={'north':(0,1),'south':(0,1),'east':(2,1),'west':(2,1),'up':(0,2),'down':(0,2)}
def grain(im,seed,k=5):
    r=random.Random(seed); p=im.load()
    for x in range(im.width):
        for y in range(im.height): n=r.randint(-k,k); p[x,y]=tuple(max(0,min(255,v+n)) for v in p[x,y][:3])+p[x,y][3:]
    return im
def textures(R):
    S=lambda im,n:im.save(R+f'textures/item/train_p_{n}.png'); new=lambda c:Image.new('RGB',(64,64),c)
    im=new((112,98,92)); d=ImageDraw.Draw(im); r=random.Random(1)                        # bricks, 4 rows a block
    for row in range(16):
        for i in range(-1,9): c=r.choice(((150,82,66),(140,74,60),(158,90,72),(132,68,56))); d.rectangle((i*8+row%2*4,row*4,i*8+row%2*4+6,row*4+2),fill=c)
    S(grain(im,1),'brick')
    im=new((158,157,154)); d=ImageDraw.Draw(im); [d.line(q,fill=(126,125,122)) for i in range(4) for q in((0,i*16+15,63,i*16+15),(i*16+15,0,i*16+15,63))]; S(grain(im,2),'stone')
    im=new((72,72,78)); d=ImageDraw.Draw(im); [d.line(q,fill=(48,48,54)) for i in range(4) for q in((0,i*16+15,63,i*16+15),(i*16+15,0,i*16+15,63))]; S(grain(im,3),'slate')
    for n,c in(('oak',(168,134,82)),('spruce',(112,82,48))):
        im=new(c); d=ImageDraw.Draw(im); q=tuple(int(v*.72) for v in c)
        for i in range(16): d.line((0,i*4+3,63,i*4+3),fill=q); [d.line((x,i*4,x,i*4+3),fill=q) for x in((7+i*13)%32,(7+i*13)%32+32)]
        S(grain(im,n),n)
    im=new((194,108,78)); d=ImageDraw.Draw(im); [d.rectangle((x*16,y*16,x*16+15,y*16+15),outline=(160,82,58)) for x in range(4) for y in range(4)]; [d.line((x*16+2,y*16+2,x*16+13,y*16+2),fill=(226,146,112)) for x in range(4) for y in range(4)]; S(grain(im,4),'copper')
    im=new((26,26,28)); d=ImageDraw.Draw(im); r=random.Random(6)
    for _ in range(230): x,y=r.randint(0,62),r.randint(0,62); k=r.choice(((44,44,48),(16,16,18),(58,58,64))); d.rectangle((x,y,x+r.randint(1,4),y+r.randint(1,3)),fill=k)
    S(im,'coal')
    for n,c in(('dark',DARK),('steel',STEEL),('red',RED),('gold',GOLD),('white',(226,226,230)),('lamp',(255,244,196)),('off',(56,52,54)),('green',(88,214,112)),('insul',(124,60,44)),('pole',(140,146,152)),('wire',(70,52,42)),('lcd',(24,58,38)),('lcdon',(255,176,72))): S(grain(new(c),n,3),n)
    im=Image.new('RGBA',(128,128)); d=ImageDraw.Draw(im); X=lambda r,a:(64+r*128/6.2*math.cos(a),64+r*128/6.2*math.sin(a))    # the side of the water wheel, 6.2 blocks wide
    for i in range(8): a=i*math.pi/4; q=.13; n=(-math.sin(a)*q*128/6.2,math.cos(a)*q*128/6.2); p,e=X(.2,a),X(2.85,a); d.polygon([(p[0]-n[0],p[1]-n[1]),(e[0]-n[0],e[1]-n[1]),(e[0]+n[0],e[1]+n[1]),(p[0]+n[0],p[1]+n[1])],fill=(112,82,48,255))
    ring=[X(3.06,(i+.5)*math.pi/8) for i in range(16)]; hole=[X(2.7,(i+.5)*math.pi/8) for i in range(16)]; k=Image.new('L',(128,128)); e=ImageDraw.Draw(k); e.polygon(ring,fill=255); e.polygon(hole,fill=0); im.paste(Image.new('RGBA',(128,128),(*GOLD,255)),(0,0),k); S(grain(im,8),'spokes')
    def moving(n,frames,time): o=Image.new('RGBA',(frames[0].width,frames[0].height*len(frames))); [o.paste(f,(0,i*f.height)) for i,f in enumerate(frames)]; S(o,n); json.dump({"animation":{"frametime":time,"interpolate":True}},open(R+f'textures/item/train_p_{n}.png.mcmeta','w'))
    F=[]
    for f in range(8):                                                                    # fire behind the boiler door
        r=random.Random(f); im=Image.new('RGBA',(16,16),(196,70,20,255)); d=ImageDraw.Draw(im)
        for x in range(0,16,2): h=r.randint(4,13); d.rectangle((x,15-h,x+1,15),fill=(255,150,40,255)); d.rectangle((x,15-h//2,x+1,15),fill=(255,226,110,255))
        F.append(im)
    moving('fire',F,3); F=[]
    r=random.Random(9); puffs=[(i/9,r.uniform(-.12,.12),r.uniform(.8,1.2)) for i in range(9)]    # smoke that rises for ever: every puff goes from the bottom to the top in 16 pictures
    for f in range(16):
        im=Image.new('RGBA',(128,192)); a=im.load(); L=[]
        for p,dx,s in puffs: h=(p+f/16)%1; L.append((64+dx*128*(.3+h)+h*14,192-h*200,(15+h*34)*s,150*min(1,h*6)*(1-h)**1.1))
        for x in range(0,128,4):
            for y in range(0,192,4):
                t=0
                for X,Y,q,o in L: g=max(0,1-math.hypot(x+2-X,y+2-Y)/q); t=t+(1-t/255)*o*min(1,g*1.6)
                if t>6: [a.__setitem__((x+i,y+j),(206,206,212,int(min(200,t)))) for i in range(4) for j in range(4)]
        F.append(im.resize((32,48),0))
    moving('smoke',F,4)
class M:
    """Boxes in blocks. U is how many model units a block is, o the place that comes to the middle of the model."""
    def __init__(s,U,o): s.U,s.o,s.e=U,o,[]
    def box(s,a,b,c,faces=None,rot=None,glow=0,uv=None):
        cut=[max(1,math.ceil((y-x)*4/16-1e-6)) if not uv else 1 for x,y in zip(a,b)]        # one texture is 4 blocks big, longer boxes are cut so it repeats
        for i in range(cut[0]):
            for j in range(cut[1]):
                for k in range(cut[2]):
                    n=(i,j,k); p=[x+(y-x)*q/w for x,y,q,w in zip(a,b,n,cut)]; q=[x+(y-x)*(q+1)/w for x,y,q,w in zip(a,b,n,cut)]; F={}
                    for f,(g,h) in AX.items():
                        if faces and f not in faces: continue
                        z={'north':(2,0),'south':(2,1),'east':(0,1),'west':(0,0),'down':(1,0),'up':(1,1)}[f]
                        if n[z[0]]!=(cut[z[0]]-1 if z[1] else 0): continue                       # hidden between two parts
                        F[f]={'uv':list(uv) if uv else [0,0,round(max(.5,min(16,(q[g]-p[g])*4)),3),round(max(.5,min(16,(q[h]-p[h])*4)),3)],'texture':'#p_'+c}
                    t=lambda v:[round((x-y)*s.U+8,4) for x,y in zip(v,s.o)]; e={'from':t(p),'to':t(q),'faces':F}
                    assert all(-16<=v<=32 for v in e['from']+e['to']),(a,b,e)
                    if rot: e['rotation']={'axis':rot[0],'angle':rot[1],'origin':t(rot[2])}
                    if glow: e['light_emission']=glow
                    s.e.append(e)
        return s
    def save(s,R,name):
        print(name,'%d faces, %d can be seen'%thin(s.e,R))
        T=sorted({f['texture'][1:] for e in s.e for f in e['faces'].values()}); json.dump({'textures':{**{t:'stalin:item/train_'+t for t in T},'particle':'stalin:item/train_'+T[0]},'elements':s.e},open(R+f'models/item/train_{name}.json','w'))
        json.dump({'model':{'type':'minecraft:model','model':f'stalin:item/train_{name}'}},open(R+f'items/train_{name}.json','w')); print(name,len(s.e),'boxes')
# name: across, deep, and how high over the ground the middle of the model is. The same numbers are in Machine.java.
SIZE={'boiler':(3,3,2),'turbine':(5,3,2),'chimney':(2,2,6),'bunker':(6,6,2),'wheel':(8,2,3),'transformer':(3,3,2),'desk':(3,1,1)}
def boiler(m,on):
    m.box((0,0,0),(3,.4,3),'slate').box((.2,.4,.2),(2.8,3.4,2.8),'brick').box((.1,2.2,.1),(2.9,2.5,2.9),'gold').box((.5,3.4,.5),(2.5,3.9,2.5),'copper').box((1.25,3.9,1.25),(1.75,4.8,1.75),'steel')
    m.box((.8,.7,.05),(2.2,1.7,.2),'dark').box((1,.85,-.02),(2,1.55,.05),'fire' if on else 'off',uv=(0,0,16,16) if on else None,glow=15 if on else 0); [m.box((x,.85,-.05),(x+.06,1.55,-.02),'dark') for x in(1.22,1.47,1.72)]
    m.box((2.2,2.6,.08),(2.6,3,.2),'white').box((2.38,2.78,.05),(2.42,2.96,.08),'red')
def turbine(m,on):
    m.box((0,0,.2),(5,.5,2.8),'stone')
    for i,r in enumerate((.75,.95,1.15,.95)): x=.3+i*.55; m.box((x,1.5-r,1.5-r*.7),(x+.5,1.5+r,1.5+r*.7),'steel').box((x+.01,1.5-r*.7,1.5-r),(x+.49,1.5+r*.7,1.5+r),'steel').box((x+.2,1.5-r-.03,1.5-r*.5),(x+.3,1.5+r+.03,1.5+r*.5),'gold')
    m.box((2.4,1.35,1.35),(3,1.65,1.65),'gold').box((2.9,.5,.5),(4.8,2.5,2.5),'red'); [m.box((3.05+j*.42,.6,.4),(3.25+j*.42,2.4,2.6),'copper') for j in range(4)]; m.box((3.4,2.5,1.1),(4.3,2.9,1.9),'dark').box((3.7,2.9,1.35),(4,3,1.65),'green' if on else 'off',glow=15 if on else 0)
def chimney(m,on):
    m.box((.05,0,.05),(1.95,8.8,1.95),'brick').box((-.1,4.6,-.1),(2.1,5,2.1),'gold').box((-.1,8.6,-.1),(2.1,9.1,2.1),'gold').box((.4,9.1,.4),(1.6,9.14,1.6),'dark')
    if on: m.box((0,9.15,.99),(2,12,1.01),'smoke',('north','south'),uv=(0,0,16,16)).box((.99,9.15,0),(1.01,12,2),'smoke',('east','west'),uv=(0,0,16,16))
def bunker(m,on):
    m.box((0,0,.05),(6,.4,6),'stone').box((0,.4,5.6),(6,2.6,6),'spruce').box((0,.4,.1),(.4,2.6,5.6),'spruce').box((5.6,.4,.1),(6,1.4,5.6),'spruce')
    for o,z,h in((.45,1.05,1),(1.1,1.7,1.8),(1.8,2.4,2.6)): m.box((o,.4,z),(6-o,.4+h,5.55 if o<1 else 5.9-o*.8),'coal')
def wheel(m,on):
    c=(4,3,1)
    for i in range(16):
        g=lambda a,b,t:m.box(a,b,t,rot=('z',i*22.5,c)); g((3.88,5.5,-.1),(4.12,7.05,2.1),'oak')
    for z in(-.12,2.08): m.box((.9,-.1,z),(7.1,6.1,z+.04),'spokes',('north','south'),uv=(0,0,16,16))
    m.box((3.65,2.65,-.5),(4.35,3.35,2.5),'steel')
def transformer(m,on):
    m.box((0,0,.1),(3,.3,2.9),'stone').box((.4,.3,.6),(2.6,2.1,2.4),'dark'); [m.box((.55+j*.52,.5,.5),(.85+j*.52,1.9,2.5),'copper') for j in range(4)]
    for q in(.7,1.95): m.box((q,2.1,1.33),(q+.35,3.1,1.67),'insul').box((q-.1,2.4,1.23),(q+.45,2.5,1.77),'insul').box((q-.1,2.75,1.23),(q+.45,2.85,1.77),'insul').box((q+.1,3.1,1.43),(q+.25,3.25,1.57),'copper')
def desk(m,on):
    m.box((.05,0,.1),(2.95,1,.95),'dark').box((0,1,0),(3,1.12,1),'gold').box((.1,1.12,.62),(2.9,2.3,.92),'red').box((.25,1.25,.54),(1.6,2.15,.63),'lcdon' if on else 'lcd',glow=15)
    [m.box((1.8+i*.35,1.8,.54),(2+i*.35,2,.63),'green' if on and i==0 else 'lamp' if on else 'off',glow=15 if on else 0) for i in range(3)]; [m.box((.3+i*.5,1.12,.15),(.5+i*.5,1.25,.35),k) for i,k in enumerate(('red','gold','white','red','gold'))]
def poles(R):
    """x 0 is the pole, x 4 the wire, y 0 the bottom of the wire, 6.6 over the bottom of the bed."""
    U=16/6; o=(0,0,0); m=M(U,o); arms=lambda m:m.box((-.1,.86,-.06),(4.05,.98,.06),'pole').box((-.1,.1,-.05),(4.05,.2,.05),'pole').box((.4,.2,-.08),(.58,.86,.08),'insul').box((3.96,.0,-.04),(4.04,.92,.04),'pole')
    m.box((-.13,-8.9,-.13),(.13,1.3,.13),'pole').box((-.3,-6.9,-.3),(.3,-6.1,.3),'stone'); arms(m); m.save(R,'pole')
    m=M(U,o); m.box((-.13,-6.6,-.13),(.13,1.3,.13),'pole').box((-.1,-6.5,-.11),(2.55,-6.2,.11),'pole'); arms(m); m.save(R,'pole_side')
    m=M(16/3,o); [m.box((x,0.06,-.06),(x+.1,1,.06),'pole') for x in(-.55,.45)]; m.box((-.55,.02,-.05),(.55,.12,.05),'insul').box((-.7,.94,-.15),(.7,1,.15),'pole'); m.save(R,'hanger')       # made as high as the ceiling needs
    m=M(16/3,o); m.box((-.035,0,-4.5),(.035,.06,4.5),'wire').box((-.035,.86,-4.5),(.035,.92,4.5),'wire'); [m.box((-.015,.06,z-.015),(.015,.86,z+.015),'wire') for z in(-3.6,-1.8,0,1.8,3.6)]; m.save(R,'wire')
    M(16/3,o).box((-.035,0,-4.5),(.035,.06,4.5),'wire').save(R,'wire_low'); M(16/3,o).box((-.045,-.045,-4.5),(.045,.045,4.5),'dark').save(R,'cable')
def arm(R):
    """The arm on the roof of the middle car, in the car's own places: the wire is 5.744 over the rails."""
    from train import arrow_car as c; top=c.TOP+.28; T=5.744
    for name,up in(('arm_up',True),('arm_down',False)):
        m=M(1/c.U,(0,0,c.L/2)); z=c.L/2; m.box((-.6,top,z-.8),(.6,top+.08,z+.8),'dark')
        def bar(x,a,b):                                                                      # a tube from (z,y) to (z,y)
            n=math.dist(a,b); m.box((x-.04,a[1]-.04,a[0]),(x+.04,a[1]+.04,a[0]+n),'steel',rot=('x',-math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),(x,a[1],a[0])))
        h=(T-top)-.06 if up else .2
        for x in(-.42,.42): bar(x,(z-.55,top+.1),(z+.5,top+h*.5+.05))
        for x in(-.3,.3): bar(x,(z-.3,top+h),(z+.5,top+h*.5+.05))
        m.box((-.75,top+h,z-.42),(.75,top+h+.06,z-.18),'copper').box((-.92,top+h-.1,z-.36),(-.72,top+h+.03,z-.24),'copper').box((.72,top+h-.1,z-.36),(.92,top+h+.03,z-.24),'copper'); m.save(R,name)
# ---------- the control screen. Every button covers whole slots, so clicks land where the picture is.
def screen(R,res):
    prov=[{"type":"space","advances":{}}]; table=[]; cp=[0xE000]; os.makedirs(R+'font',exist_ok=True); os.makedirs(R+'textures/font',exist_ok=True)
    def glyph(name,im,top):
        im=im.convert('RGBA'); im.save(R+f'textures/font/train_{name}.png'); c=chr(cp[0]); cp[0]+=1; assert 13-top<=im.height and max(im.size)<=256,name
        prov.append({"type":"bitmap","file":f"stalin:font/train_{name}.png","height":im.height,"ascent":13-top,"chars":[c]}); table.append(f"{name}={ord(c)},{im.getchannel('A').getbbox()[2]+1}")
    def btn(t,on=False,col=(255,255,255)): im=Image.new('RGB',(72,18),(20,18,22)); d=ImageDraw.Draw(im); d.rectangle((1,1,70,15),fill=RED if on else (56,48,52),outline=GOLD if on else (90,80,84)); u.text(im,37,5,t,col,c=True,sh=False); return im
    H=222; bg=Image.new('RGBA',(176,H),(20,18,22,255)); d=ImageDraw.Draw(bg); d.rectangle((0,0,175,H-1),outline=GOLD); d.rectangle((2,2,173,16),fill=RED); u.text(bg,88,5,'POWER STATION',c=True); g=(170,160,150)
    for y,t in((22,'STORED'),(60,'FUEL LEFT'),(72,'WATER WHEELS'),(84,'MAKING'),(96,'TRAINS USE'),(113,'WIRE')): u.text(bg,8,y,t,g)
    d.rectangle((56,20,167,30),fill=(56,48,52,255)); d.line((7,107,168,107),fill=(90,80,84,255))
    # The game writes "Inventory" here in 0x404040, so this strip has the same colour and hides it.
    d.rectangle((4,126,171,138),fill=(64,64,64,255)); u.text(bg,88,129,'COAL, WOOD, BLAZE RODS, LAVA',(200,190,180),c=True,sh=False)
    bg.paste(btn('ADD FUEL',True),(7,139)); bg.paste(btn('SHOW BROKEN'),(97,157)); u.text(bg,88,200,'POWER CO.',GOLD,c=True)
    glyph('ui_bg',bg,0); glyph('ui_backup',btn('COAL: BACKUP'),139); glyph('ui_always',btn('COAL: ALWAYS'),139); glyph('ui_off',btn('TURN OFF',col=(255,150,140)),157); glyph('ui_on',btn('TURN ON',col=(120,230,140)),157)
    for i in range(7): glyph(f'ui_bar{i}',Image.new('RGBA',(1<<i,9),(255,)*4),21)
    for i in range(9): prov[0]["advances"][chr(0xE100+i)]=-(1<<i); prov[0]["advances"][chr(0xE110+i)]=1<<i
    json.dump({"providers":prov},open(R+'font/train_ui.json','w')); rows=[''.join(chr(c) if 33<=c<127 else '\0' for c in range(y*16,y*16+16)) for y in range(16)]
    for i,top in enumerate((22,36,48,60,72,84,96,113)): json.dump({"providers":[{"type":"space","advances":{" ":4}},{"type":"bitmap","file":"minecraft:font/ascii.png","height":8,"ascent":13-top,"chars":rows}]},open(R+f'font/train_l{i+1}.json','w'))
    table.append('ascii1='+','.join(str(4 if c==32 else u.game_width(chr(c))) for c in range(32,127))); open(res+'train.properties','w',newline='\n').write('\n'.join(table)+'\n')
def pictures_of(R,shots):
    """Item pictures drawn from the models: name -> (models, where the eye is, where it looks, how wide it sees)."""
    import numpy as np, render_scene as t
    from train.look_at_car import add
    def shot(names,eye,at,fov=30):
        def draw(full):
            s=t.Scene()
            if full: [add(s,n,eye,o,k,zs=z) for n,o,k,z in names]
            return t.render(s,eye,at,fov,(480,480)).convert('RGB')
        a,b=draw(True),draw(False); k=np.abs(np.asarray(a,int)-np.asarray(b,int)).sum(2)>6; v=a.convert('RGBA'); v.putalpha(Image.fromarray((k*255).astype('uint8'))); v=v.crop(v.getbbox()); v.thumbnail((62,62),Image.LANCZOS); o=Image.new('RGBA',(64,64)); o.paste(v,((64-v.width)//2,(64-v.height)//2)); o.putalpha(o.getchannel('A').point(lambda q:255 if q>110 else 0)); return o
    P={n:shot(*v) for n,v in shots.items()}
    for n,im in P.items():
        im.save(R+f'textures/item/train_item_{n}.png'); f=f'train_item_{n}'; json.dump({"parent":"minecraft:item/generated","textures":{"layer0":f"stalin:item/{f}"}},open(R+f'models/item/{f}.json','w')); json.dump({"model":{"type":"minecraft:model","model":f"stalin:item/{f}"}},open(R+f'items/{f}.json','w'))
def pictures(R): pictures_of(R,{**{n:([(n,(0,0,0),.25,1)],(-9,7,-15),(0,0,0),62) for n in SIZE},'pole':([('pole',(0,0,0),6/16,1),('wire',(4,0,0),3/16,.7)],(-9,3,-13),(1.5,-2.5,0),62)})
def make(R,res='../tables/'):
    textures(R)
    for n,(w,dp,up) in SIZE.items():
        for on in(False,True):
            if on and n in('bunker','wheel','transformer'): continue
            m=M(4,(w/2,up,dp/2)); globals()[n](m,on); m.save(R,n+('_on' if on else ''))
    poles(R); arm(R); screen(R,res); pictures(R)

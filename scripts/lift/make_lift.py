"""The models, textures, floor buttons and item pictures of the lift, style A. GLASS. Shapes, sizes and colours come from make_lift_preview.py.
Everything is in blocks, y 0 is the floor. The front is at low z: the game turns every item picture half round, so after Look.turn(side) it looks to that side. The same places are in Looks.java."""
import hashlib,json,os,re,shutil,sys,tempfile,zipfile
from PIL import Image,ImageDraw
from fonts import font
from train.build_power import M,grain
from train.thin import thin
A='assets/stalin/'
IRON,FRAME,DK,GL,LT,SCREEN,PLATE=(214,218,226),(196,200,208),(44,46,54),(150,200,228),(255,246,196),(14,16,22),(28,30,38)
COLOURS=dict(iron=IRON,frame=FRAME,floor=DK,cable=(30,31,36),light=LT,lightoff=(120,118,108),screen=SCREEN,plate=PLATE,go=(120,240,120),call=(255,196,70),off=(58,62,70),red=(150,60,50),copper=(194,108,78),steel=(126,132,142))
CABINS=(0,1,3,5,7,15)                                    # which sides have a door: 1 front, 2 low x, 4 back, 8 high x. All others are one of these, turned
def textures(R):
    os.makedirs(R+'textures/item',exist_ok=True); S=lambda im,n:im.save(R+f'textures/item/lift_{n}.png')
    for i,(n,c) in enumerate(COLOURS.items()):
        im=Image.new('RGB',(64,64),c); d=ImageDraw.Draw(im); k=lambda q:tuple(max(0,min(255,int(v*q))) for v in c)
        if n=='floor':                                   # rubber tiles, 4 in a block
            for x in range(0,64,8): d.line((x,0,x,63),fill=k(.8)); d.line((0,x,63,x),fill=k(.8)); [d.point((x+4,y+4),fill=k(1.35)) for y in range(0,64,8)]
        if n in('iron','frame'): [d.line((0,y,63,y),fill=k(.955)) for y in range(3,64,8)]
        S(grain(im,i+20,0 if n in('go','call','light','screen') else 3),n)
    for n,a in(('glass',.3),('leaf',.42)):               # a soft shine that runs across it
        im=Image.new('RGBA',(64,64),(*GL,int(a*255))); p=im.load()
        for x in range(64):
            for y in range(64):
                if (x+y)%32 in(6,7,8,11): p[x,y]=(214,234,246,int(a*255)+22)
        S(im,n)
class L(M):
    """M of the power station, with lift names. Its tool against hidden sides looks for train names, so it gets copies in another folder."""
    def save(s,R,name):
        T=tempfile.mkdtemp()+'/'; os.makedirs(T+'textures/item')
        for f in os.listdir(R+'textures/item'):
            if f.startswith('lift_'): shutil.copy(R+'textures/item/'+f,T+'textures/item/train_p_'+f[5:])
        print(f'lift_{name}: %d faces, %d can be seen'%thin(s.e,T),f'in {len(s.e)} boxes'); shutil.rmtree(T)
        for e in s.e:
            for f in e['faces'].values(): f['texture']='#'+f['texture'][3:]
        X=sorted({f['texture'][1:] for e in s.e for f in e['faces'].values()}); json.dump({'textures':{**{t:'stalin:item/lift_'+t for t in X},'particle':'stalin:item/lift_'+X[0]},'elements':s.e},open(R+f'models/item/lift_{name}.json','w'))
        json.dump({'model':{'type':'minecraft:model','model':f'stalin:item/lift_{name}'}},open(R+f'items/lift_{name}.json','w'))
def side(m,k):
    """A box of the front, turned to side k."""
    r=[lambda x,z:(x,z),lambda x,z:(z,-x),lambda x,z:(-x,-z),lambda x,z:(-z,x)][k]
    def b(a,c,t,**o):
        (x,z),(X,Z)=r(a[0],a[2]),r(c[0],c[2])
        if t in('glass','leaf'): o['faces']=('north','south') if k%2==0 else ('east','west')
        m.box((min(x,X),a[1],min(z,Z)),(max(x,X),c[1],max(z,Z)),t,**o)
    return b
def cabin(R,mask,lit):
    m=L(8,(0,0,0)); b=m.box; q=1.47; p=q-.12
    b((-q,-.1,-q),(q,.01,q),'floor'); b((-q,2.72,-q),(q,2.87,q),'iron'); b((-.5,2.63,-.5),(.5,2.72,.5),'light' if lit else 'lightoff',glow=15 if lit else 0); b((-.72,2.87,-.1),(.72,2.95,.1),'cable'); b((-.1,2.87,-.72),(.1,2.94,.72),'cable')     # a cross, because the cabin can be turned and the motor is not
    for x in(-q,p):
        for z in(-q,p): b((x,.01,z),(x+.12,2.72,z+.12),'iron')
    for k in range(4):
        s=side(m,k); g=-1.43,-1.41
        if not mask>>k&1: s((-p,.07,g[0]),(p,2.72,g[1]),'glass'); s((-p,.01,-1.45),(p,.07,-1.39),'iron'); continue
        for w in(-1,1):
            lo,hi=sorted((w*.5,w*p)); s((lo,.07,g[0]),(hi,2.3,g[1]),'glass'); s((lo,.01,-1.45),(hi,.07,-1.4),'iron'); lo,hi=sorted((w*.5,w*.545)); s((lo,.07,-1.45),(hi,2.3,-1.4),'iron')
        s((-p,2.3,-1.46),(p,2.38,-1.34),'iron'); s((-p,2.38,g[0]),(p,2.72,g[1]),'glass')
    m.save(R,f"glass_cabin_{mask}{'' if lit else '_dark'}")
def door(R,state):
    """z 0 is the middle of the block of the door, the front is the side of the floor."""
    m=L(8,(0,0,0)); b=m.box
    for w in(-1,1):
        x=lambda a,c:sorted((w*a,w*c)); (lo,hi)=x(1.2,1.5); b((lo,0,-.5),(hi,2.3,-.1),'frame')
        lo,hi=x(.5,1.2); b((lo,0,-.42),(hi,.1,-.28),'iron'); b((lo,.1,-.36),(hi,2.3,-.34),'glass',faces=('north','south')); lo,hi=x(.5,.55); b((lo,.1,-.38),(hi,2.3,-.32),'iron')
    b((-1.5,2.3,-.5),(1.5,3,-.1),'frame'); b((-1.5,2.26,-.46),(1.5,2.3,-.14),'iron'); b((-.38,2.44,-.52),(.38,2.86,-.5),'iron'); b((-.35,2.47,-.535),(.35,2.83,-.52),'screen')
    b((-.5,0,-.5),(.5,.012,.5),'iron')
    b((1.21,1.1,-.54),(1.49,1.6,-.5),'plate'); t,g={'on':('go',15),'call':('call',15),'dark':('off',0)}[state]; b((1.27,1.37,-.565),(1.43,1.52,-.54),t,glow=g); b((1.27,1.18,-.56),(1.43,1.33,-.54),'iron' if state!='dark' else 'off'); m.save(R,'glass_door_'+state)
def leaf(R):
    """Half of a sliding door, the same for the cabin and the floors."""
    m=L(8,(0,0,0)); b=m.box; b((-.22,.12,-.01),(.22,2.24,.01),'leaf',faces=('north','south')); b((-.25,.02,-.03),(.25,.12,.03),'iron'); b((-.25,2.24,-.025),(.25,2.28,.025),'iron')
    for x in(-.25,.22): b((x,.12,-.025),(x+.03,2.24,.025),'iron')
    m.save(R,'glass_leaf')
def panel(R):
    m=L(8,(0,0,0)); b=m.box; b((-.4,0,-.025),(.4,1.65,.025),'plate'); b((-.33,1.27,-.035),(.33,1.57,-.025),'screen')
    for x in(-.42,.4): b((x,-.02,-.03),(x+.02,1.67,.03),'iron')
    for y in(-.02,1.65): b((-.4,y,-.03),(.4,y+.02,.03),'iron')
    m.save(R,'panel')
def motor(R,on):
    m=L(8,(0,0,0)); b=m.box; b((-1.48,0,-1.48),(1.48,.2,1.48),'floor'); [b((-1.48,.2,z),(1.48,.26,z+.1),'steel') for z in(-1.48,1.38)]
    b((-.4,.2,-.42),(.4,.92,.42),'red'); [b((-.44,.3,z),(.44,.86,z+.07),'copper') for z in(-.33,-.12,.09,.29)]; b((-.3,.92,-.3),(.3,.98,.3),'steel'); b((-.12,.98,-.12),(.12,1.05,.12),'go' if on else 'off',glow=15 if on else 0)
    b((-.72,.44,-.06),(.72,.56,.06),'steel')             # the axle, and a wheel for each cable
    for x in(-.6,.6):
        for r in(0,45): b((x-.07,.5-.34,-.14),(x+.07,.5+.34,.14),'steel',rot=('x',r,(x,.5,0))); b((x-.07,.5-.14,-.34),(x+.07,.5+.14,.34),'steel',rot=('x',r,(x,.5,0)))
        b((x-.09,.43,-.07),(x+.09,.57,.07),'steel')
    b((-.36,.34,-.47),(.36,.8,-.42),'plate'); b((-.26,.5,-.49),(.26,.66,-.47),'call'); m.save(R,'motor'+('' if on else '_dark'))
def cable(R):
    m=L(16,(0,0,0)); [m.box((x-.03,0,-.03),(x+.03,1,.03),'cable') for x in(-.6,.6)]; m.save(R,'cable')      # one block long, the plugin stretches it
def buttons(R):
    """Round floor buttons 1 to 10 as letters: from E000 as they are, from E010 pressed."""
    os.makedirs(R+'font',exist_ok=True); os.makedirs(R+'textures/font',exist_ok=True); im=Image.new('RGBA',(320,64)); K=4; big=Image.new('RGBA',(320*K,64*K)); d=ImageDraw.Draw(big)
    for row,c in enumerate(((206,210,218),(255,196,70))):
        for i in range(10): x,y=i*32*K,row*32*K; d.ellipse((x+3,y+3,x+32*K-4,y+32*K-4),fill=(90,94,104)); d.ellipse((x+11,y+11,x+32*K-12,y+32*K-12),fill=c); d.text((x+16*K,y+16*K),str(i+1),font=font(18*K if i<9 else 15*K),fill=(24,26,32),anchor='mm')
    im=big.resize((320,64),Image.LANCZOS); im.save(R+'textures/font/lift_buttons.png')
    json.dump({'providers':[{'type':'bitmap','file':'stalin:font/lift_buttons.png','height':9,'ascent':8,'chars':[''.join(chr(0xE000+r*16+i) for i in range(10)) for r in(0,1)]}]},open(R+'font/lift.json','w'))
def pictures(R):
    """What one sees in the hand and in the pockets, drawn from the models."""
    import numpy as np, render_scene as t
    from lift import look as k
    for n,parts,eye,at,fov in(('motor',[('motor',(0,0,0))],(2.6,3.0,-4.6),(0,.25,0),41),('door',[('glass_door_on',(0,0,0)),('glass_leaf',(-.25,0,-.2)),('glass_leaf',(.25,0,-.2))],(2.0,2.1,-7),(0,1.5,0),29)):
        def shot(back):
            s=t.Scene(); E=np.array(eye,float); w=np.array(at)-E; w/=np.linalg.norm(w); r=np.cross(w,(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,w); s.poly([E+30*w+i*r+j*u for i,j in((-40,-40),(40,-40),(40,40),(-40,40))],back,lit=False); p=k.Pack(folder=R); [p.put(s,m,o,None,2,eye,half=False) for m,o in parts]; return np.asarray(t.render(s,eye,at,fov,(480,480)).convert('RGB'),float)
        a,b=shot((0,0,0)),shot((255,0,255)); al=1-np.abs(b-a)[...,[0,2]].mean(2)/255; al=np.clip(al,0,1); c=np.where(al[...,None]>.02,a/np.maximum(al[...,None],.02),0).clip(0,255); v=Image.fromarray(np.dstack([c,al*255]).astype('uint8')); v=v.crop(v.getbbox()); v.thumbnail((62,62),Image.LANCZOS); o=Image.new('RGBA',(64,64)); o.paste(v,((64-v.width)//2,(64-v.height)//2)); o.putalpha(o.getchannel('A').point(lambda q:0 if q<60 else 255 if q>200 else q)); f=f'lift_item_{n}'; o.save(R+f'textures/item/{f}.png')
        json.dump({'parent':'minecraft:item/generated','textures':{'layer0':f'stalin:item/{f}'}},open(R+f'models/item/{f}.json','w')); json.dump({'model':{'type':'minecraft:model','model':f'stalin:item/{f}'}},open(R+f'items/{f}.json','w'))
def make(R):
    for d in('models/item','items'): os.makedirs(R+d)
    textures(R); [cabin(R,m,l) for m in CABINS for l in(1,0)]; [door(R,s) for s in('on','call','dark')]; leaf(R); panel(R); motor(R,1); motor(R,0); cable(R); buttons(R); pictures(R)
if __name__=='__main__': make('build/lift/assets/stalin/')

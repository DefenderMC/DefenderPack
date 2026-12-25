"""The boring machine with its wagon, the project chest, the goal flag and the box of the station plan. Called by make_train_pack.py.
In blocks, z 0 is the front and the machine looks towards +z. For the machine y 0 is the bottom of the bed and the plugin puts the model on top of the rails."""
import json
from PIL import Image,ImageDraw
from train.build_power import M,grain,pictures_of
W,H,N=64,16,8
BL=(24,92,196)
def plan():
    """The rolled out station plan: blue paper with a white drawing."""
    im=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(im); d.rectangle((5,6,26,25),fill=(30,92,196),outline=(12,44,104)); [d.line((6,y,25,y),fill=(52,114,216)) for y in(10,14,18,22)]; [d.line((x,7,x,24),fill=(52,114,216)) for x in(10,15,20)]
    d.rectangle((8,9,23,10),fill='white'); [d.line((x,11,x,16),fill='white') for x in(10,15,21)]; d.rectangle((7,17,24,18),fill='white'); d.line((7,22,24,22),fill=(248,196,60)); d.line((7,20,24,20),fill=(150,190,250))
    for y in(3,25): d.rectangle((3,y,28,y+4),fill=(236,238,244),outline=(104,112,130)); d.line((4,y+3,27,y+3),fill=(196,202,214)); d.rectangle((1,y+1,3,y+3),fill=(196,34,38)); d.rectangle((28,y+1,30,y+3),fill=(196,34,38))
    return im.resize((64,64),0)
def flag():
    """The goal flag: blue cloth with a white arrow."""
    im=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(im); d.rectangle((6,2,8,29),fill=(150,112,66),outline=(84,58,30)); d.rectangle((9,4,28,17),fill=BL,outline=(12,44,104)); d.rectangle((12,10,20,11),fill='white'); d.polygon(((20,7),(25,10),(25,11),(20,14)),fill='white'); d.rectangle((3,28,12,30),fill=(196,200,208),outline=(96,102,116)); return im.resize((64,64),0)
def drum(o):
    """Steel with rows of gold teeth, o pixels further round."""
    im=Image.new('RGB',(W,H),(112,118,128)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,1),fill=(150,156,166)); d.rectangle((0,8,W,9),fill=(84,90,100))
    for r,y in((0,3),(5,11)):
        for x in range(r,W,10): d.rectangle((x,y,x+3,y+3),fill=(248,196,60)); d.line((x,y+3,x+3,y+3),fill=(150,104,24))
    q=Image.new('RGB',(W,H)); q.paste(im,(0,o)); q.paste(im,(0,o-H)); return q
def make(R):
    T=R+'textures/item/train_p_'
    drum(0).save(T+'drum.png'); s=Image.new('RGB',(W,H*N)); [s.paste(drum(i*H//N),(0,i*H)) for i in range(N)]; s.save(T+'drumon.png'); json.dump({'animation':{'width':W,'height':H,'frametime':1}},open(T+'drumon.png.mcmeta','w'))
    grain(Image.new('RGB',(64,64),(214,40,44)),'red2',3).save(T+'cloth.png'); grain(Image.new('RGB',(64,64),(232,226,206)),'paper',3).save(T+'paper.png')
    D=-(.5+1.9*3/16)
    def body(at):
        m=M(16/6,(0,0,0)); return m,lambda p,q,c,glow=0,**k: m.box((p[0],p[1]+D,at-q[2]),(q[0],q[1]+D,at-p[2]),c,glow=glow,**k)
    for on in(0,1):
        m,b=body(4); c='drumon' if on else 'drum'
        for y in(1.3,3.5,5.7):
            for a in(0,45): b((-3.3,y-.78,.17),(3.3,y+.78,1.73),c,uv=(0,0,16,16),faces=('north','south','up','down'),rot=('x',a,(0,y+D,4-.95)) if a else None)
            [b((x,y-.62,.33),(x+.1,y+.62,1.57),'gold') for x in(-3.42,3.32)]
        b((-3.1,.95,1.85),(3.1,6.6,2.5),'dark'); [b((x,.95,.9),(x+.09,6.4,1.9),'dark') for x in(-3.4,3.31)]
        b((-2.5,1.15,2.5),(2.5,5.6,11),'white'); b((-2.55,1.9,2.5),(2.55,2.6,11.02),'blue'); [b((x,3.5,z),(x+.06,4.8,z+l),'window') for x in(-2.55,2.49) for z,l in((3.4,2.2),(6.4,1.6),(8.6,1.6))]
        b((-1.6,2.9,11),(1.6,4.9,11.05),'window'); b((-2.3,5.6,3.4),(2.3,5.9,10.6),'steel'); [b((x,5.9,z),(x+.9,6.25,z+1.4),'dark') for x in(-1.6,.7) for z in(4.6,8)]
        [b((x,5.6,2.6),(x+.6,6.1,3),'lamp',15) for x in(-2,1.4)]; [b((x,3.0,11),(x+.35,3.3,11.08),'cloth',10) for x in(-2.3,1.95)]
        [b((x,.86,z),(x+.24,1.3,z+.8),'steel') for x in(-1.0,.76) for z in(3.4,4.8,8.4,9.8)]; m.save(R,'borer_on' if on else 'borer')
    m,b=body(14); b((-1.4,1.15,11.5),(1.4,1.5,17),'dark'); [b((x,.86,z),(x+.24,1.3,z+.8),'steel') for x in(-1.0,.76) for z in(11.9,13.1,14.9,16)]; b((-1.45,1.5,11.6),(1.45,2.0,16.95),'blue'); b((-.25,1.25,10.9),(.25,1.45,11.5),'steel')
    for i in range(4):
        for x in(-1.1,.1): z=11.8+i*1.27; b((x,2,z),(x+1,2.95,z+1.05),'oak'); b((x-.02,2.62,z-.02),(x+1.02,2.7,z+1.07),'dark'); e=(x-.05,x) if x<0 else (x+1,x+1.05); b((e[0],2.45,z+.42),(e[1],2.8,z+.63),'steel')
    b((-.25,3.6,10.9),(.25,3.9,16.9),'gold'); [b((x,2,16.6),(x+.2,3.9,16.8),'gold') for x in(-1.4,1.2)]; b((-1.4,3.7,16.6),(1.4,3.9,16.8),'gold'); m.save(R,'borer_wagon')
    m=M(4,(0,0,0)); b=m.box                                # the project chest, it looks to +z
    b((-1,.02,-.45),(1,.94,.45),'oak'); [b((q,0,-.47),(q+.16,.96,.47),'blue') for q in(-1.01,.85,-.08)]; b((-1.02,.6,-.48),(1.02,.68,.48),'dark'); b((-.13,.44,.45),(.13,.8,.54),'steel'); b((-1.02,.92,-.48),(1.02,1.0,.48),'white')
    [b((q,0,-.42),(q+.12,3.3,-.3),'steel') for q in(-1.4,1.28)]; b((-1.5,1.3,-.4),(1.5,3.3,-.3),'blue'); b((-1.42,1.38,-.31),(1.42,3.22,-.27),'dark'); b((-1.5,3.3,-.44),(1.5,3.4,-.2),'white'); m.save(R,'chest')
    m=M(4,(0,0,0)); b=m.box                                # the flag shows to +z, where the track goes on
    b((-.35,0,-.35),(.35,.12,.35),'steel'); b((-.06,.1,-.06),(.06,3.2,.06),'oak'); b((-.09,3.2,-.09),(.09,3.35,.09),'gold'); b((-.03,1.9,.06),(.03,3.1,1.7),'blue'); b((-.045,2.42,.3),(.045,2.58,1.1),'white'); [b((-.045,2.5-h,1.1+i*.1),(.045,2.5+h,1.2+i*.1),'white') for i,h in enumerate((.32,.24,.16,.08))]
    b((-.12,0,.5),(.12,.05,1.5),'gold'); [b((-w,0,1.5+i*.12),(w,.05,1.62+i*.12),'gold') for i,w in enumerate((.4,.29,.18,.07))]; m.save(R,'flag')
    m=M(16/3,(0,0,0)); b=m.box
    b((-.45,0,-.35),(.45,.6,.35),'blue'); b((-.47,.5,-.37),(.47,.58,.37),'white'); b((-.5,.6,-.1),(.5,.78,.1),'paper'); b((-.1,.59,-.12),(.1,.79,.12),'cloth'); b((-.12,.2,.35),(.12,.42,.4),'gold'); b((-.12,.2,-.4),(.12,.42,-.35),'gold'); m.save(R,'site')
    pictures_of(R,{'borer':([('borer',(0,0,0),6/16,1),('borer_wagon',(0,0,-10),6/16,1)],(-20,11,22),(0,2,-3),46),'chest':([('chest',(0,0,0),4/16,1)],(-3.6,3,6),(0,1.65,0),40)})
    for n in('plan','flag'):
        f=f'train_item_{n}'; {'plan':plan,'flag':flag}[n]().save(R+f'textures/item/{f}.png'); json.dump({"parent":"minecraft:item/generated","textures":{"layer0":f"stalin:item/{f}"}},open(R+f'models/item/{f}.json','w')); json.dump({"model":{"type":"minecraft:model","model":f"stalin:item/{f}"}},open(R+f'items/{f}.json','w'))

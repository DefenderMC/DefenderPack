"""The station sign, the bumper at open ends, and the pictures of the six items. Called by make_train_pack.py.
The pictures of the train, track and station are drawn from the real models."""
import json,os
from PIL import Image,ImageDraw
W,BL,RED,GOLD,DK,ST=(236,238,242),(24,92,196),(196,34,38),(248,196,60),(22,28,40),(120,128,140)
def make(R,B,model):
    for n,c in dict(signwhite=W,signblue=BL,signred=RED,signdark=DK,signsteel=ST,signlight=(255,236,170)).items():
        im=Image.new('RGB',(16,16),c); im.putpixel((3,5),tuple(max(0,v-5) for v in c)); im.save(R+f'textures/item/train_{n}.png')
    glow=lambda b:{**b,"light_emission":15}
    # shown at 3 times its size: 16 units are the 3 blocks of the sign. Text goes on the dark board.
    model('station',[B([5.4,0,5.4],[10.6,.7,10.6],'signsteel'),B([7.2,.7,7.2],[8.8,7.4,8.8],'signwhite'),B([6.9,3,6.9],[9.1,3.7,9.1],'signblue'),
        B([0,7.4,7.1],[16,15,8.9],'signwhite'),glow(B([.4,7.8,7.02],[15.6,14.2,8.98],'signdark')),B([0,14.4,7],[16,15.2,9],'signblue'),glow(B([5,15.2,7.4],[11,15.7,8.6],'signlight'))])
    # the rail tops are at y 8, the train's nose stops just before it
    model('bumper',[B([x,5.3,7.2],[x+1.2,11,8.8],'signsteel') for x in(3,11.8)]+[B([1,10.2,6.6],[15,12.8,8.2],'signred'),B([1.6,11.1,6.4],[14.4,11.9,8.4],'signwhite')]+[glow(B([x,12.8,6.9],[x+1.2,13.8,8.1],'signlight')) for x in(1.6,13.2)])
    pictures(R)
def pictures(R):
    import render_model as m
    m.R=R
    def shot(n,yaw,pitch,sc,size=(900,900),extra=()):
        v=m.render('train_'+n,yaw,pitch,sc,size,extra); v=v.crop(v.getbbox()); v.thumbnail((60,60),Image.LANCZOS); o=Image.new('RGBA',(64,64)); o.paste(v,((64-v.width)//2,(64-v.height)//2)); return o
    def solid(im): im.putalpha(im.getchannel('A').point(lambda a:255 if a>110 else 0)); return im
    import numpy as np, render_scene as t
    from train.look_at_car import car,add
    def ride(kind,eye,at):                            # with real glass: whatever differs from the empty picture is the car
        s=t.Scene(); add(s,kind,eye,(0,0,0),3/16) if kind=='rails_short' else car(s,eye,kind,(0,0,10),0,False); a,b=[t.render(q,eye,at,40,(480,480)).convert('RGB') for q in(s,t.Scene())]
        k=np.abs(np.asarray(a,int)-np.asarray(b,int)).sum(2)>6; v=a.convert('RGBA'); v.putalpha(Image.fromarray((k*255).astype('uint8'))); v=v.crop(v.getbbox()); v.thumbnail((62,62),Image.LANCZOS); o=Image.new('RGBA',(64,64)); o.paste(v,((64-v.width)//2,(64-v.height)//2)); return o
    P={'nose':ride('nose',(-17,8,-9),(0,2,8)),'middle':ride('mid',(-17,8,-9),(0,2,9)),'track':ride('rails_short',(-4.5,4.5,-5),(0,-.3,0)),'station':shot('station',205,12,40)}
    L=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(L)                 # track layer: a hand tool with a small map
    d.rectangle((5,2,26,20),fill=BL,outline=(10,40,96)); d.rectangle((8,5,23,15),fill=DK); d.line((10,13,14,13),fill=GOLD); d.line((14,13,18,8),fill=GOLD); d.line((18,8,21,8),fill=GOLD); d.point([(10,13),(21,8)],fill='white')
    d.rectangle((9,17,11,18),fill=RED); d.rectangle((14,17,16,18),fill=(80,200,110)); d.rectangle((19,17,21,18),fill=W); d.rectangle((13,21,18,30),fill=ST,outline=(66,72,82)); d.line((15,23,15,28),fill=W); P['layer']=L
    E=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(E)                 # engine: a steel motor with copper windings and a lightning bolt
    d.rectangle((3,9,28,25),fill=(150,158,170),outline=(58,64,76)); [d.rectangle((6+i*4,9,7+i*4,25),fill=(214,122,72)) for i in range(6)]; d.rectangle((9,12,22,22),fill=BL,outline=(10,40,96)); d.polygon([(17,12),(12,18),(15,18),(14,22),(20,16),(17,16)],fill=GOLD)
    d.rectangle((28,14,31,20),fill=ST,outline=(58,64,76)); d.rectangle((0,14,3,20),fill=ST,outline=(58,64,76)); d.rectangle((7,5,24,9),fill=(92,100,114),outline=(58,64,76)); d.rectangle((5,25,10,28),fill=(58,64,76)); d.rectangle((21,25,26,28),fill=(58,64,76)); P['engine']=E
    for n,im in P.items():
        solid(im).save(R+f'textures/item/train_item_{n}.png'); f=f'item_{n}'
        json.dump({"parent":"minecraft:item/generated","textures":{"layer0":f"stalin:item/train_{f}"}},open(R+f'models/item/train_{f}.json','w'))
        json.dump({"model":{"type":"minecraft:model","model":f"stalin:item/train_{f}"}},open(R+f'items/train_{f}.json','w'))

"""Models, textures and sounds of the bullet train and the power station.
The rails are here and shown at 3 times their size. The car is in arrow_car.py."""
import json,os,random,shutil,subprocess
from PIL import Image
from sound import kept
P='build/train'; R=P+'/assets/stalin/'
shutil.rmtree(P,ignore_errors=True)
for d in('items','models/item','textures/item','sounds/train'): os.makedirs(R+d)
C={'rust':(112,78,58),'shine':(206,210,216),'pad':(172,170,164),'clip':(58,58,64),'concrete':(158,158,158)}
for n,c in C.items():
    r=random.Random(n); im=Image.new('RGB',(16,16))
    for x in range(16):
        for y in range(16): k=r.randint(-3,3); im.putpixel((x,y),tuple(max(0,min(255,v+k)) for v in c))
    im.save(R+f'textures/item/train_{n}.png')
AX={'north':(0,1),'south':(0,1),'east':(2,1),'west':(2,1),'up':(0,2),'down':(0,2)}
def B(f,t,c,no=()):
    s=[b-a for a,b in zip(f,t)]; assert min(s)>0,(f,t,c)
    return {"from":[round(v,3) for v in f],"to":[round(v,3) for v in t],"faces":{x:{"uv":[0,0,round(min(16,max(1,s[a])),2),round(min(16,max(1,s[b])),2)],"texture":"#"+c} for x,(a,b) in AX.items() if x not in no}}
def rails(z0=-16,z1=32,part=1,bed=False):                              # rail top is y 8 here, the middle of the model, so the light is right
    """Pads and clips are painted. A pad is 1.35 long and there is one every half block, so the pictures repeat with the model."""
    pic=lambda e,**f:{**e,"faces":{k:{"uv":[round(v*16,4) for v in uv],"texture":"#"+t} for k,(t,uv) in f.items()}}; e=[]
    for x in(3.4,12.6):
        e+=[B([x-.75,6.95,z0],[x+.75,7.15,z1],'rust',('down','north','south')),B([x-.18,7.15,z0],[x+.18,7.6,z1],'rust',('up','down','north','south')),B([x-.42,7.6,z0],[x+.42,8,z1],'shine',('down',))]
        e.append(pic(B([x-1.7,6.1,z0],[x+1.7,6.95,z1],'pad'),up=('pads',(0,0,1,part)),west=('padside',(0,0,part,1)),east=('padside',(part,0,0,1))))
    if bed: e.append(B([0,3.45,z0-.3],[16,6.21,z1+.3],'concrete'))   # curves: real slabs would have a jagged edge
    for i in range(round(18*part)): z=z0+.66+i*48/18; e.append(pic(B([1.7,6.1,z],[14.3,6.95,z+1.35],'pad'),north=('padend',(0,0,1,1)),south=('padend',(0,0,1,1))))
    return e
def paint():
    r=random.Random('pads'); K=lambda c:tuple(max(0,min(255,v+r.randint(-3,3))) for v in c)+(255,)
    top,side,end=Image.new('RGBA',(32,480)),Image.new('RGBA',(480,16)),Image.new('RGBA',(128,16)); a,b,c=top.load(),side.load(),end.load()
    for i in range(18):
        for y in range(round((.66+i*48/18)*10),round((2.01+i*48/18)*10)):
            for x in range(32): a[x,y]=K(C['pad'])
            for x in range(16): b[y,x]=K(C['pad'])
        for o in(-1.25,.8):                                   # the clips, with a light edge and a shadow
            X,Y=round((o+1.7)*32/3.4),round((.96+i*48/18)*10)
            for y in range(Y,Y+8):
                for x in range(X,X+5): a[x,y]=K((36,36,42) if y==Y+7 or x==X+4 else (92,92,100) if y==Y or x==X else C['clip'])
    for x in range(128):
        if not 3.4/12.6<=(x+.5)/128<=9.2/12.6:
            for y in range(16): c[x,y]=K(C['pad'])
    for n,im in(('pads',top),('padside',side),('padend',end)): im.save(R+f'textures/item/train_{n}.png')
paint()
def model(name,els):
    used=sorted({f['texture'][1:] for e in els for f in e['faces'].values()})
    for e in els: assert all(-16<=v<=32 for v in e['from']+e['to']),(name,e)
    json.dump({"textures":{**{c:f"stalin:item/train_{c}" for c in used},"particle":f"stalin:item/train_{used[0]}"},"elements":els},open(R+f'models/item/train_{name}.json','w'))
    json.dump({"model":{"type":"minecraft:model","model":f"stalin:item/train_{name}"}},open(R+f'items/train_{name}.json','w')); print(name,len(els),'boxes')
model('rails',rails()); model('rails_short',rails(0,16,1/3,True))
from train import arrow_car; arrow_car.make(R)
from train import build_items; build_items.make(R,B,model)
from train import build_power; build_power.make(R)
from train import build_bridger; build_bridger.make(R)
from train import build_tools; build_tools.make(R)
snd={}
for n,f in(('horn','06_horn'),('start','01_startup'),('hiss','09_air_hiss'),('brake','07_brake'),('beep','16_warning_beep'),('run1','03_run_slow'),('run2','04_run_medium'),('run3','05_run_fast'),('dooropen','10_doors_open'),('doorclose','11_doors_close'),('say_next','25_say_next'),('say_left','26_say_left'),('say_right','27_say_right'),('say_both','28_say_both'),('say_closing','29_say_closing'),('say_last','30_say_last'),('whoosh1','32_whoosh_medium'),('whoosh2','31_whoosh_fast'),('p_start','19_generator_start'),('p_run','20_generator_running'),('p_spark','21_wire_spark'),('p_out','22_power_out'),('p_wheel','23_water_wheel'),('p_fire','24_boiler_fire')):
    ogg=R+f'sounds/train/{n}.ogg'
    if not kept(f'train/{n}.ogg',ogg): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'build/sounds/{f}.mp3','-ac','1','-c:a','libvorbis','-q:a','3','-map_metadata','-1',ogg],check=True)
    snd['train.'+n]={"sounds":[{"name":"stalin:train/"+n,**({"attenuation_distance":{'h':96,'r':64,'w':40}[n[0]]} if n=='horn' or n[:3]=='run' or n[:6]=='whoosh' else {})}]}
json.dump(snd,open(R+'sounds.json','w'),indent=1)

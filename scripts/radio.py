"""The walkie-talkie: model, screen pictures for every channel, and its four sounds, which are made with maths."""
import json,os,random,subprocess,math
import numpy as np
from PIL import Image,ImageDraw
from fonts import font as F
from sound import kept
# Players whose name is shown while they talk, like NAMES=['Steve','Alex']. The same names have to be in screen-names in the config of DefenderRadio.
NAMES=[]
R='build/radio/assets/stalin/'; CH=range(1,10); N=6
for d in('items','models/item','textures/item','sounds/radio'): os.makedirs(R+d,exist_ok=True)
def shape(talk):
    body,edge,dark,acc,key=(44,46,52),(66,69,78),(22,23,27),(232,120,30),(92,96,106)
    B=[]; b=lambda x0,y0,z0,x1,y1,z1,c:B.append((x0,y0,z0,x1,y1,z1,c))
    b(4.5,0,6,11.5,12,10,body)
    for x0,x1 in((4.2,4.8),(11.2,11.8)): b(x0,.4,5.8,x1,11.6,10.2,edge)
    b(4.2,0,5.8,11.8,.6,10.2,edge); b(4.2,11.6,5.8,11.8,12.2,10.2,edge)
    b(9.4,12,7.2,10.8,13,8.8,dark); b(9.7,13,7.5,10.5,20,8.3,dark); b(9.5,20,7.3,10.7,20.8,8.5,acc)
    b(5.2,12,7.2,7,13.2,8.8,key); b(5.6,13.2,7.6,5.9,13.3,8.4,acc)
    b(7.7,12.2,7.6,8.6,12.9,8.5,(255,45,40) if talk else (70,14,14))
    b(5.2,7.8,10,10.8,11,10.25,dark); b(5.5,8.1,10.2,10.5,10.7,10.35,(150,235,120) if talk else (92,140,84))
    for i in range(4): b(5.4,3.6+i*.95,10,10.6,4.1+i*.95,10.2,dark)
    for i in range(3): b(5.5+i*1.9,1.2,10,6.7+i*1.9,2.4,10.4,key)
    b(3.6,4.6,6.9,4.3,8.6,9.1,(255,70,50) if talk else acc)
    b(6.6,3,5.2,9.4,10,5.8,edge)
    return B
SCR_AT=(5.5,8.1,10.5,10.7)
def fit(d,t,w,s):
    while d.textlength(t,font=F(s))>w: s-=1
    return F(s)
def screen(ch,state,fr):
    kind=state.split(':')[0]; bg={'talk':(150,235,120),'rx':(255,186,66)}.get(kind,(92,140,84)); k={'rx':(62,30,0)}.get(kind,(16,40,14)); lo=tuple(int(a*.8) for a in bg)
    im=Image.new('RGB',(250,130),bg); d=ImageDraw.Draw(im); d.text((9,-3),f"CH {ch}",font=F(42),fill=k)
    n={'talk':4,'rx':4}.get(kind) if kind!='n' else min(4,int(state[2:]))
    for i in range(4): d.rectangle((184+i*15,46-i*11,194+i*15,50),fill=k if i<n else lo)
    if kind in('talk','rx'):
        t='ON AIR' if kind=='talk' else (state[3:] or 'INCOMING'); d.text((125,74),t,font=fit(d,t,232,32),fill=k,anchor='mm')
        for i in range(19):
            h=3+14*abs(math.sin(i*1.7+fr*1.9)*math.cos(i*.6-fr*1.1)); d.rectangle((13+i*12,111-h,20+i*12,111+h),fill=k)
    else:
        t='NOBODY HERE' if state=='n:0' else f"{state[2:]}{'+' if state=='n:4' else ''} ONLINE"; d.text((125,92),t,font=fit(d,t,232,36),fill=k,anchor='mm')
    return im
def save(name,ch,state):
    fr=N if state[0] in 'tr' else 1; s=Image.new('RGB',(128,128*fr))
    for i in range(fr): s.paste(screen(ch,state,i).resize((128,128),Image.LANCZOS),(0,128*i))
    s.save(R+f'textures/item/{name}.png',optimize=True)
    if fr>1: json.dump({"animation":{"frametime":3}},open(R+f'textures/item/{name}.png.mcmeta','w'))
D=lambda rot,t,sc:{"rotation":rot,"translation":t,"scale":[sc]*3}
disp={"gui":D([16,-28,0],[0,-1.6,0],.7),"firstperson_righthand":D([0,-14,0],[0,1.5,0],.55),"firstperson_lefthand":D([0,-14,0],[0,1.5,0],.55),"thirdperson_righthand":D([75,0,0],[0,2.5,1],.45),"thirdperson_lefthand":D([75,0,0],[0,2.5,1],.45),"ground":D([0,0,0],[0,2,0],.4),"fixed":D([0,180,0],[0,-1.5,0],.7),"head":D([0,180,0],[0,10,0],.7)}
RED,SIDE,SCR=(255,45,40),(255,70,50),(150,235,120)
def boxes(m):
    B=shape(m!='idle')
    return [b[:6]+(({RED:(255,176,40),SIDE:(232,120,30)}.get(b[6],b[6])) if m=='rx' else b[6],) for b in B]
pal=[]
for m in('idle','talk','rx'):
    for b in boxes(m):
        if b[6] not in pal: pal.append(b[6])
random.seed(3); im=Image.new('RGB',(64,64)); assert len(pal)<=64
for i,c in enumerate(pal):
    for y in range(8):
        for x in range(8): n=random.choice((-4,-2,0,2,4)); im.putpixel((i%8*8+x,i//8*8+y),tuple(max(0,min(255,v+n)) for v in c))
im.save(R+'textures/item/radio_body.png')
for m in('idle','talk','rx'):
    el=[]
    for x0,y0,z0,x1,y1,z1,c in boxes(m):
        if (y0,y1)==(.4,11.6): y0=.6
        i=pal.index(c); u,v=i%8*2,i//8*2; fs={d:{"texture":"#p","uv":[u+.1,v+.1,u+1.9,v+1.9]} for d in('north','south','east','west','up','down')}
        if (x0,y0,x1,y1)==SCR_AT: fs['south']={"texture":"#s","uv":[0,0,16,16]}
        e={"from":[x0,y0,z0],"to":[x1,y1,z1],"faces":fs}
        if c in(RED,SCR,(255,176,40)) or (m=='talk' and c==SIDE): e["light_emission"]=15
        el.append(e)
    json.dump({"gui_light":"side","textures":{"p":"stalin:item/radio_body","particle":"stalin:item/radio_body"},"elements":el,"display":disp},open(R+f'models/item/radio_base_{m}.json','w'))
def model(name,base): json.dump({"parent":f"stalin:item/radio_base_{base}","textures":{"s":f"stalin:item/{name}"}},open(R+f'models/item/{name}.json','w'))
ref=lambda n:{"type":"minecraft:model","model":f"stalin:item/{n}"}
for ch in CH:
    t=f'radio_{ch}_talk'; save(t,ch,'talk'); model(t,'talk')
    for st,base,key in [(f'n:{i}','idle',f'n{i}') for i in range(5)]+[('rx:','rx','rx')]+[('rx:'+n,'rx','rx_'+n.lower()) for n in NAMES]:
        n=f'radio_{ch}_{key}'; save(n,ch,st); model(n,base)
        json.dump({"hand_animation_on_swap":False,"model":{"type":"minecraft:condition","property":"minecraft:using_item","on_false":ref(n),"on_true":ref(t)}},open(R+f'items/{n}.json','w'))
SR=48000; rng=np.random.default_rng(4)
def snd(name,x):
    if kept(f'radio/{name}.ogg',R+f'sounds/radio/{name}.ogg'): return
    x=np.clip(x,-1,1); p=subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar','48000','-ac','1','-i','-','-c:a','libvorbis','-q:a','4',R+f'sounds/radio/{name}.ogg'],input=(x*32000).astype('<i2').tobytes()); assert p.returncode==0
def band(n,lo,hi): X=np.fft.rfft(rng.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X[(f<lo)|(f>hi)]=0; y=np.fft.irfft(X,n); return y/np.abs(y).max()
tt=lambda s:np.arange(int(s*SR))/SR
def click(s=.03,f=1900): t=tt(s); return (np.sin(2*np.pi*f*t)*.5+band(len(t),800,7000)*.6)*np.exp(-t*190)
def join(*p): return np.concatenate(p)
gap=lambda s:np.zeros(int(s*SR))
def hiss(s,a): t=tt(s); return band(len(t),500,4200)*a*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.03)
beep=lambda f,s,a:np.sin(2*np.pi*f*tt(s))*a*np.minimum(1,np.minimum(tt(s),s-tt(s))/.006)
snd('button',join(click(.03,2300),gap(.035),click(.025,1500)*.6))
snd('talk_start',join(click(),gap(.02),hiss(.07,.35),beep(1250,.07,.32)))
snd('talk_end',join(click(.03,1500)*.8,hiss(.2,.6),click(.025,1200)*.5))
snd('incoming',join(hiss(.06,.4),beep(980,.06,.3),beep(1320,.07,.3)))
json.dump({f"radio.{n}":{"sounds":[f"stalin:radio/{n}"]} for n in('button','talk_start','talk_end','incoming')},open(R+'sounds.json','w'),indent=1)

"""Draws the clickable radio screen as letters of a font, and writes the table that DefenderRadio needs (screen.properties)."""
import json,os,random
from PIL import Image,ImageDraw
import pixelfont as u
R='build/radio/assets/stalin/'; T=R+'textures/font/'; os.makedirs(T,exist_ok=True); os.makedirs(R+'font',exist_ok=True)
body,edge,dark,key,orange,lcd,ink,gold=(44,46,52),(66,69,78),(22,23,27),(92,96,106),(232,120,30),(150,235,120),(16,40,14),(255,200,61)
prov=[{"type":"space","advances":{}}]; table=[]; cp=[0xE000]
def add(name,im,top,h=None):
    """top = y inside the chest window"""
    im.save(T+f'ui_{name}.png'); c=chr(cp[0]); cp[0]+=1; box=im.getchannel('A').getbbox()
    asc=13-top; assert asc<=im.height and max(im.size)<=256,name
    prov.append({"type":"bitmap","file":f"stalin:font/ui_{name}.png","height":im.height,"ascent":asc,"chars":[c]}); table.append(f'{name}={ord(c)},{box[2]+1}')
def face(d,x0,y0,x1,y1,c):
    d.rectangle((x0,y0,x1,y1),fill=dark); d.rectangle((x0+1,y0+1,x1-1,y1-2),fill=c); d.line((x0+1,y0+1,x1-1,y0+1),fill=tuple(min(255,v+40) for v in c))
def btn(w,h,c,label,col=(255,255,255),icon=False):
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); face(d,0,0,w-1,h-1,c)
    if icon: u.lock(d,w//2-4,5,col if col!=(255,255,255) else gold)
    u.text(im,w//2+1-(3 if w==18 else 0),h//2-4+(6 if icon else 0),label,col,c=True,sh=sum(col)>300); return im
O=24; H=222; bg=Image.new('RGBA',(176,O+H)); d=ImageDraw.Draw(bg); r=random.Random(2)
d.rectangle((134,0,147,O),fill=dark); d.rectangle((137,0,139,O),fill=(38,40,46)); d.rectangle((134,0,147,3),fill=orange)
d.rectangle((22,O-12,48,O),fill=key); d.rectangle((33,O-12,36,O),fill=orange); d.rectangle((78,O-7,90,O),fill=(255,45,40))
for x in range(0,176,4):
    for y in range(0,H,4):
        q=r.randint(-3,3); c=edge if x<4 or x>=172 or y<4 or y>=H-6 else body; d.rectangle((x,O+y,x+3,min(O+y+3,O+H-1)),fill=tuple(v+q for v in c)+(255,))
d.rectangle((7,O+4,168,O+67),fill=dark); d.rectangle((10,O+7,165,O+64),fill=lcd); d.line((14,O+29,161,O+29),fill=(96,160,78))
P=lambda im,x,y:bg.paste(im,(x,O+y))
for x,right in((7,False),(115,True)):
    b=btn(54,18,orange if right else key,''); u.arrow(ImageDraw.Draw(b),25 if right else 29,8,right,(255,255,255)); P(b,x,71)
for i in range(9): P(btn(18,18,key,str(i+1)),61+i%3*18,71+i//3*18)
P(btn(54,36,key,'LOCK',icon=True),7,89); P(btn(54,36,key,'MUTE'),115,89)
# The game writes "Inventory" here in 0x404040, so this seam has the same colour and hides it
d.rectangle((4,O+126,171,O+138),fill=(64,64,64)); d.line((4,O+125,171,O+125),fill=dark); d.line((4,O+139,171,O+139),fill=dark)
for y in range(146,200,8): d.rectangle((20,O+y,155,O+y+3),fill=dark); d.line((20,O+y+4,155,O+y+4),fill=edge)
for x in(9,162):
    for y in(143,207): d.rectangle((x,O+y,x+4,O+y+4),fill=key); d.line((x+1,O+y+2,x+3,O+y+2),fill=dark)
u.text(bg,89,O+204,'RADIO',gold,c=True)
add('bg',bg,-O)
A=lambda im:im.convert('RGBA')
for i in range(9): add(f'key{i+1}',A(btn(18,18,lcd,str(i+1),ink)),71+i//3*18)
def mask(w,h,f): im=Image.new('RGBA',(w,h)); f(ImageDraw.Draw(im)); return im
W=(255,255,255,255)
def small(d): d.rectangle((0,3,5,7),fill=gold+(255,)); d.rectangle((1,0,4,3),outline=gold+(255,)); d.point((2,5),fill=(40,30,0,255)); d.point((3,5),fill=(40,30,0,255))
for i in range(3): add(f'lock{i+1}',mask(6,8,small),72+i*18)
add('unlock',A(btn(54,36,(120,88,20),'UNLOCK',icon=True)),89); add('locked',A(btn(54,36,(58,60,68),'LOCKED',(150,154,164),icon=True)),89); add('unmute',A(btn(54,36,(150,40,36),'MUTED')),89)
for i in range(3): add(f'dot{i+1}',mask(5,5,lambda d:d.rectangle((0,0,4,4),fill=W)),34+i*10)
for n in range(5):
    im=Image.new('RGBA',(22,16)); d=ImageDraw.Draw(im)
    for i in range(4): d.rectangle((i*6,12-i*4,i*6+3,15),fill=(ink if i<n else (120,188,96))+(255,))
    add(f'bars{n}',im,10)
adv=prov[0]["advances"]
for i in range(9): adv[chr(0xE100+i)]=-(1<<i); adv[chr(0xE110+i)]=1<<i
json.dump({"providers":prov},open(R+'font/radio_ui.json','w'))
rows=[''.join(chr(c) if 33<=c<127 else '\0' for c in range(y*16,y*16+16)) for y in range(16)]
for n,h,top in(('big',16,10),('l1',8,33),('l2',8,43),('l3',8,53)):
    json.dump({"providers":[{"type":"space","advances":{" ":4*h//8}},{"type":"bitmap","file":"minecraft:font/ascii.png","height":h,"ascent":13-top,"chars":rows}]},open(R+f'font/radio_{n}.json','w'))
for s in(1,2): table.append(f'ascii{s}='+','.join(str(4*s if c==32 else (u.game_width(chr(c))-1)*s+1) for c in range(32,127)))
open('../tables/screen.properties','w').write('\n'.join(table)+'\n')

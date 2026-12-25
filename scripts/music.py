"""Boombox and small music player: models, screens, plugin glyph table."""
import json,os,random
from PIL import Image,ImageDraw
import pixelfont as u
R='build/radio/assets/stalin/'; T=R+'textures/font/'
for d in(T,R+'font',R+'items',R+'models/item',R+'textures/item'): os.makedirs(d,exist_ok=True)
dark,body,edge,key,lcd,ink=(18,18,22),(46,48,56),(28,29,35),(84,88,100),(255,176,64),(60,30,5)
red,green,blue,grey,white,gold=(178,38,38),(48,150,70),(60,90,170),(110,114,124),(255,255,255),(255,205,80)
prov=[{"type":"space","advances":{}}]; table=[]; cp=[0xE000]
def glyph(name,im,top,save=None):
    im=im.convert('RGBA'); fn=save or name; im.save(T+f'mu_{fn}.png'); c=chr(cp[0]); cp[0]+=1; b=im.getchannel('A').getbbox(); asc=13-top; assert asc<=im.height and max(im.size)<=256,name
    prov.append({"type":"bitmap","file":f"stalin:font/mu_{fn}.png","height":im.height,"ascent":asc,"chars":[c]}); table.append(f'{name}={ord(c)},{b[2]+1}')
def btn(w,h,c,t=''):
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); d.rectangle((0,0,w-1,h-1),fill=dark); d.rectangle((1,1,w-2,h-3),fill=c); d.line((1,1,w-2,1),fill=tuple(min(255,v+40) for v in c))
    if t: u.text(im,w//2+(0 if w==18 else 1),h//2-4,t,white,c=True)
    return im
def icon(c,k):
    im=btn(54,18,c); d=ImageDraw.Draw(im); x,y=27,8
    if k=='pause': d.rectangle((x-5,y-4,x-2,y+4),fill=white); d.rectangle((x+2,y-4,x+5,y+4),fill=white)
    elif k=='play': d.polygon(((x-3,y-5),(x-3,y+5),(x+5,y)),fill=white)
    else:
        s=1 if k=='next' else -1
        for o in(-4,2): d.polygon(((x+s*o-s*2,y-4),(x+s*o-s*2,y+4),(x+s*o+s*3,y)),fill=white)
        d.line((x+s*6,y-4,x+s*6,y+4),fill=white)
    return im
O,H=24,222
def shell():
    bg=Image.new('RGBA',(176,O+H)); d=ImageDraw.Draw(bg); r=random.Random(2); m=(150,154,164)
    d.rectangle((30,2,145,9),fill=m); d.rectangle((30,2,37,O),fill=m); d.rectangle((138,2,145,O),fill=m)
    for x in range(0,176,4):
        for y in range(0,H,4): q=r.randint(-2,2); c=edge if x<4 or x>=172 or y<4 or y>=H-6 else body; d.rectangle((x,O+y,x+3,min(O+y+3,O+H-1)),fill=tuple(v+q for v in c)+(255,))
    # The game writes "Inventory" here in 0x404040, so this seam has the same colour and hides it
    d.rectangle((4,O+126,171,O+138),fill=(64,64,64)); d.line((4,O+125,171,O+125),fill=dark); d.line((4,O+139,171,O+139),fill=dark)
    d.rectangle((7,O+4,168,O+67),fill=dark); d.rectangle((10,O+7,165,O+64),fill=lcd); return bg,d
bg,d=shell(); P=lambda im,x,y:bg.paste(im,(x,O+y))
for k,r_ in((22,dark),(18,(60,60,68)),(17,dark),(14,(60,60,68)),(13,dark),(9,red),(2,lcd)): d.ellipse((36-k,O+36-k,36+k,O+36+k),fill=r_)
d.rectangle((66,O+53,121,O+56),fill=(200,130,40))
P(icon(key,'back'),7,71); P(icon(key,'play'),61,71); P(icon(key,'next'),115,71)
P(btn(72,18,key,'SHUFFLE: OFF'),7,89); P(btn(90,18,key,'REPEAT: OFF'),79,89); P(btn(162,18,red,'SONG LIBRARY'),7,107)
for y,t in((139,'VOL'),(157,'BASS'),(175,'RANGE')):
    u.text(bg,9,O+y+5,t,(200,203,210),sh=False); P(btn(18,18,key,'-'),43,y); P(btn(18,18,key,'+'),151,y); d.rectangle((63,O+y+3,149,O+y+14),fill=dark)
    for i in range(10): d.rectangle((66+i*8,O+y+5,72+i*8,O+y+12),fill=(52,54,62))
u.text(bg,89,O+203,'SOUND SYSTEM',grey,c=True,sh=False); glyph('bg',bg,-O)
bg,d=shell()
for y in(71,89,107,139,157): P(btn(162,18,(58,60,70)),7,y)
P(btn(36,18,key,'<'),7,175); P(btn(90,18,blue,'BACK'),43,175); P(btn(36,18,key,'>'),133,175); u.text(bg,89,O+203,'ADD YOURS: /song IN DISCORD',grey,c=True,sh=False); glyph('lib',bg,-O)
glyph('pause',icon(green,'pause'),71); glyph('shuffle',btn(72,18,blue,'SHUFFLE: ON'),89); glyph('repeat',btn(90,18,blue,'REPEAT: ON'),89)
im=btn(162,18,(58,60,70)); u.text(im,81,5,'ONLY YOU HEAR THIS',(205,208,214),c=True,sh=False); glyph('private',im,175)
for i,y in enumerate((71,89,107,139,157)): glyph(f'row{i}',btn(162,18,key),y,save='row'); glyph(f'on{i}',btn(162,18,green),y,save='on')
W=lambda w,h:Image.new('RGBA',(w,h),(255,)*4)
for n,y in(('vol',144),('bass',162),('range',180)): glyph(n,W(7,8),y,save='seg')
for i in range(6): glyph(f'time{i}',W(1<<i,4),53,save=f'time{i}')
for h in range(1,15): glyph(f'eq{h}',W(4,h),49-h)
for i,(x,y) in enumerate(((0,-5),(5,0),(0,5),(-5,0))):
    im=Image.new('RGBA',(45,45)); ImageDraw.Draw(im).rectangle((22+x-1,22+y-1,22+x+1,22+y+1),fill=gold); glyph(f'spin{i}',im,14)
adv=prov[0]["advances"]
for i in range(9): adv[chr(0xE100+i)]=-(1<<i); adv[chr(0xE110+i)]=1<<i
json.dump({"providers":prov},open(R+'font/music_ui.json','w'))
rows=[''.join(chr(c) if 33<=c<127 else '\0' for c in range(y*16,y*16+16)) for y in range(16)]
for i,top in enumerate((11,22,38,52,76,94,112,144,162)):
    json.dump({"providers":[{"type":"space","advances":{" ":4}},{"type":"bitmap","file":"minecraft:font/ascii.png","height":8,"ascent":13-top,"chars":rows}]},open(R+f'font/music_l{i+1}.json','w'))
table.append('ascii1='+','.join(str(4 if c==32 else u.game_width(chr(c))) for c in range(32,127)))
open('../tables/music.properties','w').write('\n'.join(table)+'\n')
# --- models; the front is the north side
def tex(n,f,base=body):
    im=Image.new('RGB',(64,64)); r=random.Random(n); q=ImageDraw.Draw(im)
    for x in range(0,64,2):
        for y in range(0,64,2): k=r.randint(-3,3); q.rectangle((x,y,x+1,y+1),fill=tuple(v+k for v in base))
    f(q); im.save(R+f'textures/item/music_{n}.png')
FR=20  # frames of the playing look, 2 ticks each: a beat every half second
def front(d,k=None,y0=0):
    """The boombox front. k is the frame while music plays, None when it is off. Drawn at y0, frames stand under each other."""
    r=random.Random(k); kick=0 if k is None else max(0,1-(k%5)/5*1.9); B=lambda a,b_,c,e,col:d.rectangle((a,y0+b_,c,y0+e),fill=col)
    d.rectangle((0,y0,63,y0+39),outline=edge); B(25,2,61,12,dark); B(26,3,60,11,(30,24,20) if k is None else (34,22,14))
    for i in range(8):
        h=0 if k is None else min(4,max(1,round(1.2+2.3*kick*(1-i/12)+r.random()*1.6)))
        for j in range(4): B(27+i*4,10-j*2,29+i*4,10-j*2,((80,220,100),(80,220,100),(255,215,70),(255,70,60))[j] if h>j else (64,46,28))
    B(3,3,22,10,red); B(5,5,7,8,gold); B(10,6,20,6,gold); B(10,8,17,8,gold)
    n=round(kick*2)
    for x in(13,50):
        for q,c in((11,(130,134,144)),(10,dark),(7+n,(66,69,80)),(5+n,(40,42,50)),(2+n,(190,194,204))): d.ellipse((x-q,y0+26-q,x+q,y0+26+q),fill=c)
    B(25,15,38,26,(150,154,164)); B(26,16,37,25,dark)
    for i,c in enumerate((red,key,green if k is None else (80,220,100),key)): B(26+i*3,29,27+i*3,32,c)
def pod(d):
    d.rectangle((0,0,23,55),outline=edge); d.rectangle((3,4,20,22),fill=dark); d.rectangle((4,5,19,21),fill=lcd)
    for i in range(5): h=[4,9,6,11,5][i]; d.rectangle((5+i*3,20-h,6+i*3,20),fill=ink)
    d.ellipse((3,30,20,47),fill=(210,210,214)); d.ellipse((8,35,15,42),fill=body); d.polygon(((10,36),(10,41),(14,38)),fill=red); d.line((5,38,6,38),fill=red); d.line((17,38,18,38),fill=red)
tex('boombox',front)
im=Image.new('RGB',(64,64*FR)); one=Image.open(R+'textures/item/music_boombox.png').convert('RGB')
for k in range(FR): im.paste(one,(0,64*k)); front(ImageDraw.Draw(im),k,64*k)
im.save(R+'textures/item/music_boombox_on.png'); json.dump({"animation":{"frametime":2}},open(R+'textures/item/music_boombox_on.png.mcmeta','w'))
for n,c in(('led_on',(255,50,50)),('led_off',(70,24,26)),('tape',(222,222,226)),('label',red),('hole',dark)): Image.new('RGB',(16,16),c).save(R+f'textures/item/music_{n}.png')
tex('pod',pod); tex('side',lambda d:[d.line((8,y,55,y),fill=edge) for y in(20,26,32,38)]); tex('metal',lambda d:None,(150,154,164))
S=("north","south","east","west","up","down"); D=lambda rot,t,s:{"rotation":rot,"translation":t,"scale":[s]*3}
def model(n,els,uv,disp):
    el=[{"from":f,"to":t,"faces":{x:{"uv":uv,"texture":"#front"} if m=='front' and x=='north' else {"uv":[2,2,14,14] if m=='front' else [4,4,6,6],"texture":"#side" if m=='front' else "#metal"} for x in S}} for f,t,m in els]
    json.dump({"gui_light":"front" if n=='pod' else "side","textures":{"front":f"stalin:item/music_{n}","side":"stalin:item/music_side","metal":"stalin:item/music_metal","particle":"stalin:item/music_side"},"elements":el,"display":disp},open(R+f'models/item/music_{n}.json','w'))
    json.dump({"model":{"type":"minecraft:model","model":f"stalin:item/music_{n}"}},open(R+f'items/music_{n}.json','w'))
PX=lambda a,b_,c,e,z:([16-c/4,10-e/4,z],[16-a/4,10-b_/4,4])  # pixels of the front -> a raised box
for n in('boombox','boombox_on'):
    on=n.endswith('on'); led='led_on' if on else 'led_off'
    model(n,[([0,0,4],[16,10,12],'front'),([1.5,10,7],[2.7,13,9],'metal'),([13.3,10,7],[14.5,13,9],'metal'),([1.5,13,7],[14.5,14.2,9],'metal'),([12.5,10,10],[13,19,10.5],'metal')],[0,0,16,10],
     {"gui":D([20,205,0],[0,1,0],.58),"ground":D([0,0,0],[0,3,0],.3),"fixed":D([0,180,0],[0,0,0],.6),"thirdperson_righthand":D([75,45,0],[0,2.5,0],.375),"firstperson_righthand":D([0,200,0],[0,1,0],.45),"firstperson_lefthand":D([0,160,0],[0,1,0],.45)})
    f=R+f'models/item/music_{n}.json'; j=json.load(open(f))
    for (a,b),t in((PX(2,37,62,38.4,3.7),led),(([.4,10,4.2],[15.6,10.25,4.6]),led),(PX(26.4,16.4,37.6,25.6,3.65),'tape'),(PX(27.4,17.2,36.6,18.8,3.55),'label'),(PX(28,20.5,31,23.4,3.55),'hole'),(PX(33,20.5,36,23.4,3.55),'hole')):
        e={"from":a,"to":b,"faces":{x:{"uv":[0,0,16,16],"texture":"#"+t} for x in S if x!='south' or b[2]!=4}}
        if t=='led_on': e["light_emission"]=15
        j["elements"].append(e); j["textures"][t]=f"stalin:item/music_{t}"
    json.dump(j,open(f,'w'))
model('pod',[([5,1,7],[11,15,9],'front')],[0,0,6,14],
 {"gui":D([10,200,0],[0,0,0],.95),"ground":D([0,0,0],[0,2,0],.4),"fixed":D([0,180,0],[0,0,0],.7),"thirdperson_righthand":D([0,180,0],[0,3,1],.5),"firstperson_righthand":D([0,195,0],[1,3,0],.6),"firstperson_lefthand":D([0,165,0],[1,3,0],.6)})
# --- the headphones. Drawn around a head that is 8 units wide with its middle at 8,8,8; on a player 1 unit is 1.6 of the item's
col={'black':(34,35,42),'pad':(20,20,25),'purple':(190,90,255),'lime':(130,255,90)}
for n,c in col.items():
    im=Image.new('RGB',(16,16),c); ImageDraw.Draw(im).rectangle((0,0,15,15),outline=tuple(max(0,v-22) for v in c)); im.save(R+f'textures/item/music_phones_{n}.png')
def part(f,t,c,glow=0): e={"from":f,"to":t,"faces":{x:{"uv":[0,0,16,16],"texture":"#"+c} for x in S}}; return [{**e,"light_emission":15}] if glow else [e]
def both(f,t,c,glow=0): return part(f,t,c,glow)+part([16-t[0],f[1],f[2]],[16-f[0],t[1],t[2]],c,glow)
el=both([12,5.3,5.7],[13,10.3,10.3],'pad')+both([13,5.8,6.2],[14.2,9.8,9.8],'purple')+both([14.2,6.8,7.1],[14.5,8.8,8.9],'lime',1)+both([12.05,10.3,7.2],[13,12.6,8.8],'black')
el+=part([3,12.6,7.2],[13,13.6,8.8],'black')+part([4,13.6,7.6],[12,13.9,8.4],'lime',1)+part([2.2,6.4,1.6],[2.9,7,6.2],'pad')+part([2.2,6.2,.9],[4.6,7.2,1.7],'lime',1)
json.dump({"textures":{**{n:f"stalin:item/music_phones_{n}" for n in col},"particle":"stalin:item/music_phones_black"},"elements":el,"display":{"head":D([0,0,0],[0,0,0],1.6),"gui":D([20,205,0],[0,-1,0],1.1),"ground":D([0,0,0],[0,2,0],.6),"fixed":D([0,180,0],[0,0,0],1)}},open(R+'models/item/music_headphones.json','w'))
json.dump({"model":{"type":"minecraft:model","model":"stalin:item/music_headphones"}},open(R+'items/music_headphones.json','w'))

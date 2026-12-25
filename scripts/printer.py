"""Printer block model + clickable printer screen."""
import json,os,random
from PIL import Image,ImageDraw
import pixelfont as u
R='build/radio/assets/stalin/'; T=R+'textures/font/'
for d in(T,R+'font',R+'items',R+'models/item',R+'textures/item'): os.makedirs(d,exist_ok=True)
body,edge,dark,key,lcd,ink,white=(214,216,222),(178,182,192),(22,23,27),(92,96,106),(150,215,255),(10,30,60),(248,248,248)
green,red=(48,150,70),(150,40,36)
prov=[{"type":"space","advances":{}}]; table=[]; cp=[0xE000]
def glyph(name,im,top,h=None,save=None):
    fn=save or name; im.save(T+f'pr_{fn}.png'); c=chr(cp[0]); cp[0]+=1; b=im.getchannel('A').getbbox(); asc=13-top; assert asc<=im.height
    prov.append({"type":"bitmap","file":f"stalin:font/pr_{fn}.png","height":im.height,"ascent":asc,"chars":[c]}); table.append(f'{name}={ord(c)},{b[2]+1}')
def btn(w,h,c,label,col=(255,255,255)):
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); d.rectangle((0,0,w-1,h-1),fill=dark); d.rectangle((1,1,w-2,h-3),fill=c); d.line((1,1,w-2,1),fill=tuple(min(255,v+40) for v in c))
    if label: u.text(im,w//2+(0 if w==18 else 1),h//2-4,label,col,c=True,sh=sum(col)>300)
    return im
def size_btn(i,on):
    im=btn(18,18,lcd if on else key,''); d=ImageDraw.Draw(im); c=ink if on else (255,255,255); u.text(im,3,5,str(i),c,sh=False); u.text(im,11,5,str(i),c,sh=False); d.line((9,8,9,8),fill=c); d.line((9,10,9,10),fill=c); return im
O,H=24,222; bg=Image.new('RGBA',(176,O+H)); d=ImageDraw.Draw(bg); r=random.Random(3)
d.rectangle((40,2,135,O),fill=white); d.line((40,2,40,O),fill=(225,225,225)); d.rectangle((28,O-8,147,O),fill=key)
for x in range(0,176,4):
    for y in range(0,H,4):
        q=r.randint(-3,3); c=edge if x<4 or x>=172 or y<4 or y>=H-6 else body; d.rectangle((x,O+y,x+3,min(O+y+3,O+H-1)),fill=tuple(v+q for v in c)+(255,))
d.rectangle((7,O+4,168,O+67),fill=dark); d.rectangle((10,O+7,165,O+64),fill=lcd)
P=lambda im,x,y:bg.paste(im,(x,O+y))
for x,right in((7,False),(115,True)): b=btn(54,18,key,''); u.arrow(ImageDraw.Draw(b),25 if right else 29,8,right,(255,255,255)); P(b,x,71)
for i in range(5): P(size_btn(i+1,False),7+i*18,89)
P(btn(72,18,(60,90,170),'ADD LINK'),97,89); P(btn(108,18,green,'PRINT'),7,107); P(btn(54,18,red,'DELETE'),115,107)
d.rectangle((4,O+126,171,O+138),fill=(64,64,64)); d.line((4,O+125,171,O+125),fill=dark); d.line((4,O+139,171,O+139),fill=dark)
grey,blue=(120,124,134),(60,90,170)
for y,label in((139,'PAPER'),(157,'INK')):
    u.text(bg,9,O+y+5,label,(60,64,74),sh=False); d.rectangle((40,O+y+3,112,O+y+14),fill=dark); P(btn(54,18,blue,'+ '+label),115,y)
P(btn(162,18,grey,''),7,175)
u.text(bg,89,O+205,'PRINT SHOP',(90,94,104),c=True,sh=False)
glyph('bg',bg,-O)
for i in range(5): glyph(f'size{i+1}',size_btn(i+1,True).convert('RGBA'),89)
glyph('sure',btn(54,18,(230,60,50),'SURE?').convert('RGBA'),107)
glyph('busy',btn(108,18,grey,'PRINTING...').convert('RGBA'),107)
glyph('collect',btn(162,18,green,'COLLECT').convert('RGBA'),175)
glyph('load',Image.new('RGBA',(92,12),dark),49)
# bar pieces 1, 2, 4... pixels wide: any length can be put together from them
for n,top in(('p',144),('i',162),('l',51)):
    for i in range(7): glyph(f'{n}bar{i}',Image.new('RGBA',(1<<i,8),(255,)*4),top,save=f'bar{i}')
px=Image.new('RGBA',(2,8)); px.paste((255,)*4,(0,0,2,2))
for i in range(26): glyph(f'px{i}',px,10+i*2,save='px')
adv=prov[0]["advances"]
for i in range(9): adv[chr(0xE100+i)]=-(1<<i); adv[chr(0xE110+i)]=1<<i
json.dump({"providers":prov},open(R+'font/printer_ui.json','w'))
rows=[''.join(chr(c) if 33<=c<127 else '\0' for c in range(y*16,y*16+16)) for y in range(16)]
for n,top in(('l1',11),('l2',22),('l3',33),('l4',51),('l5',76),('l6',144),('l7',162),('l8',180)):
    json.dump({"providers":[{"type":"space","advances":{" ":4}},{"type":"bitmap","file":"minecraft:font/ascii.png","height":8,"ascent":13-top,"chars":rows}]},open(R+f'font/printer_{n}.json','w'))
table.append('ascii1='+','.join(str(4 if c==32 else u.game_width(chr(c))) for c in range(32,127)))
open('../tables/printer.properties','w').write('\n'.join(table)+'\n')
# --- the block you place; its front is the model's north side
def tex(name,f,base=body):
    im=Image.new('RGB',(32,32)); r=random.Random(name); p=im.load()
    for x in range(32):
        for y in range(32): q=r.randint(-3,3); c=edge if x in(0,31) or y in(0,31) else base; p[x,y]=tuple(v+q for v in c)
    f(ImageDraw.Draw(im)); im.save(R+f'textures/item/printer_{name}.png')
def front(d):
    d.rectangle((3,4,16,13),fill=dark); d.rectangle((4,5,15,12),fill=lcd); d.line((6,7,13,7),fill=ink); d.line((6,10,10,10),fill=ink)
    for i,c in enumerate((green,key,red)): d.rectangle((19+i*4,5,21+i*4,7),fill=c)
    d.rectangle((19,10,29,11),fill=edge); d.rectangle((4,19,27,23),fill=dark)
tex('front',front); tex('side',lambda d:[d.line((5,y,26,y),fill=edge) for y in(20,23,26)]); tex('top',lambda d:(d.rectangle((5,14,26,18),fill=dark),d.rectangle((3,23,28,27),fill=edge)),(228,230,236))
tex('paper',lambda d:[d.line((5,y,26 if y%3 else 20,y),fill=(200,206,218)) for y in range(6,28,4)],white)
full=lambda t:{"uv":[0,0,16,16],"texture":t}
S=["north","south","east","west","up","down"]
el=[{"from":[0,0,0],"to":[16,16,16],"faces":{**{f:full('#side') for f in S},"north":full('#front'),"up":full('#top')}},
 {"from":[3,15,7.8],"to":[13,24,8.2],"rotation":{"origin":[8,16,8],"axis":"x","angle":22.5},"faces":{f:full('#paper') if f in('north','south') else {"uv":[0,0,1,1],"texture":'#paper'} for f in S}},
 # the tray: a floor, two rails and a lip, long enough for a whole page to lie on
 *[{"from":f,"to":t,"faces":{x:{"uv":[2,12,14,13],"texture":'#top'} for x in S}} for f,t in(([1.5,2.2,-11],[14.5,3,0]),([1.5,3,-11],[2.3,4.2,0]),([13.7,3,-11],[14.5,4.2,0]),([2.3,3,-11],[13.7,3.8,-10.4]))]]
D=lambda rot,t,s:{"rotation":rot,"translation":t,"scale":[s]*3}
json.dump({"gui_light":"side","textures":{"side":"stalin:item/printer_side","front":"stalin:item/printer_front","top":"stalin:item/printer_top","paper":"stalin:item/printer_paper","particle":"stalin:item/printer_side"},"elements":el,
 "display":{"gui":D([30,225,0],[0,-1,0],.56),"ground":D([0,0,0],[0,3,0],.25),"fixed":D([0,180,0],[0,0,0],.5),"thirdperson_righthand":D([75,45,0],[0,2.5,0],.375),"firstperson_righthand":D([0,45,0],[0,0,0],.4),"firstperson_lefthand":D([0,225,0],[0,0,0],.4)}},open(R+'models/item/printer.json','w'))
json.dump({"textures":{"paper":"stalin:item/printer_paper","particle":"stalin:item/printer_paper"},"elements":[{"from":[3,3.05,-10],"to":[13,3.25,0],"faces":{f:full('#paper') if f in("up","down") else {"uv":[0,0,16,1],"texture":"#paper"} for f in S}}]},open(R+'models/item/printer_sheet.json','w'))
# --- the ink cartridge
im=Image.new('RGBA',(16,16)); d=ImageDraw.Draw(im); d.rectangle((3,4,12,13),fill=dark); d.rectangle((4,5,11,12),fill=(52,55,64)); d.rectangle((5,2,8,4),fill=key)
for i,c in enumerate(((60,190,220),(210,60,150),(245,210,60))): d.rectangle((5+i*2,7,6+i*2,11),fill=c)
im.save(R+'textures/item/printer_ink.png')
json.dump({"parent":"minecraft:item/generated","textures":{"layer0":"stalin:item/printer_ink"}},open(R+'models/item/printer_ink.json','w'))
for n in('printer','printer_sheet','printer_ink'): json.dump({"model":{"type":"minecraft:model","model":f"stalin:item/{n}"}},open(R+f'items/{n}.json','w'))
# Hides the white hover square, which cut the big buttons into small boxes. This affects every inventory.
G='build/radio/assets/minecraft/textures/gui/sprites/container/'; os.makedirs(G,exist_ok=True)
for n in('back','front'): Image.new('RGBA',(24,24)).save(G+f'slot_highlight_{n}.png'); json.dump({"gui":{"scaling":{"type":"stretch"}}},open(G+f'slot_highlight_{n}.png.mcmeta','w'))

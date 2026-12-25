"""Safe, drill and keypad screen: and the table that DefenderSafe needs (safe.properties)."""
import json,os,random,shutil
from PIL import Image,ImageDraw
import pixelfont as u
P='build/safe'; R=P+'/assets/stalin/'; T=R+'textures/font/'; RES='../tables/'
shutil.rmtree(P,ignore_errors=True)
for d in (T,R+'font',R+'items',R+'models/item',R+'textures/item',RES): os.makedirs(d,exist_ok=True)
S=("north","south","east","west","up","down")
dark,steel,edge,key,white,red,green,lcd=(18,18,22),(74,79,90),(44,47,55),(96,101,114),(255,255,255),(190,42,42),(56,170,84),(120,230,150)
# ---------- textures
C={'steel':steel,'door':(92,98,110),'edge':edge,'metal':(170,174,184),'dark':dark,'gold':(255,205,80),'red':(200,40,40),'key':(205,208,216),
   'yellow':(240,176,40),'bit':(82,72,76),'lcd':lcd,'inside':(32,34,40),'burnt':(26,22,20),'hot':(255,130,40)}
def noise(im,c,seed,n=4):
    r=random.Random(seed); p=im.load()
    for x in range(im.width):
        for y in range(im.height): q=r.randint(-n,n); p[x,y]=tuple(max(0,min(255,v+q)) for v in c)
for n,c in C.items():
    im=Image.new('RGB',(16,16)); noise(im,c,n); im.save(R+f'textures/item/safe_{n}.png')
# the turning bit: slanted grooves that move, so the game does the animation and the server does nothing
N=8; im=Image.new('RGB',(16,16*N)); r=random.Random(4)
for f in range(N):
    for x in range(16):
        for y in range(16): q=r.randint(-3,3); c=(118,106,110) if (x+y+f)%8<3 else (62,54,58); im.putpixel((x,y+16*f),tuple(v+q for v in c))
im.save(R+'textures/item/safe_spin.png'); json.dump({"animation":{"frametime":1}},open(R+'textures/item/safe_spin.png.mcmeta','w'))
# ---------- models. The front is the model's north side, like the printer.
def B(f,t,c):
    s=[min(16,b-a) for a,b in zip(f,t)]; F={'north':(0,1),'south':(0,1),'east':(2,1),'west':(2,1),'up':(0,2),'down':(0,2)}
    return {"from":[round(v,3) for v in f],"to":[round(v,3) for v in t],"faces":{x:{"uv":[0,0,round(max(1,s[F[x][0]]),2),round(max(1,s[F[x][1]]),2)],"texture":"#"+c} for x in S}}
feet=[B([x,0,z],[x+2,1,z+2],'dark') for x in(1.5,12.5) for z in(3.5,12.5)]
hinges=[B([13.6,y,1.7],[14.6,y+2,3],'metal') for y in(3.5,10.5)]
def door(hole=False):
    if hole:   # the drill went through the keypad side
        e=[B([2.5,2.5,1.8],[13.5,6,2.4],'door'),B([2.5,12.6,1.8],[13.5,13.5,2.4],'door'),B([2.5,6,1.8],[3.2,12.6,2.4],'door'),B([7,6,1.8],[13.5,12.6,2.4],'door')]
        e+=[B([3.2,6,1.85],[4.2,7.2,2.35],'burnt'),B([6,6,1.85],[7,8,2.35],'burnt'),B([3.2,11.4,1.85],[5,12.6,2.35],'burnt'),B([6.3,10.6,1.85],[7,12.6,2.35],'burnt')]
    else:
        e=[B([2.5,2.5,1.8],[13.5,13.5,2.4],'door'),B([3.2,8.6,1.4],[6.8,12.8,1.9],'dark'),B([3.5,11.6,1.2],[6.5,12.5,1.5],'lcd')]
        e+=[B([3.6+i*1.05,8.9+j*.85,1.2],[4.4+i*1.05,9.5+j*.85,1.5],'key') for i in range(3) for j in range(3)]+[B([3.6,6.9,1.4],[4.6,7.9,1.9],'red')]
    return e+[B([8.9,3.2,1.5],[12.7,4.4,1.9],'gold'),B([9,8.5,.9],[13,9.3,1.4],'metal'),B([10.6,6.9,.9],[11.4,10.9,1.4],'metal'),B([10.3,8.2,.6],[11.7,9.6,1.8],'gold')]
def swung(els):
    """The same door turned 90 degrees on its hinges (x 14, z 2.4)."""
    out=[]
    for e in els:
        (x0,y0,z0),(x1,y1,z1)=e['from'],e['to']; c=e['faces']['north']['texture'][1:]
        out.append(B([14+2.4-z1,y0,2.4-(14-x0)],[14+2.4-z0,y1,2.4-(14-x1)],c))
    return out
shell=[B([1,1,3],[2.5,15,15],'steel'),B([13.5,1,3],[15,15,15],'steel'),B([2.5,1,3],[13.5,2.5,15],'steel'),B([2.5,13.5,3],[13.5,15,15],'steel'),B([2.5,2.5,13.5],[13.5,13.5,15],'steel')]
room=[B([2.5,2.5,13.3],[13.5,13.5,13.5],'inside'),B([2.5,7.6,5],[13.5,8.2,13.3],'edge')]
frame=[B([2,2,2.3],[14,2.5,3],'edge'),B([2,13.5,2.3],[14,14,3],'edge'),B([2,2.5,2.3],[2.5,13.5,3],'edge'),B([13.5,2.5,2.3],[14,13.5,3],'edge')]
def drill(on):
    x,y,o=8,5,10.8; b='spin' if on else 'bit'
    e=[([x-.35,y-.35,.2],[x+.35,y+.35,1.8],b),([x-.7,y-.7,-1.2],[x+.7,y+.7,.2],b),([x-1.1,y-1.1,-2.4],[x+1.1,y+1.1,-1.2],'metal'),([x-1.8,y-1.8,-7],[x+1.8,y+1.8,-2.4],'yellow'),
       ([x-1.9,y-.4,-6.4],[x+1.9,y+.4,-3],'dark'),([x-1.2,y-1.2,-7.5],[x+1.2,y+1.2,-7],'dark'),([x-.6,y+1.8,-5.6],[x+.6,y+2.2,-3.6],'hot' if on else 'red'),([x-.5,.5,-5.4],[x+.5,y-1.8,-4.2],'dark'),([x-2.4,0,-6.2],[x+2.4,.5,-3.4],'dark')]
    return [B([f[0],f[1],f[2]+o],[t[0],t[1],t[2]+o],c) for f,t,c in e]
D=lambda rot,t,s:{"rotation":rot,"translation":t,"scale":[s]*3}
def model(name,els,show=None):
    used={f['texture'][1:] for e in els for f in e['faces'].values()}
    for e in els: assert all(-16<=v<=32 for v in e['from']+e['to']) and all(a<b for a,b in zip(e['from'],e['to'])),(name,e)
    show=show or {"gui":D([30,225,0],[0,0,0],.62),"ground":D([0,0,0],[0,3,0],.25),"fixed":D([0,180,0],[0,0,0],.5),"thirdperson_righthand":D([75,45,0],[0,2.5,0],.375),
          "firstperson_righthand":D([0,45,0],[0,0,0],.4),"firstperson_lefthand":D([0,225,0],[0,0,0],.4)}
    json.dump({"gui_light":"side","textures":{**{c:f"stalin:item/safe_{c}" for c in sorted(used)},"particle":"stalin:item/safe_steel"},"elements":els,"display":show},open(R+f'models/item/{name}.json','w'))
    json.dump({"model":{"type":"minecraft:model","model":f"stalin:item/{name}"}},open(R+f'items/{name}.json','w'))
model('safe',[B([1,1,3],[15,15,15],'steel'),B([2,2,2.3],[14,14,3],'edge')]+feet+hinges+door())
model('safe_open',shell+room+frame+feet+hinges+swung(door()))
model('safe_broken',shell+room+frame+feet+hinges+swung(door(True)))
# The drill is small and stands at the bottom of its block, so it is moved up and made bigger. In the hand its tip points forward.
HELD={"gui":D([25,-50,0],[0,5.8,0],1.45),"ground":D([0,0,0],[0,4,0],.6),"fixed":D([0,90,0],[0,5.7,0],1.3),"thirdperson_righthand":D([0,180,0],[0,4.5,-2],.85),"firstperson_righthand":D([0,205,0],[-1.5,5.6,-3.5],.8)}
model('safe_drill',drill(False),HELD); model('safe_drill_on',drill(True),HELD)
# ---------- the keypad screen. Every button covers whole chest slots, so clicks land where the picture is.
prov=[{"type":"space","advances":{}}]; table=[]; cp=[0xE000]
def glyph(name,im,top):
    im.save(T+f'safe_{name}.png'); c=chr(cp[0]); cp[0]+=1; asc=13-top; assert asc<=im.height and max(im.size)<=256,name
    prov.append({"type":"bitmap","file":f"stalin:font/safe_{name}.png","height":im.height,"ascent":asc,"chars":[c]}); table.append(f"{name}={ord(c)},{im.getchannel('A').getbbox()[2]+1}")
def btn(w,h,c,t):
    im=Image.new('RGB',(w,h),dark); d=ImageDraw.Draw(im); d.rectangle((1,1,w-2,h-3),fill=c); d.line((1,1,w-2,1),fill=tuple(min(255,v+40) for v in c)); u.text(im,w//2+1,h//2-4,t,white,c=True); return im
H=222; bg=Image.new('RGBA',(176,H)); d=ImageDraw.Draw(bg); r=random.Random(2)
for x in range(0,176,4):
    for y in range(0,H,4):
        q=r.randint(-2,2); c=edge if x<4 or x>=172 or y<4 or y>=H-6 else steel; d.rectangle((x,y,x+3,min(y+3,H-1)),fill=tuple(v+q for v in c)+(255,))
def lcdbox(im,x,y,c): ImageDraw.Draw(im).rectangle((x,y,x+155,y+41),fill=c+(255,))
d.rectangle((7,4,168,51),fill=dark+(255,)); lcdbox(bg,10,7,(18,52,34))
for i,t in enumerate(('1','2','3','4','5','6','7','8','9','CLEAR','0','OPEN')): bg.paste(btn(54,18,red if i==9 else green if i==11 else key,t),(7+i%3*54,53+i//3*18))
# The game writes "Inventory" here in 0x404040, so this strip has the same colour and hides it. Tries left goes on it.
d.rectangle((4,126,171,138),fill=(64,64,64,255)); d.line((4,125,171,125),fill=dark+(255,)); d.line((4,139,171,139),fill=dark+(255,))
for x in(9,162):
    for y in(143,207): d.rectangle((x,y,x+4,y+4),fill=key+(255,)); d.line((x+1,y+2,x+3,y+2),fill=dark+(255,))
for y in(181,189): d.rectangle((20,y,155,y+3),fill=dark+(255,)); d.line((20,y+4,155,y+4),fill=edge+(255,))
u.text(bg,89,203,'SAFE CO.',(255,205,80),c=True)
glyph('bg',bg,0)
A=lambda im:im.convert('RGBA')
bad=Image.new('RGBA',(156,42),(70,18,18,255)); glyph('lcd_red',bad,7)
sq=Image.new('RGBA',(13,13)); ImageDraw.Draw(sq).rectangle((0,0,12,12),outline=(255,)*4); glyph('box',sq,21)
glyph('dot',Image.new('RGBA',(7,7),(255,)*4),24)
glyph('newpin',A(btn(72,18,(60,90,170),'NEW PIN')),139); glyph('pickup',A(btn(72,18,key,'PICK UP')),139); glyph('cancel',A(btn(72,18,red,'CANCEL')),139)
glyph('save',A(btn(54,18,green,'SAVE')),107)
glyph('cell',Image.new('RGBA',(4,5),(255,)*4),8)   # one step of the drill's progress bar, used over the safe
adv=prov[0]["advances"]
for i in range(9): adv[chr(0xE100+i)]=-(1<<i); adv[chr(0xE110+i)]=1<<i
json.dump({"providers":prov},open(R+'font/safe_ui.json','w'))
rows=[''.join(chr(c) if 33<=c<127 else '\0' for c in range(y*16,y*16+16)) for y in range(16)]
for n,top in(('l1',10),('l2',38),('l3',128),('l4',23)):
    json.dump({"providers":[{"type":"space","advances":{" ":4}},{"type":"bitmap","file":"minecraft:font/ascii.png","height":8,"ascent":13-top,"chars":rows}]},open(R+f'font/safe_{n}.json','w'))
table.append('ascii1='+','.join(str(4 if c==32 else u.game_width(chr(c))) for c in range(32,127)))
open(RES+'safe.properties','w').write('\n'.join(table)+'\n')
print(sum(len(f) for *_,f in os.walk(P)),'files,',sum(os.path.getsize(os.path.join(a,f)) for a,_,fs in os.walk(P) for f in fs)//1024,'KB')

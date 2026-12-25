"""The Arrow: models and textures of the cars, a nose and a middle one, each with shut doors (driving) and with door holes (parked). Everything here is in blocks. The front is at z 0, the back at z 20, x 0 is the middle, y 0 is the top of the rails.
26.3 allows plates at any angle, so the nose is a few flat plates with cut-out textures. Glass is only drawn from the outside, so nothing is in the driver's view."""
import json,math,os,random
from PIL import Image,ImageDraw
from fonts import font
from train.thin import thin
L,HW=20.0,2.5; U=21.2/48; SCALE=16*U                   # one model unit in blocks, and the size the plugin has to show it at
FL=1.144                                               # the floor: exactly 2 blocks over the ground, so real blocks can carry you
Y=lambda y:FL+(y-1)*3.6/3.35 if y>=1 else .28+(y-.4)*(FL-.28)/.6     # heights of the agreed drawing, stretched a little for a 3 block high inside
TOP=Y(4.35); PX=32; TH=.06
LINE=[(.55,Y(.4)),(0,Y(.78)),(.12,Y(1.12)),(2.0,Y(1.8)),(4.6,Y(2.6)),(7.6,Y(4.08)),(8.9,TOP)]
WIDE=[(z,.95+1.55*min(1,z/8.9)**.8) for z in(0,.12,2.0,4.6,7.6,8.9)]+[(L,HW)]
DOOR=(10,12); DOORTOP=FL+2.95; ROWS=(13.4,15.0,16.6,18.2); DESK=6.15; DRIVER=8.1
WIN=[(8.98,9.84),(12.4,14.2),(14.5,16.3),(16.6,18.4),(18.7,19.7)]; WY=(Y(2.55),Y(3.55)); LOW=FL+.88    # seated eyes are 1.6 over the floor, so passengers' windows start at the armrest
BAND=(FL+.37,FL+.81)                                   # the blue stripe with the name on it
MID_WIN=[(.5,2.1),(2.4,4.2),(4.5,6.3),(6.6,8.4)]; MID_WIN+=[(L-b,L-a) for a,b in MID_WIN]; MID_ROWS=(2.0,3.6,5.2,6.8,13.2,14.8,16.4,18.0)
LEAF=(.19,.81,DOORTOP-52/96*(DOORTOP-FL),DOORTOP-10/96*(DOORTOP-FL))   # the window in a door leaf
BLACK,DARK,STEEL,INNER,FLOOR,LIGHT,GLASS,SEAT=(30,30,36),(24,25,31),(150,155,166),(226,226,230),(86,88,98),(255,248,210),(120,180,215),(36,84,170)
# The light inside is painted: warm from the ceiling, blue lines on the floor. GLOW is how bright the game draws each part at least, 15 is the most. No light blocks.
# In 26.3 a face that looks down gets 40 % of its colour, a wall 50 or 74 %, one that looks up all of it. So the ceiling is painted light and the floor dark.
CEIL=2.43                                              # half as wide as the glowing ceiling, see Train.java
GLOW=dict(ceiling=15,wall=13,chair=12,floor=14); WARMTH,BLUE=(255,226,178),(70,150,255)
mix=lambda a,b,k:tuple(round(p+(q-p)*max(0,min(1,k))) for p,q in zip(a,b))
def shine(im,top,bottom,blue=0,keep=0):
    """Paints light over a texture: times top at the upper edge, times bottom at the lower one, and a blue shine that comes from below. keep columns on the left stay as they are."""
    im=im.convert('RGBA'); p=im.load(); H=im.height
    for y in range(H):
        h=1-(y+.5)/H; m=[b+(t-b)*h for t,b in zip(top,bottom)]; k=blue*max(0,1-h*3.2)**1.5
        for x in range(keep,im.width):
            c=p[x,y]
            if c[3]: p[x,y]=mix(tuple(min(255,round(v*q)) for v,q in zip(c,m)),BLUE,k)+(c[3],)
    return im
LOOK={'white':dict(body=(240,243,248),low=(198,206,218),stripe=(24,92,196),roof=(214,220,230),text=(24,92,196))}
def lin(P,z):
    for (a,p),(b,q) in zip(P,P[1:]):
        if a<=z<=b and b>a: return p+(q-p)*(z-a)/(b-a)
    return P[-1][1]
wide=lambda z:lin(WIDE,z)
def noise(im,seed,k=3):
    r=random.Random(seed); im=im.convert('RGBA'); p=im.load()
    for x in range(im.width):
        for y in range(im.height):
            if p[x,y][3]==255: n=r.randint(-k,k); p[x,y]=tuple(max(0,min(255,v+n)) for v in p[x,y][:3])+(255,)
    return im
class Model:
    """Boxes in blocks. faces is {side: texture} or {side: (texture, uv)} with uv from 0 to 1."""
    def __init__(s,out): s.e=[]; s.out=out
    def box(s,a,b,faces,rot=None,glow=0):
        p=lambda v:[round(v[0]/U+8,4),round(v[1]/U+8,4),round((v[2]-L/2)/U+8,4)]
        if isinstance(faces,str): faces={k:faces for k in('north','south','east','west','up','down')}
        f,t=p(a),p(b); assert all(x<y for x,y in zip(f,t)),(a,b); assert all(-16<=v<=32 for v in f+t),(a,b,f,t); F={}
        for k,v in faces.items():
            n,uv=v if isinstance(v,tuple) else (v,None)
            if uv is None: d=[y-x for x,y in zip(a,b)]; w,h={'n':(d[0],d[1]),'s':(d[0],d[1]),'e':(d[2],d[1]),'w':(d[2],d[1]),'u':(d[0],d[2]),'d':(d[0],d[2])}[k[0]]; uv=(0,0,min(1,max(.07,w*.9)),min(1,max(.07,h*.9)))
            F[k]={'uv':[round(16*q,4) for q in uv],'texture':'#'+n}
        e={'from':f,'to':t,'faces':F}
        if rot: axis,g,o=rot; e['rotation']={'axis':axis,'angle':round(g,4),'origin':p(o)}
        if glow: e['light_emission']=glow
        s.e.append(e)
    def slope(s,front,back,wa,wb,faces,th=TH):
        """A plate from front (z,y) to back (z,y). Its outside is the up side."""
        (z0,y0),(z1,y1)=front,back; n=math.hypot(z1-z0,y1-y0); w=max(wa,wb)
        s.box((-w,y1-th,z1-n),(w,y1,z1),faces,('x',math.degrees(math.asin(-(y1-y0)/n)),(0,y1,z1)))
    def save(s,name,inside=None):
        if inside is not None: p=lambda v:[v[0]/U+8,v[1]/U+8,(v[2]-L/2)/U+8]; print(name,'%d faces, %d can be seen'%thin(s.e,s.out,[(p((-2.4,FL+.95,inside)),p((2.4,TOP-.2,L)))],[[p(v) for v in ((-1.5,-.36,-30),(1.5,-.36,-30),(1.5,-.36,50),(-1.5,-.36,50))],[p(v) for v in ((-1.5,-.36,50),(1.5,-.36,50),(1.5,-.36,-30),(-1.5,-.36,-30))],[p(v) for v in ((-2.5,.33,L),(2.5,.33,L),(2.5,.33,0),(-2.5,.33,0))]]))    # eyes are never lower than that inside. The track hides what is right over it, and the bottom of the car what is inside
        used=sorted({f['texture'][1:] for e in s.e for f in e['faces'].values()}); json.dump({'textures':{**{t:'stalin:item/train_'+t for t in used},'particle':'stalin:item/train_'+used[0]},'elements':s.e},open(s.out+f'models/item/train_{name}.json','w'))
        json.dump({'model':{'type':'minecraft:model','model':f'stalin:item/train_{name}'}},open(s.out+f'items/train_{name}.json','w')); print(name,len(s.e),'boxes')
def trapeze(n,wa,wb,paint):
    """The texture of a sloped plate, front at the top. paint draws on it, then everything outside the plate is cut off."""
    w=max(wa,wb); H=max(16,math.ceil(n*PX/16)*16); im=Image.new('RGBA',(160,H)); d=ImageDraw.Draw(im); X=lambda x:80+x/w*80
    paint(d,X,H); m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([(X(-wa),-1),(X(wa),-1),(X(wb),H),(X(-wb),H)],fill=255); o=Image.new('RGBA',im.size); o.paste(im,(0,0),m); return o
low=lambda a,mid:LOW if mid or a>12 else WY[0]          # the first window of a nose is beside the driver
def side(c,mirror,inner,shut,mid):
    door,win=((9,11),MID_WIN) if mid else (DOOR,WIN)
    W,H=int(L*PX),160; im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); P=lambda z,y:(z*PX,H-y*PX); R=lambda z,y,Z,T,k:d.rectangle((z*PX,H-T*PX,Z*PX-1,H-y*PX-1),fill=k)
    if inner: R(0,0,L,5,INNER); R(0,0,L,FL+.12,FLOOR); mid or R(0,0,5.3,5,DARK); R(0 if mid else 12.1,FL+.77,L,FL+.81,c['stripe'])
    else:
        R(0,0,L,5,c['body']); R(0,Y(3.85),L,5,c['roof']); R(0,0,L,Y(.8),DARK); R(0,Y(.8),L,Y(1),c['low'])
        z=0 if mid else 9.3; mid or d.polygon([P(1.2,Y(1)),P(9.3,Y(1)),P(9.3,BAND[1])],fill=c['stripe']); R(z,BAND[0],L,BAND[1],c['stripe']); R(z,Y(1.2),L,Y(1.32),(120,180,245)); mid or d.polygon([P(9.3,Y(1)),P(9.3,BAND[0]),P(4,Y(1))],fill=c['body'])
        d.polygon([P(0,LOW-.05),P(0,Y(3.7)),P(L,Y(3.7)),P(L,LOW-.05)] if mid else [P(6.2,Y(2.5)),P(8.8,Y(3.7)),P(L,Y(3.7)),P(L,LOW-.05),P(12.1,LOW-.05),P(12.1,Y(2.4)),P(9.4,Y(2.4))],fill=BLACK)
        t=Image.new('RGBA',(W,H)); ImageDraw.Draw(t).text(P(12.2 if mid else 13.2,BAND[1]+.03),'BULLET TRAIN',font=font(14,'arialbd'),fill=(255,255,255,255)); a=t.getchannel('A').point(lambda v:255 if v>110 else 0); t.putalpha(a)
        if mirror: bb=t.getbbox(); cut=t.crop(bb).transpose(Image.FLIP_LEFT_RIGHT); t=Image.new('RGBA',(W,H)); t.paste(cut,bb[:2])
        im.alpha_composite(t); d=ImageDraw.Draw(im); R(door[0]-.1,FL-.06,door[1]+.1,DOORTOP+.1,c['stripe'])
    for a,b in win: R(a,low(a,mid),b,WY[1],(0,0,0,0))
    if shut:
        for z in(door[0],door[0]+1): inner or R(z,FL,z+1,DOORTOP,c['stripe']); R(z+.03,FL+.03,z+.97,DOORTOP-.03,INNER if inner else c['body']); R(z+LEAF[0],LEAF[2],z+LEAF[1],LEAF[3],(0,0,0,0))
    else: R(door[0],FL,door[1],DOORTOP,(0,0,0,0))
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([P(0,LINE[0][1]),P(0,TOP),P(L,TOP),P(L,LINE[0][1])] if mid else [P(*p) for p in LINE]+[P(L,TOP),P(L,LINE[0][1])],fill=255); o=Image.new('RGBA',(W,H)); o.paste(noise(im,'side'+str(inner)),(0,0),m)
    if not inner: return o
    low_,high=round(H-TOP*PX),round(H-FL*PX); box=(0,low_,W,high); o.paste(shine(o.crop(box),(1.13,1.02,.82),(.74,.76,.88),.75,0 if mid else round(8.9*PX)),box[:2]); return o
def make(out):
    T=lambda im,n:im.save(out+f'textures/item/train_{n}.png'); F=lambda s,b='arialbd':font(s,b)
    for n,c in dict(dark=DARK,black=BLACK,steel=STEEL,inner=INNER,floor=FLOOR,light=LIGHT,seat=SEAT,deskgrey=(46,46,54),green=(80,200,110),red=(220,60,60),orange=(240,130,50),sky=(70,150,240),blue=(24,92,196)).items(): T(noise(Image.new('RGBA',(16,16),(*c,255)),n),n)
    g=Image.new('RGBA',(32,48),(*SEAT,255)); d=ImageDraw.Draw(g); d.rectangle((5,1,26,13),fill=INNER); d.rectangle((5,13,26,13),fill=(190,190,198)); T(noise(g,'chair'),'chair')     # the driver's. The head cushion is painted on
    b=Image.new('RGBA',(64,48)); [b.paste(g,(q,0)) for q in(0,32)]; ImageDraw.Draw(b).rectangle((30,0,33,47),fill=(18,40,84)); T(noise(shine(b,(1.5,1.38,1.12),(.95,.98,1.12),.4),'chair2'),'chair2'); T(noise(shine(Image.new('RGBA',(16,48),(*SEAT,255)),(1.5,1.38,1.12),(.95,.98,1.12),.4),'chairside'),'chairside'); b=Image.new('RGBA',(64,32),(*SEAT,255)); ImageDraw.Draw(b).rectangle((30,0,33,31),fill=(18,40,84)); T(noise(b,'seat2'),'seat2')
    # The ceiling glows as one letter of a font on a text display, because the game never darkens text. The model has the same picture behind it, only darker.
    c=Image.new('RGBA',(256,64)); d=ImageDraw.Draw(c)
    for y in range(64): X=abs((y+.5)/64*2-1)*CEIL; a=max(0,abs(X-1)-.1); d.line((0,y,255,y),fill=((255,252,238) if a==0 else mix((196,166,122),(255,234,190),math.exp(-(a/.45)**1.2)))+(255,))
    [os.makedirs(out+q,exist_ok=True) for q in('font','textures/font')]; noise(c,'ceiling',2).save(out+'textures/font/train_ceiling.png'); json.dump({'providers':[{'type':'bitmap','file':'stalin:font/train_ceiling.png','height':64,'ascent':30,'chars':['\ue000']}]},open(out+'font/train_ceiling.json','w')); T(noise(c,'ceiling',2).rotate(90,expand=True).resize((64,16)),'ceiling')
    c=Image.new('RGBA',(160,16)); d=ImageDraw.Draw(c)
    for x in range(160): X=abs((x+.5)/160*2-1)*(HW-.07); a=min(abs(X-.62),abs(X-2.36)); d.line((x,0,x,15),fill=((130,200,255) if a<.032 else mix((44,45,54),BLUE,.62*math.exp(-a/.17)))+(255,))
    T(noise(c,'floorglow',2),'floorglow'); c=Image.new('RGBA',(64,16)); d=ImageDraw.Draw(c)
    for x in range(64): X=abs((x+.5)/64*2-1)*.55; d.line((x,0,x,15),fill=mix((26,58,120),BLUE,.6*math.exp(-(.62-X)/.14))+(255,))
    T(noise(c,'aisle',2),'aisle'); T(noise(shine(Image.new('RGBA',(16,96),(*INNER,255)),(1.13,1.02,.82),(.74,.76,.88),.6),'endwall'),'endwall')
    b=Image.new('RGBA',(96,32)); d=ImageDraw.Draw(b); [(d.ellipse((q,0,q+31,31),fill=STEEL),d.ellipse((q+4,4,q+27,27),fill=(112,116,126)),d.ellipse((q+12,12,q+19,19),fill=(196,200,208))) for q in(0,64)]; T(noise(b,'wheels'),'wheels')
    g=Image.new('RGBA',(32,32),(*GLASS,56)); d=ImageDraw.Draw(g); d.polygon([(4,32),(12,32),(28,0),(20,0)],fill=(235,246,255,80)); T(g,'glass')
    def screen(n,paint): im=Image.new('RGBA',(192,112),(10,15,24,255)); d=ImageDraw.Draw(im); d.rectangle((0,0,191,111),outline=(60,74,100),width=2); d.fontmode='1'; paint(d); T(im,n)
    grey=(130,144,170); screen('screen_left',lambda d:(d.text((10,8),'NEXT STOP',font=F(15),fill=grey),d.line((14,96,178,96),fill=(60,74,100),width=3)))
    screen('screen_mid',lambda d:d.text((96,66),'km/h',font=F(14),fill=grey,anchor='mm')); screen('screen_right',lambda d:[d.text((10,8+i*20),t,font=F(14),fill=grey) for i,t in enumerate(('DOORS [D]','LIMIT','RIDERS','TRACK','POWER'))])
    for look,c in LOOK.items():
        for mid in(False,True):
            for shut in(True,False): car(out,look,c,T,mid,shut)
        leaves(out,look+'_',c,T)
    s=Model(out); s.box((-.05,0,9.95),(.05,.36,10.05),'steel'); s.box((-.13,.33,9.9),(.13,.46,10.1),'green'); s.save('lever')   # turns around the model's middle
    s=Model(out)                                       # the steps that slide out under the doors
    for q in(-1,1): x=sorted((q*2.45,q*3.5)); s.box((x[0],.04,10),(x[1],.144,12),'steel'); e=sorted((q*3.42,q*3.52)); s.box((e[0],.02,10),(e[1],.15,12),'blue'); [s.box((x[0]+.02,-.5,z),(x[1]-.1,.04,z+.1),'dark') for z in(10.2,11.7)]
    s.save('steps')
def car(out,look,c,T,mid,shut):
    k=look+'_'; m=Model(out); sd=k+('mid_' if mid else 'nose_')+('shut_' if shut else 'open_')
    for n,a in(('body',c['body']),('roof',c['roof']),('stripe',c['stripe']),('low',c['low'])): T(noise(Image.new('RGBA',(16,16),(*a,255)),n),k+n)
    T(side(c,False,False,shut,mid),sd+'w'); T(side(c,True,False,shut,mid),sd+'e'); T(side(c,False,True,shut,mid),sd+'in')
    for (a,wa),(b,wb) in [((0,HW),(L,HW))] if mid else zip(WIDE,WIDE[1:]):           # the sides
        n=math.hypot(b-a,wb-wa); g=math.degrees(math.atan2(wb-wa,b-a)); u=(a/L,0,b/L,1); r=(b/L,0,a/L,1)
        for q,out_,in_ in((1,'east','west'),(-1,'west','east')):
            box=((wb-TH,0,b-n),(wb,5,b)) if q>0 else ((-wb,0,b-n),(-wb+TH,5,b)); t=('y',q*g,(q*wb,0,b)) if g else None
            m.box(*box,{out_:(sd+('e' if q>0 else 'w'),r if q>0 else u)},t); m.box(*box,{in_:(sd+'in',u if q>0 else r)},t,glow=GLOW['wall'] if mid or a>=8.9 else 0)     # it stays dark around the driver, who has to see out
    def plate(name,i,paint,under='inner',swap=False):  # the front, top and windscreen frame
        p,q=LINE[i],LINE[i+1]; p,q=(q,p) if swap else (p,q); wa,wb=wide(p[0]),wide(q[0]); T(noise(trapeze(math.dist(p,q),wa,wb,paint),name),k+name); T(trapeze(math.dist(p,q),wa,wb,lambda d,X,H:paint(d,X,H) if under is None else d.rectangle((0,0,160,H),fill={'inner':INNER,'dark':DARK}[under])),k+name+'_in')
        A,B=(k+name,(0,0,1,1)),(k+name+'_in',(0,1,1,0)); m.slope(p,q,wa,wb,{'up':B,'down':(A[0],(0,1,1,0))} if swap else {'up':A,'down':B})
    if not mid: nose(m,c,k,look,T,plate)
    rf=0 if mid else 8.9
    body(m,c,k,look,T,mid,shut,rf)
    m.save(('mid_' if mid else 'nose_')+('shut' if shut else 'open'),0 if mid else 5.5)
def nose(m,c,k,look,T,plate):
    fill=lambda col:lambda d,X,H:d.rectangle((0,0,160,H),fill=col)
    plate('chin',0,fill(DARK),'dark',True)
    plate('lamps',1,lambda d,X,H:(fill(BLACK)(d,X,H),[d.rectangle((X(min(q*.4,q*.88)),H*.2,X(max(q*.4,q*.88)),H*.8),fill=LIGHT) for q in(-1,1)]),'dark')
    def hood(wa,wb):
        def f(d,X,H):
            fill(c['body'])(d,X,H)
            for a,b in(((-.2,.2),) if look=='white' else ((-.3,-.2),(.2,.3))): d.polygon([(X(a*wa),0),(X(b*wa),0),(X(b*wb),H),(X(a*wb),H)],fill=c['stripe'])
        return f
    for i,n in((2,'hood1'),(3,'hood2')): plate(n,i,hood(wide(LINE[i][0]),wide(LINE[i+1][0])),'dark')
    p,q=LINE[4],LINE[5]; wa,wb=wide(p[0]),wide(q[0])
    plate('frame',4,lambda d,X,H:(fill(BLACK)(d,X,H),d.polygon([(X(-wa+.16),5),(X(wa-.16),5),(X(wb-.16),H-5),(X(-wb+.16),H-5)],fill=(0,0,0,0))),None)
    plate('brow',5,fill(c['roof']))
    h=wide(DESK)-.1; z=DESK
    m.box((-h+.12,FL+1.02,z-.75),(h-.12,FL+1.12,z+.05),{'up':'deskgrey','south':'deskgrey'}); m.box((-h,FL,z+.05),(h,FL+.9,z+.4),{'south':'black','up':'deskgrey','east':'black','west':'black'})
    m.slope((z+.05,FL+1.12),(z+.45,FL+.88),h,h,{'up':'deskgrey'}); m.box((-h,FL+.84,z+.4),(h,FL+.9,z+.47),k+'stripe' if look=='white' else 'blue')
    for x,w,n in((-1.5,.93,'screen_left'),(-.51,1.02,'screen_mid'),(.57,.93,'screen_right')): y=FL+1.12; m.box((x-.03,y-.02,z-.14),(x+w+.03,y+w*.585+.03,z-.06),'dark'); m.box((x,y,z-.06),(x+w,y+w*.585,z-.05),{'south':(n,(0,0,1,1))},glow=15)
    for x,n in((h*.76,'red'),): m.box((x-.05,FL+.95,z+.12),(x+.05,FL+1.3,z+.22),'steel'); m.box((x-.12,FL+1.27,z+.08),(x+.12,FL+1.39,z+.26),n)
    for i,n in enumerate(('blue','green','sky','orange','red','inner')): x=-.43+i*.15; m.box((x,FL+.95,z+.2),(x+.09,FL+1.06,z+.3),n)
    chair(m,0,DRIVER+.1,.82)
    n=math.dist(p,q); pane=trapeze(n,wa-.14,wb-.14,lambda d,X,H:(d.rectangle((0,0,160,H),fill=(*GLASS,44)),d.polygon([(30,H),(62,H),(84,0),(52,0)],fill=(235,246,255,72)))); T(pane,k+'windscreen'); m.slope((p[0],p[1]-.03),(q[0],q[1]-.03),wa-.14,wb-.14,{'up':(k+'windscreen',(0,0,1,1))},.02)
def body(m,c,k,look,T,mid,shut,rf):
    m.box((-HW,TOP-TH,rf),(HW,TOP,L),{'up':k+'roof','south':k+'roof','north':k+'roof'}); m.box((-1.6,TOP,.2 if mid else 9.6),(1.6,TOP+.28,L-.2),k+'roof'); m.box((-1.1,.2,.05 if mid else .7),(1.1,.28,L),'dark'); m.box((-2.45,.3,rf),(2.45,.36,L),{'down':'dark'})
    for z in(3.6,14.6):                                # wheels
        m.box((-.7,.18,z),(.7,.6,z+2.6),'dark')
        for x in(-.94,.8): m.box((x,.005,z+.1),(x+.14,.805,z+2.5),{k:('wheels',(0,0,1,1)) for k in('east','west')})
    # ---- inside
    for a,b in((.06,L-.06),) if mid else((5.5,7.0),(7.0,8.9),(8.9,L-.06)): w=wide(a)-.05 if a<8.9 and not mid else HW-.07; lit=mid or a>=8.9; m.box((-w,FL-.08,a),(w,FL,b),{'up':('floorglow' if lit else 'floor',(0,0,1,1))},glow=GLOW['floor'] if lit else 0)
    m.box((-.55,FL,.1 if mid else 9.4),(.55,FL+.012,L-.1),{'up':('aisle',(0,0,1,1))},glow=GLOW['floor']); m.box((-HW+.06,TOP-.12,rf+.06),(HW-.06,TOP-.1,L-.06),{'down':('ceiling',(0,0,1,1)),'north':'inner'},glow=GLOW['ceiling'])
    for back in(True,False) if mid else(True,):         # end walls with a way through, and half of the rubber tunnel to the next car
        z0,z1=(L-.06,L) if back else(0,.06); of,inn=({'south':k+'body'},'north') if back else ({'north':k+'body'},'south'); h_=lambda y0,y1:('endwall',(0,(TOP-y1)/(TOP-FL),1,min(1,(TOP-y0)/(TOP-FL)))); g0,g1=(L-.05,L+.52) if back else(-.52,.05)
        for a,b in((-HW+.01,-.5),(.5,HW-.01)): m.box((a,.28,z0),(b,TOP-.01,z1),{**of,**({'west':k+'body'} if a>0 else {'east':k+'body'})}); m.box((a,FL,z0),(b,TOP-.01,z1),{inn:h_(FL,TOP-.01)},glow=GLOW['wall'])
        m.box((-.5,FL+2.2,z0),(.5,TOP-.01,z1),of); m.box((-.5,FL+2.2,z0),(.5,TOP-.01,z1),{inn:h_(FL+2.2,TOP-.01)},glow=GLOW['wall']); m.box((-.5,.28,z0),(.5,FL-.09,z1),of)
        for a,b in((-.72,-.5),(.5,.72)): m.box((a,FL-.2,g0),(b,FL+2.4,g1),'black')
        m.box((-.5,FL+2.2,g0),(.5,FL+2.4,g1),'black'); m.box((-.5,FL-.2,g0),(.5,FL,g1),'dark')
    for z in MID_ROWS if mid else ROWS:
        for x in(-1.5,1.5): chairs(m,x,z+.1)
    for x in(-1.62,1.62):
        for z in(8.75,11.25) if mid else(9.75,12.25): m.box((x-.04,FL,z-.04),(x+.04,TOP-.12,z+.04),k+'stripe' if look=='white' else 'blue',glow=GLOW['chair'])
    # ---- glass, last: only the outside is there, so it is invisible from the inside
    w=[(a,b,low(a,mid),WY[1]) for a,b in(MID_WIN if mid else WIN)]+([(z+LEAF[0],z+LEAF[1],LEAF[2],LEAF[3]) for z in((9,10) if mid else(10,11))] if shut else [])
    for a,b,y0,y1 in w: m.box((HW-.05,y0,a),(HW-.03,y1,b),{'east':('glass',(0,0,1,1))}); m.box((-HW+.03,y0,a),(-HW+.05,y1,b),{'west':('glass',(0,0,1,1))})
def chair(m,x,z,up=0): y=FL+.3+up; m.box((x-.42,y,z-.42),(x+.42,y+.28,z+.42),'seat'); m.box((x-.42,y+.28,z+.28),(x+.42,y+1.55,z+.46),{**dict.fromkeys(('east','west','up'),'seat'),**dict.fromkeys(('north','south'),('chair',(0,0,1,1)))}); m.box((x-.1,FL,z-.1),(x+.1,y,z+.1),'dark')
def chairs(m,x,z):                                     # two seats side by side are one box each, the gap between them is painted
    y=FL+.3; g=GLOW['chair']; m.box((x-.87,y,z-.42),(x+.87,y+.28,z+.42),{'up':('seat2',(0,0,1,1)),'north':('seat2',(0,.8,1,1)),'east':'seat','west':'seat','south':'seat'},glow=g); b,e=('chair2',(0,0,1,1)),('chairside',(0,0,1,1)); m.box((x-.87,y+.28,z+.28),(x+.87,y+1.55,z+.46),{'north':b,'south':b,'east':e,'west':e,'up':('chair2',(0,0,1,.08))},glow=g); m.box((x-.12,FL,z-.12),(x+.12,y,z+.12),'dark')
def leaves(out,k,c,T):
    im=Image.new('RGBA',(32,96),(*c['body'],255)); d=ImageDraw.Draw(im); d.rectangle((0,0,31,95),outline=c['stripe']); d.rectangle((6,10,25,52),fill=(0,0,0,0)); T(noise(im,'leaf'),k+'leaf')
    for name,q in(('left',-1),('right',1)):            # one door leaf, at z 10 to 11
        s=Model(out); x=sorted((q*2.52,q*2.58)); o='east' if q>0 else 'west'; s.box((x[0],FL,10),(x[1],DOORTOP,11),{'east':(k+'leaf',(0,0,1,1)),'west':(k+'leaf',(0,0,1,1)),'north':k+'body','south':k+'body'}); s.box((x[0]+.02,LEAF[2],10+LEAF[0]),(x[1]-.02,LEAF[3],10+LEAF[1]),{o:('glass',(0,0,1,1))}); s.save('leaf_'+name)

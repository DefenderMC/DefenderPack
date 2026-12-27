"""The model of the big transformer with its yard (DefenderPower 3.1), 13 x 10 blocks and 10 high.
It only adds files, like make_house.py. Everything is in blocks. 0 0 0 is the middle of the ground, the front with the gate is at low z. The places where cables hang are in Machine.java too: thin 0 6.4 -1.8, thick -3 -1 1 3, 7.9, 3.5."""
import math,os,sys
from train.build_power import M,pictures_of
from power.make_towers import brace,fence
def bushing(b,x,y,z,high,w=.2,rings=None):               # a brown insulator with its rings, and a metal cap
    n=rings or max(3,round(high/.26)); b((x-w*.45,y,z-w*.45),(x+w*.45,y+high,z+w*.45),'dark')
    for i in range(n): r=w*(1.15-.35*i/n); q=y+.06+i*(high-.18)/n; b((x-r,q,z-r),(x+r,q+.11,z+r),'insul')
    b((x-.09,y+high-.05,z-.09),(x+.09,y+high+.05,z+.09),'plant_silver')
def bar(b,p,q,w,m):                                      # straight from p to q, along x or z it may rise
    d=[v-u for u,v in zip(p,q)]; l=math.sqrt(sum(v*v for v in d)); c=[(u+v)/2 for u,v in zip(p,q)]
    if abs(d[0])<1e-6: b((c[0]-w,c[1]-w,c[2]-l/2),(c[0]+w,c[1]+w,c[2]+l/2),m,rot=('x',-math.degrees(math.atan2(d[1],d[2])),c))
    elif abs(d[2])<1e-6: b((c[0]-l/2,c[1]-w,c[2]-w),(c[0]+l/2,c[1]+w,c[2]+w),m,rot=('z',math.degrees(math.atan2(d[1],d[0])),c))
    else: raise ValueError(d)
def body(b,x,z,w,d,h,cool=True):
    """A transformer tank, w wide and d deep, h to its lid."""
    b((x-w/2-.35,.15,z-d/2-.35),(x+w/2+.35,.35,z+d/2+.35),'plant_concrete'); b((x-w/2-.15,.35,z-d/2+.3),(x+w/2+.15,.55,z-d/2+.6),'plant_frame'); b((x-w/2-.15,.35,z+d/2-.6),(x+w/2+.15,.55,z+d/2-.3),'plant_frame')
    b((x-w/2,.55,z-d/2),(x+w/2,h,z+d/2),'plant_pale'); b((x-w/2-.12,h,z-d/2-.12),(x+w/2+.12,h+.16,z+d/2+.12),'plant_silver')
    n=round(w/.9)
    for i in range(n+1): q=x-w/2+.1+(w-.2)*i/n; b((q-.06,.6,z-d/2-.1),(q+.06,h,z-d/2),'plant_silver'); b((q-.06,.6,z+d/2),(q+.06,h,z+d/2+.1),'plant_silver')
    b((x-w/2-.05,h*.55,z-d/2-.06),(x+w/2+.05,h*.55+.12,z+d/2+.06),'plant_silver')
    if cool:
        for s in(-1,1):                                  # the cooling ribs on both sides, with fans under them
            X=x+s*(w/2+.12); lo,hi=sorted((X,X+s*.95))
            for i in range(9): q=z-d/2+.15+i*(d-.45)/8; b((lo,.95,q),(hi,h-.25,q+.14),'plant_silver')
            for y in(1.05,h-.55): b((lo,y,z-d/2+.1),(hi-.1 if s>0 else hi,y+.18,z+d/2-.1),'plant_pale')
            for q in(-d/4,d/4): b((lo+.1,.5,z+q-.45),(hi-.1,.85,z+q+.45),'plant_vent')
def yard(b):
    b((-6.5,0,-5),(6.5,.15,5),'stone'); b((-1.5,.15,-4.8),(1.5,.17,-3.2),'plant_concrete'); fence(b,6.4,4.9)
    body(b,0,-.5,4.9,3.6,3.9)
    b((-2.3,4.75,.75),(2.3,5.35,1.35),'plant_pale'); [b((x,4.05,.9),(x+.16,4.8,1.2),'plant_frame') for x in(-1.9,1.75)]; b((2.3,4.9,.9),(2.36,5.2,1.2),'white'); b((-.08,4.05,.98),(.08,4.75,1.14),'plant_red')     # the oil tank on top
    for x in(-1.5,0,1.5): bushing(b,x,4.06,.1,2.1,.3)    # high voltage
    bushing(b,0,4.06,-1.8,2.3,.26); [bushing(b,x,4.06,-1.75,.8,.17) for x in(-1.4,1.4)]
    b((3.75,.15,-3.55),(4.85,2.1,-2.85),'steel'); b((3.95,.6,-3.6),(4.65,1.9,-3.55),'plant_frame'); b((4.1,1.35,-3.63),(4.5,1.7,-3.6),'lcdon',glow=12); b((3.7,2.1,-3.65),(4.9,2.2,-2.75),'dark')      # its cupboard
    b((2.5,.17,-3.0),(3.75,.3,-2.8),'plant_frame'); b((-.45,1.6,-2.42),(.45,2.35,-2.36),'gold'); b((-.07,1.7,-2.46),(.07,2.25,-2.42),'dark')
    b((-4.9,.15,-3.6),(-4.0,1.1,-2.9),'plant_red'); b((-4.8,1.1,-3.5),(-4.1,1.2,-3.0),'dark')                                                 # sand for a fire
    for s in(-1,1):                                      # the steel frame over the back
        x=s*5; b((x-.45,.15,3.05),(x+.45,.6,3.95),'plant_concrete')
        for p in(-.3,.3):
            for q in(3.2,3.8): b((x+p-.07,.6,q-.07),(x+p+.07,10,q+.07),'pole')
        for y in range(5): brace(b,'z',3.2,x-.3,x+.3,.7+y*1.8,2.5+y*1.8,.035,'pole'); brace(b,'x',x-s*.3,3.2,3.8,.7+y*1.8,2.5+y*1.8,.035,'pole')
        b((x-.4,9.95,3.1),(x+.4,10.05,3.9),'pole'); b((x-.05,10,3.45),(x+.05,10.6,3.55),'steel')
    for y in(9.05,9.55):
        for q in(3.2,3.8): b((-4.7,y,q-.06),(4.7,y+.12,q+.06),'pole')
    for i in range(8):
        x=-4.7+i*1.175; brace_=1 if i%2 else -1
        for q in(3.2,3.8): a=math.degrees(math.atan2(.45,1.175))*brace_; b((x,9.3,q-.03),(x+1.175,9.36,q+.03),'pole',rot=('z',a,(x+.5875,9.33,q)))
    for x in(-3,-1,1,3):
        b((x-.1,8.95,3.2),(x+.1,9.05,3.8),'pole'); b((x-.05,7.9,3.45),(x+.05,9,3.55),'dark')
        for i in range(5): b((x-.2,8.05+i*.18,3.3),(x+.2,8.13+i*.18,3.7),'insul')
        b((x-.07,7.82,3.43),(x+.07,7.96,3.57),'plant_silver')
    b((-3,7.86,3.47),(-1,7.9,3.53),'dark'); b((1,7.86,3.47),(3,7.9,3.53),'dark'); b((-1.55,7.86,3.47),(-1.5,7.9,3.53),'dark')
    for x,X in((-1.5,-1.5),(0,0),(1.5,1.5)): bar(b,(x,6.2,.1),(X,7.88,3.5),.03,'dark')
    b((-1,7.86,3.47),(1,7.9,3.53),'dark')
def make(R):
    m=M(16/6,(0,5,0)); yard(m.box); m.save(R,'power_yard')
    pictures_of(R,{'power_yard':([('power_yard',(0,0,0),6/16,1)],(-10,8,-17),(0,-.3,0),40)})
if __name__=='__main__': make('build/train/assets/stalin/')

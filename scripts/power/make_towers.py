"""The models for the big power towers and the substation. Everything is in blocks. The places where cables hang are in Thing.java in DefenderPower too."""
import math
from train.build_power import M,pictures_of
def brace(b,axis,at,lo,hi,y0,y1,w,m='steel'):            # a cross on one side of a lattice
    for s in(1,-1):
        a=math.degrees(math.atan2(y1-y0,hi-lo)); l=math.hypot(y1-y0,hi-lo); c,y=(lo+hi)/2,(y0+y1)/2
        if axis=='z': b((c-l/2,y-w,at-w),(c+l/2,y+w,at+w),m,rot=('z',s*a,(c,y,at)))
        else: b((at-w,y-w,c-l/2),(at+w,y+w,c+l/2),m,rot=('x',s*a,(at,y,c)))
def insul(b,x,y,z=0,k=1):
    b((x-.08*k,y,z-.08*k),(x+.08*k,y+1.2*k,z+.08*k),'dark')
    for i in range(4): b((x-.24*k,y+(.1+i*.28)*k,z-.24*k),(x+.24*k,y+(.22+i*.28)*k,z+.24*k),'insul')
def fence(b,x,z,gate=1.6):
    n=int(x*2/2); 
    for s in(-1,1):
        for i in range(n+1): q=-x+2*x*i/n; (abs(q)<gate-.3 and s<0) or b((q-.08,.15,s*z-.08),(q+.08,2.3,s*z+.08),'steel')
        k=int(z*2/2)
        for i in range(1,k): q=-z+2*z*i/k; b((s*x-.08,.15,q-.08),(s*x+.08,2.3,q+.08),'steel')
        for y in(.5,.95,1.4,1.85,2.2):
            b((s*x-.03,y,-z),(s*x+.03,y+.06,z),'steel')
            if s>0: b((-x,y,z-.03),(x,y+.06,z+.03),'steel')
            else: b((-x,y,-z-.03),(-gate,y+.06,-z+.03),'steel'); b((gate,y,-z-.03),(x,y+.06,-z+.03),'steel')
    for s in(-1,1): b((s*gate-.12,.15,-z-.12),(s*gate+.12,2.6,-z+.12),'dark')
    b((-gate,.5,-z-.03),(gate,.6,-z+.03),'red'); b((-gate,1.9,-z-.03),(gate,2,-z+.03),'red')
    b((gate+.5,1.0,-z-.1),(gate+1.5,1.8,-z-.04),'gold'); b((gate+.93,1.12,-z-.13),(gate+1.07,1.68,-z-.09),'dark')
def trafo(b,x,z,k=1.0):
    b((x-1.5*k,.15,z-1.2*k),(x+1.5*k,.4,z+1.2*k),'stone'); b((x-1.1*k,.4,z-.8*k),(x+1.1*k,2.9*k,z+.8*k),'dark')
    for i in range(5): q=x+(-1.0+i*.44)*k; b((q,.6,z-1.1*k),(q+.24*k,2.6*k,z+1.1*k),'copper')
    b((x-1.25*k,2.9*k,z-.95*k),(x+1.25*k,3.05*k,z+.95*k),'steel')
    for q in(-.75,0,.75): insul(b,x+q*k,3.05*k,z,.95)
def gantry(b,z,x,y):
    for s in(-x,x): b((s-.2,.15,z-.2),(s+.2,y+.6,z+.2),'pole'); b((s-.4,.15,z-.4),(s+.4,.6,z+.4),'stone')
    b((-x,y,z-.22),(x,y+.35,z+.22),'pole')
    for q in(-2,0,2): insul(b,q,y-1.1,z,.9)

def make(R):
    for sea in(0,1):                                     # the body never turns, so its solid blocks fit
        m=M(1,(0,0,0)); b=m.box
        if sea: b((-2.9,-.5,-2.9),(2.9,0,2.9),'stone')
        for x in(-2.2,2.2):
            for z in(-2.2,2.2): b((x-.5,0,z-.5),(x+.5,.6,z+.5),'stone')
        for y0,y1,r in((0,5,2.2),(5,9.5,1.7),(9.5,13.5,1.25),(13.5,17,.85)):
            for x in(-r,r):
                for z in(-r,r): b((x-.15,y0,z-.15),(x+.15,y1,z+.15),'pole')
            for q in(-r,r):
                brace(b,'z',q,-r,r,y0,y1,.07,'pole'); brace(b,'x',q,-r,r,y0,y1,.07,'pole')
                b((-r-.15,y1-.12,q-.12),(r+.15,y1+.1,q+.12),'pole'); b((q-.12,y1-.12,-r-.15),(q+.12,y1+.1,r+.15),'pole')
        m.save(R,'power_tower_sea' if sea else 'power_tower')
    m=M(1,(0,0,0)); b=m.box; r=.6                        # the head turns with the cables
    for x in(-r,r):
        for z in(-r,r): b((x-.13,16.9,z-.13),(x+.13,23,z+.13),'pole')
    for q in(-r,r):
        for y in(17,20): brace(b,'z',q,-r,r,y,y+3,.06,'pole'); brace(b,'x',q,-r,r,y,y+3,.06,'pole'); b((-r-.13,y+2.9,q-.1),(r+.13,y+3.08,q+.1),'pole'); b((q-.1,y+2.9,-r-.13),(q+.1,y+3.08,r+.13),'pole')
    for y,w in((17,5),(20.6,3.8)):
        for s in(-1,1):
            lo,hi=sorted((s*.5,s*w)); b((lo,y,-.3),(hi,y+.18,-.14),'pole'); b((lo,y,.14),(hi,y+.18,.3),'pole'); l=math.hypot(w-.5,1.3); a=math.degrees(math.atan2(1.3,w-.5)); c=s*(w+.5)/2; b((c-l/2,y+.65,-.08),(c+l/2,y+.8,.08),'pole',rot=('z',-s*a,(c,y+.72,0)))
            insul(b,s*(w-.15),y-1.2)
    b((-.2,23,-.2),(.2,24,.2),'red'); m.save(R,'power_head')
    m=M(16/3,(0,0,0)); b=m.box                           # the legs down to the ground, 3 deep here. The plugin stretches them
    for x in(-2.2,2.2):
        for z in(-2.2,2.2): b((x-.22,-3,z-.22),(x+.22,0,z+.22),'pole')
    for q in(-2.2,2.2):
        for i in range(2): brace(b,'z',q,-2.2,2.2,-1.5-i*1.5,-i*1.5,.03,'pole'); brace(b,'x',q,-2.2,2.2,-1.5-i*1.5,-i*1.5,.03,'pole')
    m.save(R,'power_foot')
    for name,w in(('power_wire',.045),('power_wire_b',.018),('power_wire_c',.009)):   # 8 long and hanging 1, stretched by the plugin. The more it hangs, the thinner it is here
        m=M(16/3,(0,0,0)); n=16; h=lambda t:-4*t*(1-t)
        for i in range(n):
            p,q=i/n,(i+1)/n; a,c=(h(p),-4+8*p),(h(q),-4+8*q); Y,Z=(a[0]+c[0])/2,(a[1]+c[1])/2; l=math.dist(a,c); m.box((-.045,Y-w,Z-l/2),(.045,Y+w,Z+l/2),'dark',rot=('x',-math.degrees(math.atan2(c[0]-a[0],c[1]-a[1])),(0,Y,Z)))
        m.save(R,name)
    m=M(16/6,(0,0,0)); b=m.box; b((-6.5,0,-5),(6.5,.15,5),'stone'); fence(b,6.4,4.9); gantry(b,3.3,4.8,7.6); trafo(b,-2.6,-.4); trafo(b,2.6,-.4); gantry(b,-3.1,4.8,5.6)
    for q in(-2,0,2): b((q-.05,4.6,-3.1),(q+.05,4.7,3.3),'dark')
    b((5.0,.15,-3.6),(6.0,2.1,-2.2),'steel'); b((4.94,.9,-3.2),(5,1.5,-2.6),'lcdon',glow=12); m.save(R,'power_station')
    pictures_of(R,{'power_tower':([('power_tower',(0,0,0),1,1),('power_head',(0,0,0),1,1)],(-19,20,-36),(0,12,0),36),'power_station':([('power_station',(0,0,0),6/16,1)],(-10,9,-15),(0,2.8,0),42)})
if __name__=='__main__': make('build/train/assets/stalin/')

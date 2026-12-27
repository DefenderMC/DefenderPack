"""The models of the train depot (DefenderPower 3.2): transformer, battery rack, control room and red lamp.
It only adds files, like make_house.py. Everything is in blocks. The front is at low z, right for somebody who stands in front of it is low x. The places where cables hang are in Thing.java too."""
import math,os,sys
from train.build_power import M,pictures_of
from power.make_yard import bushing,body,bar
def rail_fence(b,x,z,gap):                               # closed all around, only the box for the cables stands in the front
    for s in(-1,1):
        for i in range(9): q=-x+x*i/4; (s<0 and abs(q)<gap) or b((q-.06,.15,s*z-.06),(q+.06,2,s*z+.06),'steel')
        for i in range(1,5): q=-z+2*z*i/5; b((s*x-.06,.15,q-.06),(s*x+.06,2,q+.06),'steel')
        for y in(.5,1,1.5,1.92):
            b((s*x-.03,y,-z),(s*x+.03,y+.06,z),'steel')
            if s>0: b((-x,y,z-.03),(x,y+.06,z+.03),'steel')
            else: b((-x,y,-z-.03),(-gap,y+.06,-z+.03),'steel'); b((gap,y,-z-.03),(x,y+.06,-z+.03),'steel')
def transformer(b):                                      # 9 x 6. z 0 is the middle, the front row is -3 to -2
    b((-4.5,0,-3),(4.5,.15,3),'stone'); rail_fence(b,4.4,2.85,.7)
    body(b,0,1,3.0,2.5,3.1)
    b((-1.4,3.95,1.5),(1.4,4.4,1.95),'plant_pale'); [b((x,3.25,1.6),(x+.14,4.0,1.85),'plant_frame') for x in(-1.2,1.06)]
    for x in(-1,0,1): bushing(b,x,3.26,1.0,1.6,.22)       # high voltage
    for x in(-.9,0,.9): bushing(b,x,3.26,.15,.7,.13)      # low voltage, to the box and to the wire
    b((-.55,.15,-2.98),(.55,2.1,-2.35),'steel'); b((-.48,.35,-3.02),(.48,1.95,-2.98),'plant_frame'); b((-.6,2.1,-3.02),(.6,2.2,-2.3),'dark'); b((-.12,1.38,-3.0),(.12,1.62,-2.93),'insul'); b((-.4,.6,-3.05),(.4,1.1,-3.02),'gold'); b((-.06,.68,-3.07),(.06,1.02,-3.05),'dark'); b((.2,1.7,-3.05),(.4,1.85,-3.02),'lcdon',glow=12)
    b((-.35,.17,-2.3),(-.1,.32,-.3),'plant_frame'); b((.1,.17,-2.3),(.35,.32,-.3),'plant_frame')
    b((-3.12,.15,-2.62),(-2.88,5.4,-2.38),'pole'); b((-3.3,.15,-2.8),(-2.7,.5,-2.2),'plant_concrete'); b((-3.06,5.4,-2.56),(-2.94,5.55,-2.44),'dark')           # the post of the wire
    for i in range(3): b((-3.18,5.02+i*.13,-2.68),(-2.82,5.09+i*.13,-2.32),'insul')
    bar(b,(-3,5.0,-2.5),(-3,3.95,.15),.03,'dark'); b((-3,3.92,.12),(-.9,3.98,.18),'dark')
    for s in(-1,1):                                      # the frame for the towers behind it
        x=s*4; b((x-.2,.15,2.3),(x+.2,6.1,2.7),'pole'); b((x-.35,.15,2.15),(x+.35,.5,2.85),'plant_concrete')
    b((-4.2,5.75,2.36),(4.2,6.0,2.64),'pole'); b((-4.2,5.35,2.44),(4.2,5.45,2.56),'pole')
    for i in range(8): x=-4+i; b((x,5.56,2.47),(x+1,5.62,2.53),'pole',rot=('z',(1 if i%2 else -1)*17,(x+.5,5.59,2.5)))
    for x in(-3,-1,1,3):
        b((x-.06,6,2.34),(x+.06,6.9,2.46),'dark'); [b((x-.18,6.08+i*.17,2.22),(x+.18,6.16+i*.17,2.58),'insul') for i in range(5)]; b((x-.08,6.88,2.32),(x+.08,7.0,2.48),'plant_silver')
    b((-3,6.93,2.38),(3,6.97,2.42),'dark')
    for x in(-1,0,1): bar(b,(x,4.86,1.0),(x,6.93,2.4),.03,'dark')
def rack(b,lights):                                      # 5 x 2, 5 high. z -1 to 1, the front is at -1
    b((-2.5,0,-1),(2.5,.2,1),'plant_concrete'); b((-2.45,.2,-.85),(2.45,4.6,.95),'plant_frame'); b((-2.5,4.6,-.8),(2.5,4.75,1),'plant_silver')      # in front of it is room for a cable from rack to rack
    for i in range(6): x=-2.5+i*.98; b((x,.2,-.95),(x+.1,4.5,-.85),'plant_silver')
    for c in range(5):
        x=-2.36+c*.98
        for r in range(6):
            y=.35+r*.58; b((x,y,-.93),(x+.8,y+.48,-.85),'dark'); b((x+.06,y+.1,-.97),(x+.74,y+.38,-.93),'plant_pale'); b((x+.1,y+.4,-.95),(x+.24,y+.45,-.93),'red'); b((x+.56,y+.4,-.95),(x+.7,y+.45,-.93),'insul')
            on=lights>0 and c+5*r<30*lights/4; b((x+.34,y+.2,-.985),(x+.46,y+.28,-.97),'green' if on else 'off',glow=13 if on else 0)
    b((-2.3,3.9,-.97),(2.3,4.5,-.85),'dark'); b((-.62,3.98,-1.0),(.62,4.42,-.97),'lcd',glow=6)
    for i in range(4): on=i<lights; b((-.52+i*.27,4.07,-1.02),(-.3+i*.27,4.33,-1.0),('red' if lights==1 else 'green') if on else 'off',glow=15 if on else 0)
    b((-2.1,4.05,-1.0),(-1.0,4.35,-.97),'gold'); b((-1.62,4.1,-1.02),(-1.48,4.3,-1.0),'dark'); [b((1.0+i*.3,4.05,-.99),(1.16+i*.3,4.35,-.97),'plant_vent') for i in range(4)]
    b((-.16,4.6,-1.02),(.16,4.85,-.75),'steel'); b((-.08,4.52,-1.05),(.08,4.68,-.95),'insul')                                                                 # the cable comes in here
    for x in(-1.6,1.6): b((x-.35,4.75,-.4),(x+.35,4.95,.5),'plant_vent')
def panel(b,on):                                         # 9 x 3, 5 high. z -1.5 to 1.5
    g=lambda c:(c,) if on else ('off',); G=lambda n:n if on else 0
    b((-4.5,0,.5),(4.5,4.9,1.5),'plant_frame'); b((-4.4,.9,.44),(4.4,4.75,.5),'plant_pale'); b((-4.5,4.75,.4),(4.5,4.9,1.5),'plant_silver'); b((-4.5,0,.42),(4.5,.9,.5),'dark')
    b((-1.6,2.1,.4),(1.6,4.0,.44),'dark'); b((-1.52,2.18,.39),(1.52,3.92,.4),'lcd',glow=G(5))                                                                  # the big screen, its words are a text
    for s in(-1,1):
        x0,x1=sorted((s*1.85,s*4.2)); b((x0,2.1,.4),(x1,4.0,.44),'dark'); b((x0+.07,2.17,.39),(x1-.07,3.93,.4),'lcd',glow=G(4))
    for y in(2.6,3.1,3.6): b((-4.05,y,.375),(-2.0,y+.05,.39),*g('white'),glow=G(9))                                                                             # a plan of the tracks
    for i,(x,y,c) in enumerate(((-3.7,2.6,'green'),(-2.7,2.6,'red'),(-3.2,3.1,'green'),(-2.3,3.1,'gold'),(-3.8,3.6,'green'),(-2.6,3.6,'green'))): b((x,y-.05,.365),(x+.22,y+.1,.375),*g(c),glow=G(14))
    b((-3.45,2.62,.375),(-3.4,3.12,.39),*g('white'),glow=G(9)); b((-2.5,3.12,.375),(-2.45,3.62,.39),*g('white'),glow=G(9))
    for i,h in enumerate((.5,.9,.7,1.2,1.0,1.35,1.1,.8)): b((2.05+i*.25,2.3,.375),(2.2+i*.25,2.3+h,.39),*g('green' if i<6 else 'gold'),glow=G(11))                # how much is used
    for i in range(16): x=-4.1+i*.53; b((x,1.2,.4),(x+.2,1.4,.44),*g(('green','green','gold','green','red','green')[i%6]),glow=G(12)); b((x,1.55,.41),(x+.2,1.75,.44),'steel')
    b((-1.6,4.2,.4),(1.6,4.6,.44),'gold'); b((-1.5,4.27,.39),(1.5,4.53,.4),'dark')
    b((-4.5,0,-1.4),(4.5,.75,.42),'dark'); b((-4.5,.75,-1.5),(4.5,.88,.42),'oak'); b((-4.5,0,-1.45),(4.5,.12,-1.4),'steel'); [b((x-.04,.1,-1.45),(x+.04,.75,-1.4),'steel') for x in(-3,-1.5,0,1.5,3)]      # the desk
    b((-4.2,.88,-.5),(4.2,1.0,.4),'plant_silver',)
    for x in(-3,0,3):
        b((x-.65,.88,-.42),(x+.65,.94,-.12),'dark'); [b((x-.55+i*.28,.94,-.36),(x-.37+i*.28,.97,-.2),'white') for i in range(4)]                                # keys
        b((x-.05,1.0,.0),(x+.05,1.2,.1),'dark'); b((x-.55,1.12,.02),(x+.55,1.75,.08),'dark'); b((x-.5,1.17,.01),(x+.5,1.7,.02),'lcdon' if on and x else 'lcd',glow=G(9))
    for x,c in((-1.6,'red'),(-1.3,'gold'),(1.3,'green'),(1.6,'red')): b((x-.08,.88,-1.0),(x+.08,.96,-.84),c)
    b((1.0,.88,-1.1),(1.14,1.08,-.96),'white'); b((-2.2,.88,-1.2),(-1.75,.9,-.85),'white')                                                                      # a cup, and paper
    b((-.16,4.8,.42),(.16,4.94,.7),'steel'); b((-.07,4.9,.48),(.07,5.0,.62),'insul')      # at the front edge, so the cable is seen from the room
def beacon(b,on):                                        # flat on a wall, that is at z .5
    b((-.24,.18,.42),(.24,.82,.5),'steel'); b((-.18,.24,.36),(.18,.76,.42),'dark'); c,g=('red',15) if on else ('off',0)
    b((-.14,.28,.12),(.14,.72,.36),c,glow=g); b((-.1,.32,.08),(.1,.68,.12),c,glow=g)
    if on: b((-.05,.38,.07),(.05,.62,.08),'lamp',glow=15)
    for y in(.36,.5,.64): b((-.16,y-.015,.1),(.16,y+.015,.38),'steel')
    for x in(-.17,.15): b((x,.26,.09),(x+.02,.74,.38),'steel')
def make(R):
    m=M(16/6,(0,0,0)); transformer(m.box); m.save(R,'power_depot')
    for n in range(5): m=M(4,(0,0,0)); rack(m.box,n); m.save(R,f'power_rack_{n}')
    for on in(0,1): m=M(4,(0,0,0)); panel(m.box,on); m.save(R,'power_panel_on' if on else 'power_panel'); m=M(16,(0,0,0)); beacon(m.box,on); m.save(R,'power_beacon_on' if on else 'power_beacon')
    pictures_of(R,{'power_depot':([('power_depot',(0,0,0),6/16,1)],(-8,8,-13),(0,2.7,0),40),'power_rack':([('power_rack_4',(0,0,0),1/4,1)],(-4,4.5,-8),(0,2.3,0),40),
        'power_panel':([('power_panel_on',(0,0,0),1/4,1)],(-5,5,-11),(0,2.3,0),46),'power_beacon':([('power_beacon_on',(0,0,0),1/16,1)],(-.9,1.0,-1.5),(0,.5,.25),30)})
if __name__=='__main__': make('build/train/assets/stalin/')

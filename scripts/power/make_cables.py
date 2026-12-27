"""The models for cables under the ground (DefenderPower 2.1): pole to ground, hook, junction box, street box and the glowing line.
It only adds files, all names begin with train_power_ or train_item_power_, and it uses the textures that are in the pack. The front is at low z, see make_house.py. The same places are in Thing.java."""
import math,os,sys
from train.build_power import M,pictures_of
def make(R):
    new=lambda U:M(U,(0,0,0))
    m=new(16/6); b=m.box                                 # on the back of the pole: from the arm down into the ground
    for k in(-1,1):
        b((k*.75-.03,8.3,0),(k*.75+.03,8.36,.27),'dark'); a,e=(k*.75,8.33),(k*.05,7.45); l=math.dist(a,e); x,y=(a[0]+e[0])/2,(a[1]+e[1])/2
        b((x-l/2,y-.03,.24),(x+l/2,y+.03,.3),'dark',rot=('z',math.degrees(math.atan2((a[1]-e[1])*k,(a[0]-e[0])*k)),(x,y,.27)))
    b((-.08,2.6,.2),(.08,7.5,.34),'dark'); b((-.14,0,.17),(.14,2.7,.45),'plant_silver'); b((-.18,2.62,.17),(.18,2.76,.49),'steel'); b((-.3,0,.17),(.3,.22,.62),'copper')
    for y in(.9,1.9,3.6,4.7,5.8,6.9): b((-.2,y,.14),(.2,y+.08,.47 if y<2.6 else .37),'steel')
    b((-.1,1.25,.45),(.1,1.5,.47),'gold'); m.save(R,'power_down')
    m=new(16); b=m.box                                   # the hook: a plate on the wall, an arm and the white insulator that holds the cable
    b((-.16,-.2,.44),(.16,.2,.5),'steel'); b((-.05,-.05,.16),(.05,.05,.44),'plant_silver')
    for y in(-.15,.11): b((-.02,y,.42),(.02,y+.04,.44),'dark')
    b((-.09,-.09,.2),(.09,.09,.3),'insul'); b((-.12,-.12,.06),(.12,.12,.16),'white'); b((-.07,-.07,.0),(.07,.07,.06),'insul'); b((-.03,-.03,.03),(.03,.03,.2),'dark'); m.save(R,'power_hook')
    for on in(0,1):
        m=new(16); b=m.box                               # the junction box
        b((-.4,-.4,.24),(.4,.4,.5),'steel'); b((-.36,-.36,.2),(.36,.36,.24),'plant_silver'); b((-.42,.36,.18),(.42,.42,.5),'dark')
        b((-.17,-.24,.18),(.17,-.02,.2),'gold'); b((-.02,-.2,.17),(.02,-.06,.18),'dark'); b((-.06,.1,.17),(.06,.22,.2),'plant_lgreen' if on else 'red',glow=15 if on else 6)
        for x in(-.32,.28):
            for y in(-.32,.26): b((x,y,.185),(x+.04,y+.04,.2),'dark')
        b((-.48,-.07,.29),(-.4,.07,.43),'insul'); b((.4,-.07,.29),(.48,.07,.43),'insul'); b((-.07,-.48,.29),(.07,-.4,.43),'insul'); b((-.07,.42,.29),(.07,.48,.43),'insul'); m.save(R,'power_junction_on' if on else 'power_junction')
        m=new(16/3); b=m.box                             # the street box
        b((-.98,0,-.46),(.98,.14,.46),'plant_concrete'); b((-.92,.14,-.38),(.92,1.72,.38),'plant_green'); b((-.98,1.72,-.45),(.98,1.84,.45),'plant_greend'); b((-.9,1.84,-.36),(.9,1.9,.36),'plant_greend')
        for x in(-.86,.02): b((x,.22,-.41),(x+.84,1.64,-.38),'plant_green')
        b((-.02,.22,-.4),(.02,1.64,-.375),'dark')
        for x in(-.72,.16):
            for i in range(4): b((x,.32+i*.09,-.425),(x+.56,.36+i*.09,-.405),'plant_greend')
        b((-.12,.86,-.45),(-.07,1.1,-.41),'plant_silver'); b((.07,.86,-.45),(.12,1.1,-.41),'plant_silver'); b((-.62,1.0,-.425),(-.32,1.34,-.41),'plant_yellow'); b((-.5,1.06,-.43),(-.44,1.28,-.42),'dark')
        b((.5,1.3,-.43),(.64,1.42,-.41),'plant_lgreen' if on else 'red',glow=15 if on else 6); m.save(R,'power_street_on' if on else 'power_street')
    m=new(16); m.box((-.06,-.06,-.5),(.06,.06,.5),'lcdon',glow=15); m.save(R,'power_glow')
    roll=new(16); b=roll.box                             # only for the picture of the item: a drum with cable
    for z in(-.36,.28):
        for i in range(4): b((-.46,-.19,z),(.46,.19,z+.08),'spruce',rot=('z',i*45,(0,0,z)))
    for i in range(4): b((-.34,-.14,-.28),(.34,.14,.28),'copper',rot=('z',i*45,(0,0,0)))
    b((-.05,-.05,-.4),(.05,.05,.4),'steel'); b((.3,-.42,-.2),(.6,-.36,-.14),'copper'); roll.save(R,'power_roll')
    tie=new(16); b=tie.box                               # and pliers with a cable
    for k in(-1,1):
        b((-.05,-.5,-.05),(.05,.12,.05),'red',rot=('z',k*18,(0,.1,0))); b((-.06,.1,-.05),(.06,.42,.05),'steel',rot=('z',-k*10,(0,.1,0)))
    b((-.1,.03,-.08),(.1,.2,.08),'plant_silver'); b((-.6,.34,-.04),(.6,.42,.04),'dark'); b((-.6,.33,-.05),(-.42,.43,.05),'copper'); b((.42,.33,-.05),(.6,.43,.05),'copper'); tie.save(R,'power_pliers')
    one=lambda n,eye,at,fov=34,s=1/16:([(n,(0,0,0),s,1)],eye,at,fov)
    pictures_of(R,{'power_foot_piece':([('power_down',(0,0,0),6/16,1)],(-1.7,2.6,3.6),(0,1.35,.2),40),'power_under':one('power_roll',(-1.0,.8,-1.5),(0,0,0)),'power_tie':one('power_pliers',(-.3,.3,-1.9),(0,0,0),34),
        'power_hook':one('power_hook',(-.8,.6,-.9),(0,0,.28),28),'power_junction':one('power_junction_on',(-.9,.7,-1.4),(0,0,.3),38),'power_street':one('power_street_on',(-2.4,2.4,-4),(0,.95,0),32,3/16)})
    for n in('power_roll','power_pliers'): os.remove(R+f'models/item/train_{n}.json'); os.remove(R+f'items/train_{n}.json')     # only the pictures are needed
if __name__=='__main__': make('build/train/assets/stalin/')

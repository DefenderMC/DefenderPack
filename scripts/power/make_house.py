"""The models for power to the houses: pole, hanging cables, small transformer, house box, lamp, switch and the small power house.
Everything is in blocks. 0 0 0 is where the picture stands: the foot of the pole, or the middle of the bottom of the block that a lamp, box or switch is in. The front is at low z: the game turns every
item picture half round, so in the world it looks to +z. The same places are in Thing.java in DefenderPower."""
import math
from train.build_power import M,pictures_of
def make(R):
    new=lambda U:M(U,(0,0,0))
    for full in(0,1):
        m=new(16/6); b=m.box; b((-.17,0,-.17),(.17,8.9,.17),'spruce'); b((-.3,0,-.3),(.3,.5,.3),'stone'); b((-1,8.0,-.1),(1,8.2,.1),'oak')
        for x in(-.75,.75): b((x-.09,8.2,-.09),(x+.09,8.5,.09),'insul'); b((x-.14,8.3,-.14),(x+.14,8.38,.14),'insul')
        b((-.21,2.0,-.21),(.21,2.1,.21),'steel'); b((-.21,7.5,-.21),(.21,7.6,.21),'steel')
        if full:
            b((-.42,5.5,-1.05),(.42,6.9,-.25),'steel'); [b((x,5.65,-1.13),(x+.12,6.7,-.2),'dark') for x in(-.36,-.06,.24)]; b((-.46,6.9,-1.09),(.46,7.0,-.21),'dark'); b((-.3,5.9,-.25),(.3,6.05,-.1),'dark'); b((-.3,6.5,-.25),(.3,6.65,-.1),'dark')
            b((-.08,7.0,-.73),(.08,7.3,-.57),'insul'); b((-.13,7.1,-.78),(.13,7.17,-.52),'insul'); b((-.12,6.2,-1.16),(.12,6.44,-1.13),'gold')
        m.save(R,'power_pole_full' if full else 'power_pole')
    def rope(name,xs,w):                                 # one block of hanging at the size that the plugin gives it, 8 blocks long
        m=new(16/3); n=10; y=lambda t:-4*t*(1-t)
        for x0,x1 in xs:
            for i in range(n):
                p,q=i/n,(i+1)/n; a,b=[(x0+(x1-x0)*t,y(t),-4+8*t) for t in(p,q)]; l=math.dist(a[1:],b[1:]); x=(a[0]+b[0])/2; Y,Z=(a[1]+b[1])/2,(a[2]+b[2])/2; m.box((x-w,Y-w,Z-l/2),(x+w,Y+w,Z+l/2),'dark',rot=('x',-math.degrees(math.atan2(b[1]-a[1],b[2]-a[2])),(x,Y,Z)))
        m.save(R,name)
    rope('power_cable',((-.25,-.25),(.25,.25)),.018); rope('power_join',((0,-.25),(0,.25)),.018); rope('power_lead',((0,0),),.014)      # across is 3 times as big too
    for s in('on','off','none'):
        m=new(16); b=m.box; b((-.34,.1,.3),(.34,.92,.5),'steel'); b((-.3,.14,.26),(.3,.88,.3),'white'); b((-.36,.92,.24),(.36,.97,.5),'dark')
        b((-.22,.62,.24),(.1,.8,.26),'lcd',glow=6 if s!='off' else 0); b((.17,.67,.235),(.25,.75,.26),{'on':'green','off':'off','none':'red'}[s],glow=15 if s!='off' else 0)
        b((-.12,.22,.245),(.12,.54,.26),'dark'); y=.4 if s!='off' else .24; b((-.07,y,.17),(.07,y+.12,.25),'red'); b((-.05,.97,.34),(.05,1.0,.44),'insul'); m.save(R,'power_box_'+s)
    for on in(0,1):
        m=new(16); b=m.box; c,g=('lamp',15) if on else ('white',0)
        b((-.12,.94,-.12),(.12,1,.12),'dark'); b((-.34,.86,-.2),(.34,.94,.2),'dark'); b((-.2,.86,-.34),(.2,.94,.34),'dark'); b((-.3,.78,-.17),(.3,.86,.17),c,glow=g); b((-.17,.775,-.3),(.17,.86,.3),c,glow=g); m.save(R,'power_lamp_on' if on else 'power_lamp')
        m=new(16); b=m.box; b((-.15,.32,.46),(.15,.72,.5),'white'); b((-.08,.4,.44),(.08,.64,.46),'steel'); y=.52 if on else .4; b((-.07,y,.41),(.07,y+.12,.45),'white'); b((-.03,.665,.45),(.03,.7,.462),'green' if on else 'off',glow=15 if on else 0); m.save(R,'power_switch_on' if on else 'power_switch')
    for on in(0,1):                                      # the small power house: x to the side, 0 0 0 is the middle of the front row, z goes to the back
        m=new(4); b=m.box; b((-2.5,0,-.5),(2.5,.2,2.5),'stone'); b((-2.45,.2,-.42),(.45,2.7,2.42),'brick'); b((-2.45,.2,-.46),(.45,.5,2.46),'slate')
        for i in range(4): b((-2.65+i*.36,2.7+i*.2,-.6),(.65-i*.36,2.9+i*.2,2.6),'slate')
        b((-1.5,.2,-.5),(-.5,2.1,-.42),'dark'); b((-1.42,.25,-.53),(-.58,2.02,-.48),'steel'); b((-1.2,1.35,-.56),(-.8,1.75,-.52),'gold'); b((-.72,1.0,-.57),(-.64,1.2,-.52),'dark'); b((-1.3,2.25,-.54),(-.7,2.45,-.42),'lamp' if on else 'off',glow=15 if on else 0)
        [b((-2.5,1.2+i*.22,.6),(-2.44,1.3+i*.22,1.5),'dark') for i in range(4)]
        b((-1.1,3.4,.9),(-.9,5.2,1.1),'steel'); b((-1.45,4.7,.93),(-.55,4.82,1.07),'oak'); b((-1.07,5.2,.93),(-.93,5.4,1.07),'insul')      # the cable of the poles comes in here
        b((.95,.2,.4),(2.05,1.7,1.7),'dark'); [b((1.05+i*.34,.35,.3),(1.25+i*.34,1.55,1.8),'copper') for i in range(3)]; b((1.4,1.7,.95),(1.6,2.6,1.15),'insul'); b((1.32,2.0,.87),(1.68,2.08,1.23),'insul'); b((1.32,2.3,.87),(1.68,2.38,1.23),'insul')
        for x in(.55,1.5,2.38): b((x,.2,-.44),(x+.08,1.35,-.36),'steel'); b((x,.2,2.36),(x+.08,1.35,2.44),'steel')
        b((2.38,.2,.96),(2.46,1.35,1.04),'steel')
        for y in(.5,.8,1.1): b((.5,y,-.42),(2.44,y+.05,-.38),'steel'); b((.5,y,2.38),(2.44,y+.05,2.42),'steel'); b((2.4,y,-.42),(2.44,y+.05,2.42),'steel')
        b((1.25,.6,-.46),(1.75,1.0,-.42),'gold'); b((1.45,.68,-.48),(1.55,.94,-.45),'dark'); m.save(R,'power_rail_on' if on else 'power_rail')
    one=lambda n,eye,at,fov=30:([(n,(0,0,0),1/16,1)],eye,at,fov)
    pictures_of(R,{'power_pole':([('power_pole',(0,0,0),6/16,1)],(-7,9,-13),(0,4.4,0),50),'power_small':([('power_pole_full',(0,0,0),6/16,1)],(-2.6,7.7,-4.6),(0,6.35,-.6),30),
        'power_box':one('power_box_on',(-.9,1.1,-1.6),(0,.52,.3)),'power_rail':([('power_rail_on',(0,0,0),1/4,1)],(-5.5,5,-9),(0,1.8,.8),44),'power_lamp':one('power_lamp_on',(-.8,.1,-1.4),(0,.87,0)),'power_switch':one('power_switch_on',(-.35,.75,-.5),(0,.52,.45))})
if __name__=='__main__': make('build/train/assets/stalin/')

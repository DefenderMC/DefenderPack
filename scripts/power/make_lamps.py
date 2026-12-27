"""The four modern lamps: ring, long line, pendant and panel, dark and on.
0 0 0 is the middle of the bottom of the block under the ceiling, the ceiling is at 1. The places people click are in Thing.shape."""
import sys,os
from train.build_power import M,pictures_of
def make(R):
    for on in(0,1):
        c,g=('lamp',15) if on else ('white',0); e='_on' if on else ''; new=lambda:M(16,(0,0,0)); side=('north','south','east','west')
        def under(m): m.e[-1]['faces']['down']['texture']='#p_'+c                                     # one box for both colours, so a ring has few parts
        m=new(); b=m.box; r,w,l=.945,.055,.2                                                        # 16 straight parts. Only the turns that every game version can do
        for t in(-45,-22.5,0,22.5,45):
            for k in(-1,1): b((k*r-w,.02,-l),(k*r+w,.17,l),'dark',('east','west','up','down'),rot=('y',t,(0,0,0)),glow=g); under(m)
        for t in(-22.5,0,22.5):
            for k in(-1,1): b((-l,.02,k*r-w),(l,.17,k*r+w),'dark',('north','south','up','down'),rot=('y',t,(0,0,0)),glow=g); under(m)
        for x,z in((r,0),(-r*.5,r*.866),(-r*.5,-r*.866)): b((x-.014,.17,z-.014),(x+.014,1,z+.014),'dark',side)
        b((-.2,.95,-.2),(.2,1,.2),'dark',(*side,'down')); m.save(R,'power_lamp_ring'+e)
        m=new(); b=m.box; b((-1.495,.86,-.09),(1.495,1,.09),'dark',(*side,'down')); b((-1.47,.82,-.06),(1.47,.86,.06),c,(*side,'down'),glow=g); m.save(R,'power_lamp_line'+e)
        m=new(); b=m.box; b((-.17,.02,-.17),(.17,.36,.17),'dark'); b((-.13,0,-.13),(.13,.02,.13),c,(*side,'down'),glow=g); b((-.014,.36,-.014),(.014,.96,.014),'dark',side); b((-.07,.96,-.07),(.07,1,.07),'dark',(*side,'down')); m.save(R,'power_lamp_pendant'+e)
        m=new(); b=m.box; b((-.495,.93,-.495),(.495,1,.495),'white',(*side,'down')); b((-.44,.9,-.44),(.44,.93,.44),c,(*side,'down'),glow=g); m.save(R,'power_lamp_panel'+e)
    one=lambda n,eye,at,fov=30:([(n,(0,0,0),1/16,1)],eye,at,fov)
    pictures_of(R,{'power_lamp_ring':one('power_lamp_ring_on',(-1.6,-2.2,-3.6),(0,.5,0),36),'power_lamp_line':one('power_lamp_line_on',(-2.2,-1.5,-3.2),(0,.9,0),50),'power_lamp_pendant':one('power_lamp_pendant_on',(-1,-.9,-1.9),(0,.5,0),36),'power_lamp_panel':one('power_lamp_panel_on',(-1,-.8,-1.6),(0,.95,0),40)})
if __name__=='__main__': make('build/train/assets/stalin/')

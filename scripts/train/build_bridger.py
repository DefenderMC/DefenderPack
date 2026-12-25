"""The bridge builder: a white and blue crane car. Called by make_train_pack.py.
In blocks: y 0 is the top of the rails, z 0 the edge of the bridge, it looks towards +z. The plugin shows it 6 times its size."""
import json
from PIL import Image
from train.build_power import M,grain,pictures_of
def make(R):
    for n,c in(('blue',(24,92,196)),('window',(60,86,112))): grain(Image.new('RGB',(64,64),c),n,3).save(R+f'textures/item/train_p_{n}.png')
    m=M(16/6,(0,0,0)); D=-.6
    def b(p,q,c,glow=0): m.box((p[0],p[1]+D,-q[2]),(q[0],q[1]+D,-p[2]),c,glow=glow)
    b((-1.5,.95,.2),(1.5,1.3,8.95),'dark'); [b((x,.6,z),(x+.24,1.12,z+.8),'steel') for x in(-1.0,.76) for z in(.5,1.7,6.6,7.8)]
    b((-1.45,1.3,5.7),(1.45,3.9,8.9),'white'); b((-1.48,1.75,5.68),(1.48,2.2,8.92),'blue'); b((-1.2,2.55,5.64),(1.2,3.5,5.7),'window'); [b((x,2.55,6.1),(x+.05,3.5,8.3),'window') for x in(-1.49,1.44)]; b((-1.55,3.9,5.6),(1.55,4.05,8.98),'blue')
    for i in range(3):                                # the chests with the blocks
        for x in(-1.05,.1): a=2.45+i*1.05; b((x,1.3,a),(x+.95,2.2,a+.92),'oak'); b((x-.02,1.86,a-.02),(x+.97,1.93,a+.94),'dark'); b((x-.05,1.74,a+.36) if x<0 else (x+.95,1.74,a+.36),(x,2.06,a+.55) if x<0 else (x+1.0,2.06,a+.55),'steel')
    for x in(-1.35,1.05): b((x,1.3,1),(x+.3,5.1,1.35),'gold'); b((x,1.3,2),(x+.3,5.1,2.3),'gold')
    for x in(-1.25,1.0): b((x,4.85,-6),(x+.25,5.1,8.4),'gold'); b((x,5.55,-5.4),(x+.25,5.75,8),'gold'); [b((x+.03,5.1,-5.4+i*1.3),(x+.2,5.55,-5.24+i*1.3),'dark') for i in range(11)]
    for z in(-5.9,-3.2,.9,4.4,8): b((-1.25,4.88,z),(1.25,5.07,z+.25),'gold')
    b((-1.1,4.3,7.2),(1.1,5.5,8.6),'dark')            # the weight at the back
    b((-2.6,3.5,-5.9),(2.6,4.2,-4.4),'blue'); b((-2.64,3.75,-5.94),(2.64,3.95,-4.36),'white'); [b((x-.3,3.05,-5.55),(x+.3,3.5,-4.8),'dark') for x in(-2,-1,0,1,2)]; [b((x,4.2,-5.4),(x+.2,4.9,-4.9),'steel') for x in(-1.2,1.0)]
    [b((x,4.5,-6.1),(x+.35,4.8,-5.95),'lamp',15) for x in(-1.2,.85)]
    m.save(R,'bridger'); pictures_of(R,{'bridger':([('bridger',(0,0,0),6/16,1)],(-15,9,17),(0,1.2,-1.5),46)})

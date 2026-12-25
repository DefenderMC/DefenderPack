"""The train going past somebody who stands beside the track. The nose is there after exactly 1.2 seconds, the plugin starts the sound that much earlier."""
import subprocess,os
import numpy as np
from scipy.io import wavfile
from train.make_train_sounds import R,O,T,noise,osc,env,norm
NOSE=1.2
def whoosh(v,body,tail):
    s=NOSE+body+tail; t=T(s); n=len(t); u=t-NOSE
    near=np.where(u<0,np.exp(u*4.2),np.where(u<body,1,np.exp(-(u-body)*3.2/tail)))              # comes, stays while the cars go by, leaves
    hit=np.exp(-np.abs(u)*9)*(u>-.25)                                                              # the air the nose pushes away
    gaps=sum(np.exp(-((u-body*k)/.07)**2) for k in(1/3,2/3)); end=np.exp(-((u-body)/.09)**2)       # between the cars, and the pull behind the last one
    pitch=1.06-.14/(1+np.exp(-u*7))
    x=(.75*noise(n,150,1500)*near+.6*noise(n,1500,8000)*near**1.8+.55*noise(n,35,130)*near**.7)*(1+.45*gaps)
    x+=.9*hit*noise(n,90,2600)+.5*end*noise(n,100,1500)+(.2*osc(430*pitch*v)+.1*osc(860*pitch*v))*near
    for k in range(int(body*v*30/9)):                                                             # wheels over the rail joints
        i=int((NOSE+k*9/(30*v))*R); q=T(.09); c=np.sin(2*np.pi*95*q)*np.exp(-q*50)*.5; m=min(len(c),n-i); x[i:i+m]+=c[:m] if m>0 else 0
    return norm(np.tanh(.9*x)*env(n,.15,.3),.9)
A={'31_whoosh_fast':lambda:whoosh(1,2.1,2.4),'32_whoosh_medium':lambda:whoosh(.55,2.9,.9)}
if __name__=='__main__':
    for n,f in A.items():
        x=f(); w=O+n+'.wav'; wavfile.write(w,R,(x*32767).astype(np.int16)); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-b:a','160k',O+n+'.mp3'],check=True); os.remove(w)
        k=int(.1*R); e=[round(float(np.sqrt((x[i:i+k]**2).mean())),2) for i in range(0,len(x)-k,k*3)]; print(n,round(len(x)/R,1),'s, loudness every 0.3 s:',e)

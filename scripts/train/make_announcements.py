"""The announcements inside the train: a soft ding-dong and a voice, made on this PC with ffmpeg's flite (CMU, free to use, also in a pack).
Station names are chosen by players, so they are only shown as text."""
import subprocess,os
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from scipy.io import wavfile
from train.make_train_sounds import R,O,bell,mixat,room,norm
def voice(text):
    w=O+'_voice.wav'; subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i',f"flite=voice=slt:text='{text}'",'-af','atempo=0.92','-ar',str(R),'-ac','1',w],check=True)
    r,x=wavfile.read(w); os.remove(w); x=x.astype(float)/32768; k=np.flatnonzero(np.abs(x)>.01); x=x[max(0,k[0]-800):k[-1]+3000]
    x=sosfilt(butter(2,[220,6500],'band',fs=R,output='sos'),x); return norm(np.tanh(1.6*norm(x,.8)),.7)      # like out of a loudspeaker
def ding(): return norm(mixat([(0,bell(659.3,1.6)),(.45,bell(523.3,1.8))],2.2),.35)
def say(text,at=1.35,chime=True):
    v=voice(text); s=at+len(v)/R+.5; return norm(room(mixat(([(0,ding())] if chime else [])+[(at,v)],s),.5,.12),.6)
A={'25_say_next':lambda:say('Next stop.'),'26_say_left':lambda:say('Arriving. Doors open on the left.'),'27_say_right':lambda:say('Arriving. Doors open on the right.'),'28_say_both':lambda:say('Arriving. Doors open on both sides.'),
   '29_say_closing':lambda:say('Doors closing.',1.15,False),'30_say_last':lambda:say('Last stop. Everybody out, please.')}      # the closing beeps of the doors come first
if __name__=='__main__':
    for n,f in A.items():
        x=f(); w=O+n+'.wav'; wavfile.write(w,R,(x*32767).astype(np.int16)); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-b:a','160k',O+n+'.mp3'],check=True); os.remove(w); print(n,round(len(x)/R,2),'s')

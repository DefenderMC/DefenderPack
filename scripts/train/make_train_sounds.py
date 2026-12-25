"""All sounds of the train and the power station, made from nothing with maths (no recordings). Not all of them are used in the pack."""
import numpy as np, subprocess, os
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
R=48000; O='build/sounds/'; os.makedirs(O,exist_ok=True); rng=np.random.default_rng(5)
T=lambda s:np.arange(int(s*R))/R
def noise(n,lo,hi): return (lambda x:x/np.abs(x).max())(sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),rng.standard_normal(n)))
osc=lambda f:np.sin(2*np.pi*np.cumsum(f)/R)
def env(n,a,r): e=np.ones(n); a,r=int(a*R),int(r*R); e[:a]*=np.linspace(0,1,a); e[n-r:]*=np.linspace(1,0,r); return e
def norm(x,p=.8): return x/np.abs(x).max()*p
def room(x,s=1.2,mix=.25):
    n=int(s*R); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/R*5/s); ir=sosfilt(butter(1,3500,fs=R,output='sos'),ir); ir/=np.sqrt((ir**2).sum())
    w=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n),len(x)+n); return np.r_[x,np.zeros(n)]+mix*w
def bell(f,s,a=1): t=T(s); return a*sum(k*np.sin(2*np.pi*f*h*t)*np.exp(-t*d) for h,k,d in((1,1,2.6),(2,.45,4),(3,.2,6),(4.2,.1,9)))*np.minimum(1,t*400)
def mixat(parts,s):
    o=np.zeros(int(s*R))
    for at,x in parts: i=int(at*R); n=min(len(x),len(o)-i); o[i:i+n]+=x[:n]
    return o
def chime(k=1):
    q={1:((0,659.3),(.55,523.3)),2:((0,523.3),(.28,659.3),(.56,784),(.84,1046.5)),3:((0,784),(.3,659.3),(.6,784),(1.0,523.3))}[k]
    return norm(room(mixat([(a,bell(f,2.2)) for a,f in q],3.2)),.75)
def horn(s=1.8):
    n=int(s*R); t=T(s); x=0
    for f in(311.1,370,466.2):                       # three air pipes, a little out of tune
        w=f*(1+.004*np.sin(2*np.pi*5.1*t+f)-.03*np.exp(-t*18)); x=x+sum(osc(w*h)/h**.9 for h in range(1,9))
    return norm(room(np.tanh(.45*(x+.6*noise(n,800,5000)))*env(n,.04,.22),1.6,.3),.9)
def motor(v):
    """v = speed from 0 to 1 for every sample: motor whine, wheels, rail joints and wind."""
    n=len(v); w=osc(90+v*620)*.5+osc(180+v*1240)*.25+osc(45+v*300)*.4
    x=.33*w*(.35+.65*np.minimum(1,v*6))*(1-.45*v)+.5*noise(n,30,160)*v**.8+.55*noise(n,250,1800)*v**1.8+.35*noise(n,1800,7000)*v**2.6
    pos=np.cumsum(v*30/R); hit=np.flatnonzero(np.diff(np.floor(pos/9))>0); t=T(.09); ck=(np.sin(2*np.pi*95*t)*np.exp(-t*50)+.35*noise(len(t),700,3000)*np.exp(-t*90))
    for h in hit:
        for d,a in((0,.55),(.075+.05*(1-v[h]),.4)):
            i=h+int(d*R); k=min(len(ck),n-i)
            if k>0: x[i:i+k]+=a*(.4+.4*v[h])*ck[:k]
    return x
def loop(v,s=4):                                      # joins its own end, so it can repeat for ever
    f=int(.5*R); x=motor(np.full(int(s*R)+f,v)); q=np.linspace(0,np.pi/2,f); x[:f]=x[:f]*np.sin(q)+x[-f:]*np.cos(q); return x[:-f]
def startup(): t=T(3); n=len(t); return norm((osc(40+110*(t/3)**2)+.5*osc(80+220*(t/3)**2)+.25*osc(400+900*(t/3)**1.5)+.25*noise(n,60,400))*env(n,.4,.5)+mixat([(.1,bell(1200,.5,.4)),(.3,bell(1600,.5,.4))],3),.6)
def shutdown(): return norm(startup()[::-1]*env(3*R,.05,.8),.5)
def hiss(s=1.1): t=T(s); return norm(noise(len(t),1500,9000)*np.exp(-t*3.2)*np.minimum(1,t*60),.55)
def brake(s=3.5): t=T(s); k=t/s; n=len(t); return norm((.35*osc(2300-500*k+15*np.sin(2*np.pi*7*t))*(k**2)+.25*osc(3150-700*k)*(k**3)+.6*noise(n,400,3000)*(1-.6*k))*env(n,.25,.25),.6)
def emergency(): t=T(2.5); k=t/2.5; n=len(t); return norm((.55*osc(2700-900*k+40*np.sin(2*np.pi*11*t))+.35*osc(3600-1300*k)+.8*noise(n,500,6000))*env(n,.03,.3),.8)
def doors(o=True):
    b=[(i*.2,osc(np.full(int(.11*R),1250 if o else 980))*env(int(.11*R),.005,.02)*.4) for i in range(3 if o else 5)]; a=.7 if o else 1.1; n=int(.9*R)
    return norm(mixat(b+[(a,hiss(.6)*.6),(a+.1,noise(n,150,1100)*env(n,.15,.2)*.45),(a+.95,np.sin(2*np.pi*70*T(.2))*np.exp(-T(.2)*28)*.9)],a+1.3),.6)
def passby(s=5):
    t=T(s)-s/2; dist=np.sqrt((30*t)**2+16); a=4/dist; dop=1/(1+30*(30*t/dist)/343); n=len(t)
    x=.7*noise(n,200,1600)*a+.6*noise(n,1600,8000)*a**1.8+.5*noise(n,35,140)*a**.7+.3*osc(640*dop)*a+.2*osc(1280*dop)*a
    return norm(x*env(n,.3,.4),.9)
def warning(): b=lambda f:np.sign(osc(np.full(int(.12*R),f)))*env(int(.12*R),.004,.01)*.25; return norm(sosfilt(butter(2,4000,fs=R,output='sos'),mixat([(i*.16,b(1500 if i%2 else 1100)) for i in range(6)],1.1)),.45)
def bump(): t=T(.5); return norm(np.sin(2*np.pi*(55+60*np.exp(-t*30))*t)*np.exp(-t*11)+.4*noise(len(t),200,2000)*np.exp(-t*30),.8)
def fuel(): t=T(.9); return norm(mixat([(0,bump()*.5),(.12,noise(len(T(.6)),300,2500)*np.exp(-T(.6)*6)*.6),(.35,bell(880,.5,.4))],.9),.6)
def gen(v):              # diesel-like thump, 50 Hz hum and fan, v = 0 to 1 for every sample
    n=len(v); ph=np.cumsum(2+4*v)/R; th=np.exp(-(ph%1)*7)*np.sin(2*np.pi*(ph%1)*7)
    return .7*th*np.minimum(1,v*4)+v*(.3*osc(np.full(n,50.))+.3*osc(np.full(n,100.))+.12*osc(np.full(n,200.)))+.25*v*noise(n,200,1800)
def gen_start(): t=T(6); return norm(room(gen(np.clip((t-1.2)/3.8,0,1))*env(len(t),.02,.6)+mixat([(i*.35,bump()*.4) for i in range(3)]+[(.9,hiss(1.4)*.4)],6),1.5,.3),.75)
def water():             # splash of 4 paddles in 4 seconds, over running water
    n=4*R; f=R//2; t=np.arange(n+f)/R; x=.35*noise(n+f,300,2500)+.25*noise(n+f,80,400); x*=.6+.4*np.maximum(0,np.sin(2*np.pi*t-1))**2; x+=.12*osc(150+25*np.sin(2*np.pi*.5*t))*np.maximum(0,np.sin(2*np.pi*.5*t))**6
    q=np.linspace(0,np.pi/2,f); x[:f]=x[:f]*np.sin(q)+x[-f:]*np.cos(q); return norm(x[:n],.5)
def fire():
    n=4*R; f=R//2; m=n+f; g=(rng.random(m)<.00025)*rng.standard_normal(m); x=.5*noise(m,40,260)+.12*noise(m,300,1500)+1.2*np.convolve(g,np.exp(-np.arange(500)/70),'same')
    q=np.linspace(0,np.pi/2,f); x[:f]=x[:f]*np.sin(q)+x[-f:]*np.cos(q); return norm(x[:n],.55)
def gen_loop():          # 3 seconds = whole turns of everything, the noise is faded over its own end
    n=3*R; f=R//2; t=np.arange(n+f)/R; x=gen(np.ones(n+f)); q=np.linspace(0,1,f); x[:f]=x[:f]*q+x[-f:]*(1-q); return norm(x[:n],.5)
def spark(): t=T(.7); g=(rng.random(len(t))<.004*np.exp(-t*4)*8).astype(float); return norm(np.convolve(g*rng.standard_normal(len(t)),np.exp(-np.arange(400)/60),'same')+.5*noise(len(t),2500,9000)*np.exp(-t*14),.6)
def power_out(): t=T(2); return norm(osc(500*np.exp(-t*1.6)+40)*env(len(t),.01,.6)+.5*osc(1000*np.exp(-t*1.6)+80)*env(len(t),.01,.6)+mixat([(0,bump())],2)*.8,.6)
def ride():
    """One whole trip: start, doors, horn, speeding up, next stop, braking, ding-dong."""
    s=47; v=np.interp(T(s),[0,8.5,18.5,30,36,39.5,s],[0,0,1,1,.35,0,0]); x=.8*motor(v)*np.minimum(1,v*25)+0
    hum=.05*(osc(np.full(len(x),92.))+.5*osc(np.full(len(x),184.)))*env(len(x),3,2); x+=hum
    add=[(0,startup()*.8),(3.2,doors(False)*.8),(6.2,horn()*.75),(24,chime(2)*.5),(32,brake(6)*.45),(39.3,hiss()*.8),(40.3,chime(1)*.8),(42.3,doors(True)*.8)]
    return norm(np.tanh(1.1*(x+mixat(add,s)))*env(len(x),.05,1),.85)
A={'01_startup':startup,'02_shutdown':shutdown,'03_run_slow':lambda:norm(loop(.2),.4),'04_run_medium':lambda:norm(loop(.55),.6),'05_run_fast':lambda:norm(loop(1.),.8),'06_horn':horn,'07_brake':brake,'08_emergency_brake':emergency,'09_air_hiss':hiss,'10_doors_open':doors,'11_doors_close':lambda:doors(False),'12_station_chime_1':chime,'13_station_chime_2':lambda:chime(2),'14_station_chime_3':lambda:chime(3),'15_pass_by':passby,'16_warning_beep':warning,'17_mob_bump':bump,'18_add_fuel':fuel,'19_generator_start':gen_start,'20_generator_running':gen_loop,'21_wire_spark':spark,'22_power_out':power_out,'23_water_wheel':water,'24_boiler_fire':fire,'WHOLE_RIDE':ride}
if __name__=='__main__':
    import sys; tot=0
    for n,f in A.items():
        if sys.argv[1:] and n[:2] not in sys.argv[1:]: continue
        x=f(); assert np.isfinite(x).all() and np.abs(x).max()<=1; w=O+n+'.wav'; wavfile.write(w,R,(x*32767).astype(np.int16))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-b:a','160k',O+n+'.mp3'],check=True)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-c:a','libvorbis','-q:a','3',O+n+'.ogg'],check=True); k=os.path.getsize(O+n+'.ogg'); tot+=k*(n!='WHOLE_RIDE'); os.remove(w); os.remove(O+n+'.ogg')
        jump=abs(x[0]-x[-1]); print(f'{n:22}{len(x)/R:5.1f}s peak {np.abs(x).max():.2f} rms {np.sqrt((x**2).mean()):.3f} join {jump:.3f} ogg {k//1024}KB')
    print('pack total',tot//1024,'KB')

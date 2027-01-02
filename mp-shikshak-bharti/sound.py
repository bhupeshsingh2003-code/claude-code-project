"""Speech with the cuts applied + quiet sound effects made in code. python sound.py RAW_CLIP OUT.wav"""
import json,sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt
R=48000;raw,out=sys.argv[1:3];D=json.load(open('data.json'));EV=json.load(open('events.json'));N=D['n']*1600
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',raw,'-af','adeclip,highpass=f=70','-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
v=np.zeros((N,2));k=int(.007*R);r=.5-.5*np.cos(np.linspace(0,np.pi,k))[:,None]
for s,e,o in D['seg']:
    x=a[s*1600:e*1600].astype(float).copy();x[:k]*=r;x[-k:]*=r[::-1];v[o*1600:o*1600+len(x)]+=x
rng=np.random.default_rng(7);t=lambda d:np.arange(int(d*R))/R
bp=lambda x,l,h:sosfilt(butter(2,[l,h],'band',fs=R,output='sos'),x)
def whoosh():
    q=t(.42);n=rng.normal(0,1,len(q));e=np.sin(np.pi*(q/.42)**.7)**2;return (bp(n,350,1400)*(1-q/.42)+bp(n,900,4200)*(q/.42))*e*.55
def pop():q=t(.11);return np.sin(2*np.pi*(310*q+520*q*q*4))*np.exp(-q*38)*np.minimum(1,q*900)*.8
def tick():q=t(.03);return bp(rng.normal(0,1,len(q)),2200,6500)*np.exp(-q*190)*.55
def ding():q=t(1.0);return sum(g*np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,g,d in((1318.5,.42,5),(1975.5,.25,6.5),(2637,.12,9)))*np.minimum(1,q*500)
def flip():q=t(.13);return bp(rng.normal(0,1,len(q)),1200,7000)*np.sin(np.pi*q/.13)**1.5*.6
def pen():q=t(.45);return bp(rng.normal(0,1,len(q)),2500,6500)*(np.sin(np.pi*q/.45)**.6)*(.6+.4*np.sin(2*np.pi*9*q))*.22
def boom():q=t(.5);return np.sin(2*np.pi*(52*q+9*(1-np.exp(-q*22))))*np.exp(-q*8)*np.minimum(1,q*300)*1.0
def stamp():q=t(.3);return np.sin(2*np.pi*(90*q+5*(1-np.exp(-q*40))))*np.exp(-q*17)*1.1+bp(rng.normal(0,1,len(q)),300,2600)*np.exp(-q*48)*.9
fx=np.zeros(N+R*2);G=dict(whoosh=.12,pop=.13,tick=.07,ding=.1,flip=.15,pen=.15,boom=.22,stamp=.25)
for e in EV:
    s=globals()[e['k']]();i=max(0,int((e['t']-(.16 if e['k']=='whoosh' else 0))*R));fx[i:i+len(s)]+=s[:len(fx)-i]*G[e['k']]*e['v']
env=np.ones(N);m=v+fx[:N,None];f=int(.35*R);m[-f:]*=np.linspace(1,0,f)[:,None]
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9);print('speech rms',round(db(v),1),'dB, effects peak',round(20*np.log10(abs(fx).max()),1),'dB')
def enc(af):return subprocess.run(['ffmpeg','-hide_banner','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-af',af,'-ar',str(R),out],input=m.astype(np.float32).tobytes(),capture_output=True,check=True).stderr.decode()
j=enc('loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json');j=json.loads(j[j.rindex('{'):j.rindex('}')+1])
enc(f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
print('in',j['input_i'],'LUFS -> -14')

import numpy as np,subprocess,soundfile as sf; from scipy.signal import butter,sosfilt,fftconvolve; from plan import *
SR=48000; raw=subprocess.run(['ffmpeg','-v','error','-i','in.mp4','-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float); n=int(DUR*SR); f=int(.012*SR); parts=[]
for a,b in SEG:
    p=x[int(a*SR):int(b*SR)].copy(); r=np.linspace(0,1,f)[:,None]; p[:f]*=r; p[-f:]*=r[::-1]; parts.append(p)
v=np.concatenate(parts); v=np.pad(v,((0,max(0,n-len(v))),(0,0)))[:n]
v=sosfilt(butter(2,80,'hp',fs=SR,output='sos'),v,axis=0)
rng=np.random.default_rng(1); m=np.zeros(n+SR*4); fx=np.zeros(n+SR*4)
def add(b,t,y): i=int(t*SR); y=y[:max(0,len(b)-i)]; b[i:i+len(y)]+=y
hz=lambda k:440*2**((k-69)/12)
def pluck(k,d=1.6,a=1): t=np.arange(int(d*SR))/SR; w=hz(k)*2*np.pi; return a*(np.sin(w*t)+.35*np.sin(2*w*t)*np.exp(-5*t)+.12*np.sin(4*w*t)*np.exp(-11*t))*np.exp(-3.2*t)*np.minimum(t/.004,1)
def pad(ks,d,a): t=np.arange(int(d*SR))/SR; e=np.minimum(t/.5,1)*np.minimum((d-t)/.5,1); return a*e*sum(np.sin(2*np.pi*hz(k)*t*c+p)+.25*np.sin(4*np.pi*hz(k)*t*c) for k in ks for c,p in((1,0),(1.003,1.3),(.997,2.1)))
bt=60/96; bar=4*bt; CH=[[47,54,59,62,66],[43,55,59,62,67],[50,57,62,66,69],[45,57,61,64,69]]   # Bm G D A
for i in range(int(DUR/bar)+1):
    c=CH[i%4]; t=i*bar; add(m,t,pad(c[1:],bar+.5,.028)); add(m,t,pad([c[0]-12+12],bar+.3,.05))
    for j,q in enumerate([2,3,4,3,2,4,3,4]): add(m,t+j*bt/2,pluck(c[q]+12,1.4,.15*(1 if j%2==0 else .7)))
    if i>=1:
        for j in range(4):
            tt=np.arange(int(.22*SR))/SR
            if j%2==0: add(m,t+j*bt,.42*np.sin(2*np.pi*(48*tt+9*(1-np.exp(-tt*28))))*np.exp(-15*tt))
            else: add(m,t+j*bt,.12*sosfilt(butter(2,[1200,5200],'bp',fs=SR,output='sos'),rng.normal(0,1,len(tt)))*np.exp(-24*tt))
        for j in range(8): tt=np.arange(int(.05*SR))/SR; add(m,t+j*bt/2,.035*sosfilt(butter(2,7000,'hp',fs=SR,output='sos'),rng.normal(0,1,len(tt)))*np.exp(-70*tt))
ir=rng.normal(0,1,int(1.6*SR))*np.exp(-np.arange(int(1.6*SR))/SR*4.2); ir/=np.sqrt((ir**2).sum()); m=m+.28*fftconvolve(m,ir)[:len(m)]
def whoosh(d,a): 
    t=np.arange(int(d*SR))/SR; w=rng.normal(0,1,len(t)); e=np.sin(np.pi*np.clip(t/d,0,1))**2; lo=sosfilt(butter(2,[300,1400],'bp',fs=SR,output='sos'),w); hi=sosfilt(butter(2,[1400,5000],'bp',fs=SR,output='sos'),w); k=t/d; return a*e*(lo*(1-k)+hi*k)
def pop(a): t=np.arange(int(.09*SR))/SR; return a*np.sin(2*np.pi*(420*t+14*(1-np.exp(-t*60))))*np.exp(-48*t)
for a,b,t1,t2 in C:
    if t2 in HERO: add(fx,s2o(b or a),pop(.10))
for t in (3.42,11.14,20.94,26.90,35.75,45.34,53.28,61.87,69.00): add(fx,max(0,s2o(t)-.14),whoosh(.32,.09))
for t in (29.06,38.14,42.66): 
    tt=np.arange(int(1.2*SR))/SR; add(fx,s2o(t),.045*sum(np.sin(2*np.pi*q*tt) for q in(1174.7,1480,2349.3))*np.exp(-4.5*tt))
add(fx,.1,pop(.14))
m,fx=m[:n],fx[:n]
env=np.sqrt(np.convolve((v.mean(1))**2,np.ones(4800)/4800,'same')); act=np.convolve((env>.02).astype(float),np.ones(9600)/9600,'same')
rms=lambda y:np.sqrt(np.mean(y**2)); vr=np.sqrt(np.mean(v.mean(1)[env>.02]**2))
m*=vr*10**(-19/20)/rms(m)*(1.7-.7*act); fo=np.ones(n); k=int(.9*SR); fo[-k:]=np.linspace(1,0,k)**1.5; fi=np.minimum(np.arange(n)/(.15*SR),1); m*=fo*fi
fx*=vr/.16
sf.write('mix_music.wav',(v+(m+fx)[:,None])*.6,SR,subtype='FLOAT'); sf.write('mix_nomusic.wav',(v+fx[:,None])*.6,SR,subtype='FLOAT')

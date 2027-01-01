"""Original piano-and-strings score, soft transitions and sir's speech lines, mixed to one WAV.
  --no-music             keep only the speech and the transitions
  --song FILE            use your own song file in place of the score; it drops under every speech line
  --song-start SECONDS   where in the song to begin (default 0)"""
import argparse,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
ap=argparse.ArgumentParser(); ap.add_argument("--no-music",action="store_true"); ap.add_argument("--song"); ap.add_argument("--song-start",type=float,default=0)
A=ap.parse_args(); NM=A.no_music; ev=json.load(open('events.json')); SR=48000; D=ev['dur']; N=int(D*SR); rng=np.random.default_rng(11)
mus=np.zeros((N,2)); fx=np.zeros((N,2)); vo=np.zeros(N)
def add(b,x,t,g=1,p=0):
    i=int(t*SR)
    if 0<=i<N: x=x[:N-i]; b[i:i+len(x),0]+=x*g*np.sqrt(1-p); b[i:i+len(x),1]+=x*g*np.sqrt(1+p)
filt=lambda x,f,k,o=2: sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
mf=lambda m:440*2**((m-69)/12)
def piano(m,d=3.2,v=1):
    n=int(SR*d); t=np.arange(n)/SR; f=mf(m); y=np.zeros(n)
    for k,a in enumerate([1,.55,.3,.17,.1,.06,.03],1):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk<9000: y+=a*v**(k*.35)*np.sin(2*np.pi*fk*t+k)*np.exp(-t*(.9+.45*k)*(f/262)**.35)
    h=filt(rng.normal(0,1,int(.03*SR)),[300,2600],'band')*np.exp(-np.arange(int(.03*SR))/SR*160); y[:len(h)]+=h*.12
    y*=np.minimum(1,np.arange(n)/SR/.004)*np.minimum(1,(d-t)/.3); return y*.5
def strings(ms,d):
    n=int(SR*d); t=np.arange(n)/SR; y=np.zeros(n)
    for m in ms:
        for dt in(-.06,.05):
            f=mf(m+dt); vib=.0025*np.sin(2*np.pi*5.1*t+m)
            ph=2*np.pi*f*(t+np.cumsum(vib)/SR)
            for k in range(1,7): y+=np.sin(k*ph)/k**1.6
    y=filt(y,2200,'low'); e=np.minimum(1,t/1.1)*np.minimum(1,(d-t)/1.1); return y*e/len(ms)/5
# A minor to C major; one chord = 3.6 s (4 beats of .9 s)
ch=[(45,[60,64,69]),(41,[60,65,69]),(48,[60,64,67]),(43,[59,62,67])]
mel=[[76,None,74,72],[72,None,69,None],[67,None,72,74],[74,None,71,None],[76,None,79,76],[77,None,76,72],[74,None,72,None],[71,None,74,None]]
B=.9
for i in range(int(D/3.6)+1):
    t=i*3.6; root,tri=ch[i%4]; big=ev['big'][0]<=t<ev['big'][1]; mid=t>=ev['cuts'][0]
    add(mus,strings([root,root+12]+tri,4.6),t-.3 if t>.3 else 0,(.34 if big else .22 if mid else .14))
    arp=[root,tri[0],tri[1],tri[2],tri[1]+12 if big else tri[1],tri[2],tri[1],tri[0]]
    for k,m in enumerate(arp): add(mus,piano(m,2.6,.8),t+k*B/2,(.20 if mid else .15)*(1.15 if k==0 else 1),-.25)
    if mid:
        for k,m in enumerate(mel[i%8]):
            if m: add(mus,piano(m,3.2,1),t+k*B,.34 if big else .26,.25); big and add(mus,piano(m-12,3,.8),t+k*B,.14,.1)
    if big:
        for k in(0,2):
            n=int(SR*.6); q=np.arange(n)/SR; add(mus,np.sin(2*np.pi*np.cumsum(46+50*np.exp(-q*30))/SR)*np.exp(-q*7),t+k*B,.34)
def whoosh(d=.7):
    n=int(SR*d); q=np.arange(n)/SR; return filt(rng.normal(0,1,n),[250,1800],'band')*np.sin(np.pi*q/d)**2
def boom():
    n=int(SR*2.2); q=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(38+42*np.exp(-q*14))/SR)*np.exp(-q*2.2)
for t in ev['cuts']: add(fx,whoosh(),t-.35,.014)
for t in ev['boom']: add(fx,boom(),t,.07)
ir=rng.normal(0,1,(int(SR*2.4),2))*np.exp(-np.arange(int(SR*2.4))/SR*2.6)[:,None]; ir/=np.sqrt((ir**2).sum(0))
mus+=.3*np.stack([fftconvolve(mus[:,c],ir[:,c])[:N] for c in(0,1)],1)
if A.song:
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(A.song_start),'-i',A.song,'-t',str(D),'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    g=np.frombuffer(raw,'<f4').reshape(-1,2).astype(float)[:N]; mus=np.zeros((N,2)); mus[:len(g)]=g*.17/np.sqrt((g**2).mean())
    k=int(.8*SR); mus[:k]*=np.linspace(0,1,k)[:,None]
LOW=.34 if A.song else .46
duck=np.ones(N)
for f,src0,a,b,off in ev['voice']:
    x,sr=sf.read(f'voice/{f}.wav',dtype='float64'); x=x.mean(1) if x.ndim>1 else x
    x=x[int((a-src0)*sr):int((b-src0)*sr)]; x=resample_poly(x,160,147) if sr==44100 else x
    x=filt(x,100,'high'); k=int(.05*SR); x[:k]*=np.linspace(0,1,k); k=int(.18*SR); x[-k:]*=np.linspace(1,0,k)
    x*=.13/np.sqrt((x[np.abs(x)>.02]**2).mean()); i=int((a+off)*SR); j0=max(0,-i); i=max(0,i); x=x[j0:]; vo[i:i+len(x)]+=x[:N-i]
    lo,hi=max(0,i-int(.3*SR)),i+len(x)+int(.25*SR)
    level=np.sqrt((mus[lo:hi]**2).mean())+1e-9  # loud parts of the song are lowered further, so speech always leads
    duck[lo:hi]=min(LOW,.13*10**(-11/20)/level)
k=int(.35*SR); duck=fftconvolve(np.pad(duck,k,mode='edge'),np.ones(k)/k,'same')[k:-k][:N]
w=fftconvolve(vo,ir[:,0])[:N]*.06
# light echo on every speech line: three soft repeats, each darker and quieter, moving left and right
echo=np.zeros((N,2)); e=vo
for n in range(1,4):
    e=filt(e,[220,3400-600*n],'band'); d=int(.29*n*SR); g=.30*.55**(n-1); p=.45*(-1)**n
    echo[d:,0]+=e[:N-d]*g*np.sqrt(1-p); echo[d:,1]+=e[:N-d]*g*np.sqrt(1+p)
out=(0 if NM else mus*duck[:,None]*1.0)+fx*(.8 if NM else 1)+(vo+w)[:,None]+echo
k=int(2.6*SR); out[-k:]*=np.linspace(1,0,k)[:,None]; out=np.tanh(out*1.1)/1.1; out*=.89/np.abs(out).max()
sf.write('nomusic.wav' if NM else 'song.wav' if A.song else 'mix.wav',out,SR); print('ok',D,[round(float(20*np.log10(np.sqrt((out[int(a*SR):int((a+6)*SR)]**2).mean())+1e-9)),1) for a in range(0,int(D)-5,6)])

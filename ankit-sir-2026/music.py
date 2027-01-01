"""Original background music, pen/stamp sounds and the speech line, mixed to one WAV.
Run with --no-music to keep only the speech and sound effects."""
import sys
NOMUSIC="--no-music" in sys.argv
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; B=0.6; T=45.6+0.4; N=int(T*SR); rng=np.random.default_rng(7)
mus=np.zeros((N,2)); fx=np.zeros((N,2))
def add(buf,x,t,g=1,pan=0):
    i=int(t*SR)
    if i>=N or i<0: return
    x=x[:N-i]; buf[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414; buf[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
def filt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def mf(m): return 440*2**((m-69)/12)
def pluck(m,d=1.6,br=.5):
    f=mf(m); n=int(SR*d); p=int(round(SR/f)); b=rng.uniform(-1,1,p); b=filt(b,min(9000,f*9),'low',1)
    y=np.zeros(n); y[:p]=b; dec=.996 if m<72 else .993
    k=p
    while k<n:
        e=min(k+p,n); prev=y[k-p:e-p]; pv=np.concatenate(([y[k-p-1] if k-p-1>=0 else 0],prev[:-1])) if len(prev) else prev
        y[k:e]=dec*(br*prev+(1-br)*pv); k=e
    return y*np.exp(-np.arange(n)/SR*1.6)/ (np.abs(y).max()+1e-9)
def pad(ms,d):
    n=int(SR*d); t=np.arange(n)/SR; y=np.zeros(n)
    for m in ms:
        for dt in(-.07,.0,.06):
            f=mf(m+dt); y+=np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t)
    a=int(.35*SR); env=np.ones(n); env[:a]=np.linspace(0,1,a); env[-a:]=np.linspace(1,0,a)
    return y*env/len(ms)/4
def dha(f0=150,f1=62,d=.34):
    n=int(SR*d); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*38); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*11)
def na(f=430,d=.12):
    n=int(SR*d); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*42)*.6+filt(rng.normal(0,1,n),[1800,6000],'band')*np.exp(-t*90)*.5
def shk(d=.06):
    n=int(SR*d); return filt(rng.normal(0,1,n),7000,'high')*np.exp(-np.arange(n)/SR*70)
# harmony: D major, original progression, one chord = 4 beats
ch=[(50,[62,66,69]),(47,[62,66,71]),(43,[59,62,67]),(45,[61,64,69])]
mel=[74,None,78,81,None,78,76,74, 71,None,74,78,None,76,74,71, 67,None,71,74,76,None,74,71, 69,None,73,76,81,None,78,76]
beats=int(45.6/B)
for b in range(beats):
    t=b*B; bar=(b//4)%4; root,tri=ch[bar]
    talk=14.4<=t<21.0; intro=t<3.6; ans=35.4<=t<37.8; end=t>=40.2; full=not(talk or intro or ans)
    if b%4==0: add(mus,pad(tri+[root],4*B+.35),t,.34 if intro else .20 if talk or ans else .13)
    for h in range(2):
        tt=t+h*B/2; idx=(b*2+h)%32
        if not talk or h==0:
            a=(tri+[tri[0]+12])[(b*2+h)%4]; add(mus,pluck(a),tt,.30 if intro else .12 if talk or ans else .15,-.35)
        m=mel[idx]
        if m and full: add(mus,pluck(m,1.3),tt,.19 if end else .16,.3)
    if full:
        if b%4 in(0,): add(mus,dha(),t,.62)
        if b%4==2: add(mus,dha(),t,.5); 
        if b%4==1: add(mus,dha(),t+B/2,.38)
        add(mus,na(),t+B/2,.20,.15)
        if b%2: add(mus,na(520),t,.22,-.15)
        if b%4==3: add(mus,na(470),t+B*.75,.16,.2)
        for q in range(4): add(mus,shk(),t+q*B/4,.07 if q%2 else .045,.4)
        n=int(SR*.55); tb=np.arange(n)/SR; bs=np.sin(2*np.pi*mf(root-12)*tb)*np.exp(-tb*3.2)
        if b%4 in(0,2): add(mus,bs,t,.34)
# fx
def scribble(d):
    n=int(SR*d); t=np.arange(n)/SR; return filt(rng.normal(0,1,n),[2200,7500],'band')*(.35+.65*np.abs(np.sin(2*np.pi*7.5*t)))*np.minimum(1,(d-t)*20)
def slap():
    n=int(SR*.16); t=np.arange(n)/SR; return filt(rng.normal(0,1,n),[250,3200],'band')*np.exp(-t*45)+.7*np.sin(2*np.pi*95*t)*np.exp(-t*30)
def stamp():
    n=int(SR*.5); t=np.arange(n)/SR; f=52+90*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)+.5*filt(rng.normal(0,1,n),[200,2500],'band')*np.exp(-t*40)
def whoosh(d=.45):
    n=int(SR*d); t=np.arange(n)/SR; x=rng.normal(0,1,n); e=np.sin(np.pi*t/d)**2; return filt(x,[500,4200],'band')*e
import json; ev=json.load(open('events.json'))
for t in ev['slap']: add(fx,slap(),t,.42)
for t,d in ev['scribble']: add(fx,scribble(d),t,.16)
for t in ev['whoosh']: add(fx,whoosh(),t,.16)
for t in ev['stamp']: add(fx,stamp(),t,.95)
ir=rng.normal(0,1,(int(SR*1.3),2))*np.exp(-np.arange(int(SR*1.3))/SR*5)[:,None]; ir/=np.sqrt((ir**2).sum(0))
mus=mus+.16*np.stack([fftconvolve(mus[:,c],ir[:,c])[:N] for c in(0,1)],1)
v,_=sf.read('voice.wav',dtype='float64'); vs=ev['voice']; duck=np.ones(N); a,b=int((vs-.25)*SR),int((vs+len(v)/SR+.1)*SR); duck[a:b]=.38
k=int(.2*SR); duck=np.convolve(np.pad(duck,k,mode='edge'),np.ones(k)/k,'same')[k:-k]
mus*=duck[:,None]; out=fx*.8 if NOMUSIC else mus*.9+fx
v=filt(v,90,'high'); v=v/np.sqrt((v[np.abs(v)>.02]**2).mean())*.15
add(out,v,vs,1)
f=int(1.3*SR); e=np.ones(N); z=int(45.6*SR); e[z-f:z]=np.linspace(1,0,f)**1.3; e[z:]=0; out*=e[:,None]
out=np.tanh(out*1.15)/1.15; out*=.89/np.abs(out).max(); sf.write('nomusic.wav' if NOMUSIC else 'mix.wav',out[:z],SR); print('ok',z/SR,np.sqrt((out**2).mean()))

import cv2,json,sys,os,subprocess,numpy as np; from functools import lru_cache; from plan import *
cv2.setNumThreads(1); W,H=1080,1920; A,B,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; STILL=len(sys.argv)>4
ease=lambda x:1-(1-min(max(x,0),1))**3
F=[f for f in json.load(open('face.json')) if f[1] is not None]; T=np.array([f[0] for f in F]); X=np.array([f[1]+f[3]/2 for f in F])
FC={int(round(f[0]*10)):f[1:5] for f in F}; tt=np.arange(0,77.3,1/30); xs=np.interp(tt,T,X); k=np.exp(-.5*(np.arange(-60,61)/11)**2); k/=k.sum(); xs=np.convolve(np.pad(xs,60,'edge'),k,'valid')+6
JC=[a for a,b in SEG[1:]]
def split(s): return max([ease((s-a+.03)/.38) for a,b in SPL if a-.02<=s<b] or [0])
def cam(s):
    i=max(j for j,z in enumerate(Z) if z[0]<=s+.02); t0,a,b=Z[i]; t1=Z[i+1][0] if i+1<len(Z) else END; z=a+(b-a)*min(max((s-t0)/(t1-t0),0),1)
    if i and not any(abs(t0-q)<.08 for q in JC): p=Z[i-1][2]; z=p+(z-p)*ease((s-t0)/.2)
    h=720/z; w=h*9/16; cx=min(max(float(np.interp(s,tt,xs)),w/2+2),1278-w/2); top=min(max(247-.335*h,0)+64*split(s),720-h); return cx-w/2,top,W/w
def warp(f,c,fl=cv2.INTER_CUBIC): x,y,s=c; return cv2.warpAffine(f,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,H),flags=fl,borderMode=cv2.BORDER_REPLICATE)
SP=cv2.imread('sp.png',-1)[:,:,3]; M=json.load(open('sp.json'))[0]; CYB=1215
def grad(h,base,xh):   # reference purple, top to bottom (sampled, lifted so it reads on the dark jacket)
    y=np.arange(h)[:,None]; q=np.clip((y-(base-1.36*xh))/(1.36*xh),0,1); return np.float32([248,166,200])*(1-q)+np.float32([212,104,144])*q
@lru_cache(8)
def spr(i,n):
    r=M[i]; x,y,w,h=r['r'+n]; xh=r['x'+n]; base=xh*1.52+2; P=46; a=cv2.copyMakeBorder(SP[y:y+h,x:x+w],P,P,P,P,cv2.BORDER_CONSTANT,value=0).astype(np.float32)/255
    sh=np.roll(cv2.GaussianBlur(a,(0,0),10),4,0)*(.85 if n=='2' else .85); col=np.repeat((grad(h+2*P,base+P,xh) if n=='1' else np.full((h+2*P,3),255,np.float32))[:,None,:],w+2*P,1); return a,np.clip(sh,0,1),col,base+P
def rgba(p):
    m=cv2.imread(p,-1); return None if m is None else m.astype(np.float32)
def broll(s):
    for k,(a,b,_,_,_) in enumerate(BR):
        if a<=s+.001<b: return k,s-a
    return None
def put(g,i,n,by,s,a):
    al,sh,col,base=spr(i,n); h,w=al.shape
    if abs(s-1)>.002: f=dict(dsize=None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR); al,sh,col=cv2.resize(al,**f),cv2.resize(sh,**f),cv2.resize(col,**f); h,w=al.shape
    x0,y0=int(round(W/2-w/2)),int(round(by-base*s)); xa,xb=max(x0,0),min(x0+w,W); sl=(slice(0,h),slice(xa-x0,xb-x0)); R=g[y0:y0+h,xa:xb]
    R*=1-sh[sl][...,None]*a; q=al[sl][...,None]*a; R*=1-q; R+=col[sl]*q
LS=196; L=cv2.imread('logo_rwa.jpg'); big=LS*4; L=cv2.resize(L,(big,big),interpolation=cv2.INTER_AREA).astype(np.float32); mi=np.zeros((big,big),np.float32); cv2.circle(mi,(big//2,)*2,big//2-8,1,-1,cv2.LINE_AA)
LC=np.full((big+80,big+80,3),255,np.float32); LC[40:-40,40:-40]=L*mi[...,None]+255*(1-mi[...,None]); LA=np.zeros((big+80,big+80),np.float32); cv2.circle(LA,(big//2+40,)*2,big//2+22,1,-1,cv2.LINE_AA)
@lru_cache(64)
def logo(d): a=cv2.copyMakeBorder(cv2.resize(LA,(d,d),interpolation=cv2.INTER_AREA),30,30,30,30,cv2.BORDER_CONSTANT,value=0); c=cv2.copyMakeBorder(cv2.resize(LC,(d,d),interpolation=cv2.INTER_AREA),30,30,30,30,cv2.BORDER_REPLICATE); return a[...,None],c,np.roll(cv2.GaussianBlur(a,(0,0),9),4,0)[...,None]*.5
CO=[(s2o(a),s2o(b) if b else s2o(a)) for a,b,_,_ in C]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.24*np.clip(((xx/W-.5)**2*1.1+(yy/H-.44)**2*1.3)*2.0,0,1))[...,None]
BAND=np.exp(-((np.arange(H)-1215)/190.)**2).astype(np.float32)[:,None,None]
def glow(cx,cy,r): return np.exp(-(((xx-cx)/r)**2+((yy-cy)/r)**2))[...,None]
GL=glow(1120,1980,520)*np.float32([150,40,98])*.40+glow(-60,2000,430)*np.float32([150,40,98])*.30+glow(1130,60,360)*np.float32([90,26,62])*.22
x=np.arange(256)/255.; cur=x**.95-.035*np.sin(x*2*np.pi); d=np.clip(1-x/.55,0,1)*np.clip(x/.12,0,1)   # violet only in the dark tones, skin stays natural
LUT=np.stack([np.clip(cur*g+o*d,0,1)*255 for g,o in((.985,.058),(1.0,-.012),(1.03,.014))],1).reshape(1,256,3).astype(np.uint8)
xb=x*.93+.02; LUTB=np.stack([np.clip((xb**1.05)*g_+o_*np.clip(1-x/.8,0,1),0,1)*255 for g_,o_ in((1.02,.085),(.93,.0),(.99,.03))],1).reshape(1,256,3).astype(np.uint8)
rng=np.random.default_rng(5); GR=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H))[...,None]*3.2 for _ in range(4)]
def frame(n,f):
    o=n/FPS; s=o2s(o); c0=cam(s); e=[b for a,b in SEG if a<=s+1e-6<b][0]; c1=cam(min(s+.02,e-.001)); mv=abs(c1[2]/c0[2]-1)*900
    if mv>9: K=5; g=np.mean([warp(f,[c0[j]+(c1[j]-c0[j])*i/(K-1) for j in range(3)],1) for i in range(K)],0).astype(np.uint8)
    else: g=warp(f,c0)
    g=cv2.addWeighted(g,1.5,cv2.GaussianBlur(g,(0,0),2.6),-.5,0); g=cv2.LUT(g,LUT).astype(np.float32); sp=split(s); full=f'gfx/x_{n}.jpg'; isx=os.path.exists(full)
    bk=f'gfx/b_{n}.webp'
    if os.path.exists(bk):
        m=cv2.imread(f'mt/{int(round(s*FPS))}.png',0)
        if m is None: m=cv2.imread(f'mt/{int(round(s*FPS))-1}.png',0)
        mk=np.zeros_like(m); j=int(round(s*10)); fb=FC.get(j) or FC.get(j-1) or FC.get(j+1)
        if fb: cv2.ellipse(mk,(int(fb[0]+.15*fb[2]),int(fb[1]+.79*fb[3])),(int(.115*fb[2]),int(.10*fb[3])),0,0,360,255,-1); m=np.maximum(m,cv2.GaussianBlur(mk,(0,0),1.6))
        m=warp(m,c0,1).astype(np.float32)[...,None]/255; L_=rgba(bk); q=L_[...,3:]/255*(1-m); g=g*(1-q)+L_[...,:3]*q
    br=broll(s)
    if br:
        k,t=br; z=1+.10*(1-ease(t/.3))+.03*t; im=cv2.imread(f'br/{k}/{int(round(t*FPS))+1:03d}.jpg')
        if k==0: d=ease((s-13.16)/.25); im=cv2.GaussianBlur(im,(0,0),.1+11*d) if d>.02 else im; im=cv2.convertScaleAbs(im,alpha=1-.5*d)
        im=cv2.warpAffine(im,np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]),(W,H),flags=1); g=cv2.LUT(im,LUTB).astype(np.float32); g*=1-(.52 if k==3 else .36)*BAND
    if isx: g=cv2.imread(full).astype(np.float32)
    else: g*=VG; g+=GL*(.92+.08*np.sin(o*1.7))
    g+=GR[n%4]
    if sp>0:
        e=int(round(1920-960*sp)); P=cv2.imread(f'gfx/p_{n}.jpg')
        if P is not None: g[e:]=P[:1920-e]
    fr=f'gfx/f_{n}.webp'
    if os.path.exists(fr): L_=rgba(fr); q=L_[...,3:]/255; g=g*(1-q)+L_[...,:3]*q
    i=max([j for j,c in enumerate(CO) if c[0]<=o+.001],default=None)
    if i is not None and M[i]:
        r=M[i]; cs=1-.2*sp; cy=CYB+(1092-CYB)*sp; two='r1' in r; hero=C[i][3] in HERO; hgt=r['gap']+1.36*r['x1'] if two else 1.36*r['x2']; b2=cy+hgt*cs/2
        if two: q=ease((o-CO[i][0]+.034)/.17); put(g,i,'1',b2-r['gap']*cs+(1-q)*26,cs*(1+.08*(1-q)),min(1,.3+q))
        if o>=CO[i][1]-.001: a=o-CO[i][1]; q=ease((a+.034)/.17); put(g,i,'2',b2+(1-q)*10,cs*(1+(.30 if hero else .16)*(1-q)),min(1,.35+q))
    q=(o-.1)/.45; p=0 if q<=0 else 1+2.2*(min(q,1)-1)**3+1.2*(min(q,1)-1)**2
    if p>.05:
        d=int(round(LS*1.1*p/2))*2; a,c,sh=logo(d); z=d+60; x0,y0=int(W-52-LS/2-z/2),int(150+LS/2-z/2); w=min(z,W-x0); R=g[y0:y0+z,x0:x0+w]; R*=1-sh[:,:w]; R*=1-a[:,:w]; R+=c[:,:w]*a[:,:w]
    return np.clip(g,0,255).astype(np.uint8)
cap=cv2.VideoCapture('cfr.mp4'); pos=-1; last=None
def src(k):
    global pos,last
    if k<pos or k>pos+150: cap.set(cv2.CAP_PROP_POS_FRAMES,k); pos=k-1
    while pos<k:
        ok,f=cap.read(); pos+=1
        if ok: last=f
    return last
if STILL:
    for t in map(float,sys.argv[4].split(',')): n=int(round(t*FPS)); cv2.imwrite(f'st_{t}.jpg',frame(n,src(int(round(o2s(n/FPS)*FPS)))))
    sys.exit()
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-crf','12','-pix_fmt','yuv420p','-threads','1',OUT],stdin=subprocess.PIPE)
for n in range(A,min(B,N)): ff.stdin.write(frame(n,src(int(round(o2s(n/FPS)*FPS)))).tobytes())
ff.stdin.close(); ff.wait()

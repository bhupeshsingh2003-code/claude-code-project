import cv2,json,sys,subprocess,numpy as np; from plan import *
cv2.setNumThreads(1)
W,H=1080,1920; A,B,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; STILL=len(sys.argv)>4
ease=lambda x:1-(1-min(max(x,0),1))**3
sm=lambda x:(lambda q:q*q*(3-2*q))(min(max(x,0),1))
# face centre track, smoothed
F=[f for f in json.load(open('face.json')) if f[1] is not None]; T=np.array([f[0] for f in F]); X=np.array([f[1]+f[3]/2 for f in F])
tt=np.arange(0,44.3,1/30); xs=np.interp(tt,T,X); k=np.exp(-.5*(np.arange(-40,41)/13)**2); k/=k.sum(); xs=np.convolve(np.pad(xs,40,'edge'),k,'valid')+8
def cam(s):
    i=max(j for j,z in enumerate(Z) if z[0]<=s+1e-6); t0,a,b=Z[i]; t1=Z[i+1][0] if i+1<len(Z) else SEG[-1][1]
    z=a+(b-a)*min((s-t0)/(t1-t0),1); hard=any(abs(t0-q[0])<.01 for q in SEG)
    if i and not hard: p=Z[i-1][2]; e=ease((s-t0)/.2); z=p+(z-p)*e
    cx=float(np.interp(s,tt,xs)); cy_face=250
    if PAN[0]<=s<PAN[1]: cx+=(PAN[2]-cx)*sm((s-PAN[0])/.3)
    h=720/z; w=h*9/16; cx=min(max(cx,w/2+2),1278-w/2); top=min(max(cy_face-.335*h,0),720-h); return cx-w/2,top,W/w
def warp(f,c):
    x,y,s=c; return cv2.warpAffine(f,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
SP=cv2.imread('sp.png',-1)[:,:,3].astype(np.float32)/255; META=json.load(open('sp.json'))[0]; TXT=np.array([236,249,255],np.float32)
# logo: circle from the channel's own picture
L=cv2.imread('logo_rwa.jpg'); LS=196; big=LS*4; L=cv2.resize(L,(big,big),interpolation=cv2.INTER_AREA).astype(np.float32); m=np.zeros((big+80,big+80),np.float32); cv2.circle(m,(big//2+40,big//2+40),big//2+22,1,-1,cv2.LINE_AA)
LC=np.full((big+80,big+80,3),255,np.float32); mi=np.zeros((big,big),np.float32); cv2.circle(mi,(big//2,big//2),big//2-8,1,-1,cv2.LINE_AA); LC[40:-40,40:-40]=L*mi[...,None]+255*(1-mi[...,None])
LX,LY=W-52-LS/2,150+LS/2
def over(img,alpha,col,cx,cy,s,a=1.,shadow=0):
    h,w=alpha.shape; pad=40; w2,h2=int(w*s)+2*pad,int(h*s)+2*pad; x0,y0=int(round(cx-w2/2)),int(round(cy-h2/2)); M=np.float32([[s,0,w2/2-w*s/2],[0,s,h2/2-h*s/2]]); fl=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR
    if s<.6: q=cv2.resize(alpha,None,fx=s,fy=s,interpolation=fl); al=np.zeros((h2,w2),np.float32); al[pad:pad+q.shape[0],pad:pad+q.shape[1]]=q
    else: al=cv2.warpAffine(alpha,M,(w2,h2),flags=fl)
    if col.ndim==3:
        q=cv2.resize(col,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c=np.full((h2,w2,3),255,np.float32); c[pad:pad+q.shape[0],pad:pad+q.shape[1]]=q
    else: c=col
    xa,ya,xb,yb=max(x0,0),max(y0,0),min(x0+w2,W),min(y0+h2,H)
    if xa>=xb or ya>=yb: return
    sl=(slice(ya-y0,yb-y0),slice(xa-x0,xb-x0)); R=img[ya:yb,xa:xb]
    if shadow: sh=cv2.GaussianBlur(al,(0,0),11); sh=np.roll(sh,5,0)[sl][...,None]*shadow*a; R*=1-np.clip(sh,0,1)
    q=al[sl][...,None]*a; R[:]=R*(1-q)+(c[sl] if col.ndim==3 else c)*q
CO=[(s2o(a),s2o(b) if b else None) for a,b,_,_ in C]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=1-.20*np.clip(((xx/W-.5)**2*1.1+(yy/H-.46)**2*1.3)*2.0,0,1); SCR=np.clip((yy-960)/330,0,1)*np.clip((1800-yy)/420,0,1)
rng=np.random.default_rng(5); GR=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)*4.0 for _ in range(4)]
xlv=np.arange(256)/255.; cur=xlv**.93; cur=cur-.03*np.sin(cur*2*np.pi); LUT=np.stack([np.clip(cur*g+o,0,1)*255 for g,o in((.975,.0),(1.0,0),(1.015,.0))],1).reshape(1,256,3).astype(np.uint8)
def frame(n,f):
    o=n/FPS; s=o2s(o); c0=cam(s); s1=min(s+1/FPS*.6,[b for a,b in SEG if a<=s<b+.001][0]-.001); c1=cam(s1); mv=max(abs(c1[0]-c0[0])*c0[2],abs(c1[2]/c0[2]-1)*900)
    if mv>10: K=int(min(4+mv/12,10)); g=np.mean([warp(f,[c0[j]+(c1[j]-c0[j])*i/(K-1) for j in range(3)]).astype(np.float32) for i in range(K)],0); g=np.clip(g,0,255).astype(np.uint8)
    else: g=warp(f,c0)
    b=cv2.GaussianBlur(g,(0,0),2.6); g=cv2.addWeighted(g,1.5,b,-.5,0); g=cv2.LUT(g,LUT).astype(np.float32)
    pan=sm((s-PAN[0])/.3) if PAN[0]<=s<PAN[1] else 0
    g*=(VG*(1-.62*pan*SCR))[...,None]; g+=GR[n%4][...,None]
    # captions
    i=max([j for j,c in enumerate(CO) if c[0]<=o+.001],default=None)
    if i is not None:
        cap,row=META[i]; two=len(row)==2; hero=C[i][3]; age=o-CO[i][0]; grow=1+.035*min(age/1.2,1)*hero; lead=cap*1.29; cy=1200
        for j,(x,y,w,h) in enumerate(row):
            t0=CO[i][j] ; q=o-t0
            if i==0 and j==0: q+=.1
            if q<-.001: continue
            e=ease((q+.034)/.17); sc=(1+(.26 if hero else .14)*(1-e))*grow; off=(j-.5)*lead*grow if two else 0
            over(g,SP[y:y+h,x:x+w],TXT,W/2,cy+off+(1-e)*18,sc,min(1,.35+e),.62)
    # logo
    q=(o-.12)/.45; p=0 if q<=0 else (1+2.2*(min(q,1)-1)**3+1.2*(min(q,1)-1)**2)
    r=o-s2o(23.74)
    if 0<=r<.6: p*=1+.16*np.sin(np.pi*r/.6)
    if p>.02: over(g,m,LC,LX,LY,p*LS/big,1,.45)
    fo=(DUR-o)/.25
    return np.clip(g,0,255).astype(np.uint8)
cap=cv2.VideoCapture('cfr.mp4'); pos=-1; last=None
def src(k):
    global pos,last
    if k<pos or k>pos+40: cap.set(cv2.CAP_PROP_POS_FRAMES,k); pos=k-1
    while pos<k:
        ok,f=cap.read(); pos+=1
        if ok: last=f
    return last
if STILL:
    for t in map(float,sys.argv[4].split(',')): n=int(round(t*FPS)); cv2.imwrite(f'st_{t}.jpg',frame(n,src(int(round(o2s(n/FPS)*FPS)))))
    sys.exit()
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-threads','1',OUT],stdin=subprocess.PIPE)
for n in range(A,min(B,N)): ff.stdin.write(frame(n,src(int(round(o2s(n/FPS)*FPS)))).tobytes())
ff.stdin.close(); ff.wait()

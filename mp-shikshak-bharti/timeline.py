"""Cut list, captions and camera. Writes data.json for page.html and fg.py. All times below are seconds in the raw clip."""
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
W=sys.argv[1]  # work folder: holds face.json and box.json
# what is kept of the raw clip: pauses, the "lagbhag... aise to" restart and the dead start and end are left out
KEEP=[(1.37,4.74),(5.31,8.06),(8.50,9.07),(9.28,13.60),(13.88,16.32),(16.54,20.90),(21.18,26.62),(26.84,28.43),(28.98,29.49),
(29.81,35.68),(36.08,39.21),(39.67,43.04),(43.44,43.77),(44.02,45.46),(45.68,47.28),(47.52,51.02),(51.34,56.42),(56.64,60.34)]
seg=[];o=0
for a,b in KEEP:
    a,b=round(a*30),round(b*30);seg.append((a,b,o));o+=b-a
N=o;src=np.concatenate([np.arange(a,b) for a,b,_ in seg])
def T(t):  # raw time -> time in the reel
    f=t*30
    for a,b,o in seg:
        if f<a:return o/30
        if f<b:return (o+f-a)/30
    return N/30
# captions: top line white, bottom line orange; "word@time"; a leading * makes the line big
C="""Pyare@1.40 saathiyon@1.62 | namaskar@2.02
Madhya@2.62 Pradesh@2.90 mein@3.28 | shikshak@3.62 bharti@4.24 ke@4.60
aise@5.31 to@5.76 ek@6.05 lakh@6.32 ke@6.56 | aaspaas@6.72 pad@7.20 khaali@7.42 hain@7.78
lekin@8.56 agar@9.30 | Varg@9.58 2@9.86
madhyamik@10.10 shikshak@10.56 ki@11.04 | main@11.15 baat@11.30 karun@11.50 to@11.70
lagbhag@11.82 | *6,000@12.22 padon@12.80
ka@13.10 zikr@13.20 hamare@13.90 | is@14.38 baar@14.58 ke@14.84
ESB@15.04 calendar@15.44 | mein@15.90 hai@16.06
aur@16.58 lagbhag@16.72 | *8,000@17.10 padon@17.94 par@18.34
prathmik@18.53 shikshakon@18.98 | ki@19.46 bharti@19.57 ki@19.90 prakriya@20.05
aapki@20.48 April@21.20 2027@21.62 | mein@22.38 chalne@22.60 wali@22.88
to@23.12 ye@23.20 dono@23.30 | bhartiyan@23.62
aapko@24.00 April@24.38 2027@24.76 | mein@25.42 dekhne@25.64 ko@25.90 milegi@26.03
aur@26.90 iske@27.08 | andar@27.45 aapka@27.79
TET@29.10 aur@29.84 | chayan@30.03 pariksha@30.36
ek@30.90 hi@31.12 | hogi@31.34
yaani@31.66 ki@31.88 | *Pre@32.22 +@32.22 Mains@32.22
jise@33.41 aap@33.65 | bolte@33.79 hain@34.12
wo@34.26 pariksha@34.33 aapki@34.69 | hone@34.93 wali@35.17 hai@35.39
~@36.14
aap@38.03 logon@38.38 | ke@38.68 liye@38.82
aa@39.70 chuka@39.88 | hai@40.24
yaad@40.57 | rakhiyega@40.84
is@41.33 Simhastha@41.48 batch@41.95 | ke@42.20 saath@42.34 judkar@42.52
aap@43.46 shikshak@44.05 | bharti@44.79 pariksha@45.70 ko@46.08
paas@46.22 kar@46.50 | sakte@46.74 hain@47.02
to@47.56 agar@47.68 aap@47.96 | judna@48.18 chahte@48.56 hain@48.88
to@49.00 is@49.05 batch@49.14 | ke@49.36 saath@49.48
zaroor@49.80 | judiyega@50.10
baaki@50.56 abhi@51.37 | Varg@51.88 1@52.30 ki@52.52
vacancy@52.72 | aane@53.46 wali@53.72 hai@53.98
jaldi@54.30 hi@54.76 | aapko@54.88
dekhne@55.12 ko@55.42 | mil@55.62 sakti@55.90 hai@56.18
baaki@56.68 | milte@56.88 hain@57.18
namaskar@57.48 | shukriya@58.04
Dhanya@58.54 | +vaad@58.54""".split('\n')
cap=[]
for l in C:
    if l[0]=='~':cap.append(dict(t=T(float(l[2:])),hide=1));continue
    L=[]
    for h in l.split('|'):
        h=h.strip();big=h[0]=='*';join=h[0]=='+';h=h.lstrip('*+')
        L.append(dict(big=big,join=join,w=[(w.rsplit('@')[0],round(T(float(w.rsplit('@')[1])),3)) for w in h.split()]))
    cap.append(dict(t=L[0]['w'][0][1],l=L))
for i,c in enumerate(cap):c['e']=cap[i+1]['t'] if i+1<len(cap) else T(59.5)
# camera: F = close, P = standing below the graphics, B = wide on the board; (start, mode, scale at start, at end, seconds to move there, B only: left edge in raw pixels over time)
CAM=[(0,'P',1.60,1.63,0),(2.62,'F',2.40,2.50,.4),(5.31,'P',1.60,1.63,.4),(8.50,'F',2.40,2.46,.36),(9.58,'F',2.76,2.84,0),(11.80,'F',2.40,2.52,0),(13.10,'B',1.28,1.30,.4,[(13.1,26),(16.3,32)]),
(16.54,'F',2.46,2.58,.36),(18.50,'B',1.12,1.13,.4,[(18.5,222),(21.1,234)]),(21.18,'P',1.60,1.63,.4),(23.12,'B',1.08,1.08,.4,[(23.12,62),(23.62,62),(24.3,266),(26.6,266)]),(26.84,'P',1.60,1.63,.4),(31.66,'F',2.40,2.48,.36),
(33.41,'F',2.12,2.20,0),(36.08,'F',2.40,2.40,0),(39.67,'F',2.74,2.82,0),(41.33,'F',2.40,2.52,0),(43.44,'P',1.60,1.63,.4),(47.52,'F',2.40,2.48,.36),(49.00,'F',2.74,2.84,0),(50.56,'P',1.60,1.63,.4),(54.30,'F',2.40,2.52,.36),
(56.64,'F',2.74,2.80,0),(58.04,'P',1.60,1.60,.5)]
face=json.load(open(W+'/face.json'));M=face[-1][0]+1
fx=gf(np.interp(np.arange(M+4),[f[0] for f in face],[f[2][0]+f[2][2]/2 for f in face]),9);fw=gf(fx,14)
ease=lambda u:u*u*(3-2*u)
BOT=683  # raw rows shown: the tool bar under the board stays out of the picture
def pose(k,n):
    st,mode,s0,s1=CAM[k][:4];a=T(st)*30;b=T(CAM[k+1][0])*30 if k+1<len(CAM) else N
    s=s0+(s1-s0)*np.clip((n-a)/max(1,b-a),0,1);j=src[n];y=1920-BOT*s
    if mode=='B':
        p=CAM[k][5];l=p[0][1]
        for (t0,l0),(t1,l1) in zip(p,p[1:]):
            if n>=T(t0)*30:l=l0+(l1-l0)*ease(min(1,(n-T(t0)*30)/max(1,(T(t1)-T(t0))*30)))
        x=-l*s
    else:x=540-(fw if mode=='P' else fx)[j]*s
    return np.array([s,min(max(x,1080-1268*s),-12*s),y,{'F':1290,'P':1482,'B':(838+y)/2}[mode]])
cam=[]
for n in range(N):
    k=max(i for i in range(len(CAM)) if T(CAM[i][0])*30<=n+1e-6);p=pose(k,n);d=CAM[k][4]*30;u=n-T(CAM[k][0])*30
    o=1
    if k and u<d:
        q=(u+1)/(d+1);e=ease(q);y=p[3];p=pose(k-1,n)*(1-e)+p*e
        if 'B' in (CAM[k][1],CAM[k-1][1]):  # captions sit above the board in wide shots: switch place out of sight, never across the face
            p[3]=y if q>.5 else pose(k-1,n)[3];o=0 if .15<q<(.85 if CAM[k][1]=='B' else .6) else 1
    cam.append([round(float(v),4) for v in p]+[o])
json.dump(dict(n=N,seg=seg,src=[int(v) for v in src],cap=cap,cam=cam,cuts=[[T(c[0]),c[1]] for c in CAM]),open('data.json','w'))
open('data.js','w').write('window.D='+open('data.json').read())
print('frames',N,'seconds',round(N/30,2),'raw 63.17')

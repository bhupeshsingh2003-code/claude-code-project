"""Speaker cut out, scaled to 1080x1920 along the camera path, sharpened and lightly graded: fg/NNNN.webp"""
import cv2,json,sys,os,numpy as np
cv2.setNumThreads(1);W,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);D=json.load(open('data.json'));os.makedirs(W+'/fg',exist_ok=True)
only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(a,min(b,D['n']))
CL=cv2.imread(W+'/clean.png');
FT=cv2.subtract(CL,cv2.medianBlur(CL,101)).max(2)>26;FT=cv2.GaussianBlur(cv2.dilate(FT.astype(np.uint8),np.ones((5,5))).astype(np.float32),(0,0),2)
ED=cv2.subtract(cv2.dilate(CL,np.ones((3,3))),cv2.erode(CL,np.ones((3,3)))).max(2)>24;ED=cv2.dilate(ED.astype(np.uint8),np.ones((7,7)))
GL=cv2.erode(CL,np.ones((5,5))).max(2)<112;YY,XX=np.mgrid[:720,:1280];IC=((XX-576)**2+(YY-286)**2<45**2)|((XX-1181)**2+(YY-290)**2<45**2)
K7=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7));K3=np.ones((3,3),np.uint8);K9=np.ones((9,9),np.uint8)
fj=json.load(open(W+'/face.json'));FB=np.stack([np.interp(np.arange(len(D['src'])+4000),[q[0] for q in fj],[q[2][k] for q in fj]) for k in range(4)],1);FC=np.interp(np.arange(len(D['src'])+4000),[q[0] for q in fj],[q[2][1]+q[2][3]*1.0 for q in fj])
x=np.arange(256)/255.;lut=np.clip((x+.026*np.sin(2*np.pi*(x-.5))+.05*np.sin(np.pi*x))*255,0,255).astype(np.uint8)
for n in only:
    s,tx,ty,_=D['cam'][n];i=D['src'][n]+1;M=np.array([[s,0,tx],[0,s,ty]],np.float64)
    f=cv2.imread(f'{W}/src/{i:05d}.jpg');m=cv2.imread(f'{W}/matte/{i:05d}.png',0)
    m=np.clip((m.astype(np.float32)-20)*255/215,0,255).astype(np.uint8)
    # the matte sometimes keeps bits of the board next to the ear and hair: drop edge pixels that look the same as the empty board
    d=cv2.GaussianBlur(cv2.absdiff(f,CL).max(2).astype(np.float32),(0,0),1.1);u=np.clip((d-6.5)/11,0,1);u=u*u*(3-2*u)
    b=(m>200).astype(np.uint8);er=lambda k:cv2.GaussianBlur(cv2.erode(b,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)),borderValue=1).astype(np.float32),(0,0),2)
    fy=FC[i-1];head=np.clip((fy-np.arange(720))/14,0,1)[:,None]  # above the chin: trust the comparison; on the black shirt only where the board has text or icons
    core=1-np.maximum((1-er(45))*head,(1-er(23))*FT)
    m=(m*np.maximum(u,core)).astype(np.uint8)
    r=cv2.absdiff(f,CL).max(2).astype(np.float32);same=cv2.dilate((cv2.blur(r,(9,9))<4.5).astype(np.uint8),K9)  # a 9x9 patch identical to the empty board is board
    same[int(fy)+34:]=0;m[(same>0)&(r<12)]=0
    # the two round icons on the board: far more orange than skin; their dark drawing goes only beside the face
    x0,y0,w,h=FB[i-1];g=cv2.blur(f,(3,3)).astype(np.int16);ok=(abs(XX-x0-w/2)>.47*w)|(YY>y0+h)
    org=IC&ok&(g[...,2]-g[...,0]>88);near=cv2.dilate(org.astype(np.uint8),np.ones((13,13)))>0
    gone=org|(IC&ok&near&GL&(g.max(2)<66));m[cv2.dilate(gone.astype(np.uint8),K3)>0]=0
    o=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_OPEN,K7),K3);m=np.where(ED>0,np.minimum(m,o),m)  # thin leftovers of board text and icon outlines
    _,lb,st,_=cv2.connectedComponentsWithStats((m>40).astype(np.uint8))
    if len(st)>1:m[(lb!=1+np.argmax(st[1:,4]))&(lb>0)]=0
    F=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);A=cv2.warpAffine(m,M,(1080,1920),flags=cv2.INTER_CUBIC)
    F=cv2.addWeighted(F,1.75,cv2.GaussianBlur(F,(0,0),s*.95),-.75,0)
    F=cv2.LUT(F,lut);F=np.clip(F*np.array([.985,1.0,1.012],np.float32),0,255).astype(np.uint8);F[A==0]=0
    cv2.imwrite(f'{W}/fg/{n:04d}.webp',np.dstack([F,A]),[cv2.IMWRITE_WEBP_QUALITY,93])

"""The raw footage, board included, scaled to 1080x1920 along the camera path: fg/NNNN.jpg. Above its top edge the board's own colour continues.
python frames.py WORK FIRST LAST [n1,n2,...]"""
import cv2,json,sys,os,numpy as np
cv2.setNumThreads(1);W,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);D=json.load(open('data.json'));os.makedirs(W+'/fg',exist_ok=True)
PAD=1150;t=np.median([cv2.imread(f'{W}/src/{i:05d}.jpg')[15:22].astype(np.float32).mean(0) for i in range(1,1800,90)],0)  # nobody stands in the top rows
top=np.repeat(cv2.GaussianBlur(np.repeat(t[None],9,0),(0,0),26)[:1],PAD+60,0)*(1-.16*np.clip((PAD-np.arange(PAD+60))/PAD,0,1))[:,None,None]
w=np.exp(-np.clip(PAD+10-np.arange(PAD+60),0,None)/80.)[:,None,None];top=top*w+top.mean(1,keepdims=True)*(1-w)  # higher up it evens out to one board colour
top+=np.random.default_rng(1).normal(0,.7,top.shape);top=np.clip(top,0,255).astype(np.uint8)
mask=np.zeros((720,1280),np.uint8);mask[:]=(np.clip((np.arange(720)-13)/9,0,1)*255)[:,None]  # soft join just under the board's upper frame
x=np.arange(256)/255.;lut=np.clip((x+.018*np.sin(2*np.pi*(x-.5))+.02*np.sin(np.pi*x))*255,0,255).astype(np.uint8)
for n in ([int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else range(a,min(b,D['n']))):
    s,tx,ty=D['cam'][n][:3];f=cv2.imread(f"{W}/src/{D['src'][n]+1:05d}.jpg");M=np.array([[s,0,tx],[0,s,ty]])
    F=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);F=cv2.addWeighted(F,1.6,cv2.GaussianBlur(F,(0,0),max(.9,s*.9)),-.6,0)
    if ty>-40:
        T=cv2.warpAffine(top,np.array([[s,0,tx],[0,s,ty-PAD*s]]),(1080,1920),borderMode=cv2.BORDER_REPLICATE)
        A=cv2.warpAffine(mask,M,(1080,1920))[...,None]/255.;F=(F*A+T*(1-A)).astype(np.uint8)
    cv2.imwrite(f'{W}/fg/{n:04d}.jpg',cv2.LUT(F,lut),[cv2.IMWRITE_JPEG_QUALITY,96])

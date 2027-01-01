# person matte for the beats where graphics sit on the wall behind the speaker
import cv2,numpy as np,onnxruntime as ort,os,sys
R=[tuple(map(float,a.split('-'))) for a in sys.argv[1:]]; os.makedirs('mt',exist_ok=True)
o=ort.SessionOptions(); o.intra_op_num_threads=2; S=ort.InferenceSession('rvm.onnx',o,providers=['CPUExecutionProvider'])
for a,b in R:
    c=cv2.VideoCapture('cfr.mp4'); k0=int(a*30); c.set(cv2.CAP_PROP_POS_FRAMES,k0-6); r=[np.zeros((1,1,1,1),np.float32)]*4
    for k in range(k0-6,int(b*30)+2):
        ok,f=c.read(); f=f[:,160:1120]   # speaker stays inside this band
        x=cv2.cvtColor(f,cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2,0,1)[None]/255
        _,p,*r=S.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)})
        if k>=k0: m=np.zeros((720,1280),np.uint8); m[:,160:1120]=(p[0,0]*255).astype(np.uint8); cv2.imwrite(f'mt/{k}.png',m)

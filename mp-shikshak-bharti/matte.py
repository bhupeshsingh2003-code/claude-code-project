"""Cuts the speaker out of every frame (Robust Video Matting). python matte.py WORK FIRST LAST"""
import onnxruntime as ort,cv2,numpy as np,sys,os
W,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);os.makedirs(W+'/matte',exist_ok=True)
o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession(W+'/rvm.onnx',o,providers=['CPUExecutionProvider']);r=[np.zeros((1,1,1,1),np.float32)]*4
for i in range(max(1,a-12),b+1):
    f=cv2.imread(f'{W}/src/{i:05d}.jpg')
    if f is None:break
    _,m,*r=s.run(None,{'src':(f[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None],'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)})
    if i>=a:cv2.imwrite(f'{W}/matte/{i:05d}.png',(m[0,0]*255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])

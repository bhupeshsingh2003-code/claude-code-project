"""Finds the speaker's face in every second frame: face.json. python face.py RAW_CLIP WORK"""
import cv2,json,sys
c=cv2.VideoCapture(sys.argv[1]);W=sys.argv[2];d=cv2.FaceDetectorYN.create(W+'/yunet.onnx','',(640,360),0.5);out=[];n=0
while True:
    ok,f=c.read()
    if not ok:break
    if n%2==0:
        r=d.detect(cv2.resize(f,(640,360)))[1]
        if r is not None:k=max(r,key=lambda q:q[2]*q[3]);out.append([n,round(n/30,3),[round(float(v)*2,1) for v in k[:4]]])
    n+=1
json.dump(out,open(W+'/face.json','w'))

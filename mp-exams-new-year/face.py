import cv2,json,urllib.request,os
if not os.path.exists('yunet.onnx'): urllib.request.urlretrieve('https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx','yunet.onnx')
d=cv2.FaceDetectorYN.create('yunet.onnx','',(640,360),0.6)
c=cv2.VideoCapture('cfr.mp4');o=[];i=0
while 1:
    ok,f=c.read()
    if not ok:break
    if i%3==0:
        _,r=d.detect(cv2.resize(f,(640,360)))
        if r is not None:
            b=max(r,key=lambda q:q[2]*q[3]); o.append((i/30,*[float(v*2) for v in b[:4]]))
        else:o.append((i/30,None))
    i+=1
json.dump(o,open('face.json','w'));print(i)
for q in o[::5]:print([round(v) if k else round(v,1) for k,v in enumerate(q) if v is not None])

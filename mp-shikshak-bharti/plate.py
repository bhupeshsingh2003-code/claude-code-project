"""Empty board without the speaker (plate.jpg, blurred) and the speaker's left/right edges per frame (box.json)."""
import cv2,json,sys,numpy as np,glob
W=sys.argv[1];F=sorted(glob.glob(W+'/src/*.jpg'));box=[]
for f in F:
    m=cv2.imread(f.replace('/src/','/matte/').replace('.jpg','.png'),0)>128
    c=np.where(m.sum(0)>25)[0];box.append([int(c[0]),int(c[-1])] if len(c) else box[-1])
json.dump(box,open(W+'/box.json','w'))
I=F[::22];A=[];
for f in I:
    im=cv2.imread(f).astype(np.float32);m=cv2.dilate(cv2.imread(f.replace('/src/','/matte/').replace('.jpg','.png'),0),np.ones((25,25)))>8
    im[m]=np.nan;A.append(im)
with np.errstate(all='ignore'):
    import warnings;warnings.simplefilter('ignore');p=np.nanmedian(np.stack(A),0)
h=np.isnan(p[...,0]);print('never uncovered px',int(h.sum()));p=cv2.inpaint(np.nan_to_num(p).astype(np.uint8),h.astype(np.uint8)*255,9,cv2.INPAINT_TELEA)
cv2.imwrite(W+'/clean.png',p)
p[676:]=p[640:641];p[:16]=p[16:17];p[:,:16]=p[:,16:17];p[:,1268:]=p[:,1267:1268]
p=cv2.copyMakeBorder(p,760,0,420,420,cv2.BORDER_REPLICATE).astype(np.float32)
q=cv2.GaussianBlur(p,(0,0),13);r=cv2.GaussianBlur(p,(0,0),60);k=np.clip((np.arange(p.shape[0])-620)/260,0,1)[:,None,None]
def save(q,n,d):
    g=q.mean(2,keepdims=True);q=(g+(q-g)*1.15)*d*np.array([1.06,.97,.95]);cv2.imwrite(n,np.clip(q+np.random.default_rng(1).normal(0,.8,q.shape),0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
save(q*k+r*(1-k),'plate.jpg',.66);save(cv2.GaussianBlur(p,(0,0),80),'plate2.jpg',.56);print('plate',q.shape)

import json,re,math,numpy as np,cv2; import lett; from lett import *
def lay(t):
    g,w=line(t); it=[]
    for m in re.finditer(r'<path transform="translate\(([-\d.]+),0\)(?: scale\(([\d.]+)\))?" d="([^"]*)"',g): it.append([float(m[1]),float(m[2] or 1),m[3]])
    return {'w':w/XH,'it':it}
S=["lagbhag","padon par","calendar","pyq","shikshak bharti","janjatiya karya vibhag","gram panchayat sachiv","chhatravas adhikshak","homeguard","adhikshak","sachiv","5000","3000","nayi bharti aa gayi","taiyari","vacancy"]+list("0123456789?")
mp=json.load(open('mp.json'))['geometry']['coordinates'][0]; k=math.cos(math.radians(23.5)); P=np.array([[x*k,-y] for x,y in mp]); a,b=P.min(0),P.max(0); sc=1/(b[0]-a[0]); Q=((P-a)*sc); q=cv2.approxPolyDP((Q*20000).astype(np.int32).reshape(-1,1,2),45,True).reshape(-1,2)/20000
json.dump({'XH':XH,'T':{s:lay(s) for s in S},'mp':q.round(4).tolist(),'mph':float((b[1]-a[1])*sc),'bpl':[(77.41*k-a[0])*sc,(-23.26-a[1])*sc]},open('gd.json','w')); print(len(q),(b[1]-a[1])*sc)

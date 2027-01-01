import json; from plan import *; from lett import *
o=[];M=[];y=0
for a,b,t1,t2 in C:
    if not t2: M.append({}); continue
    w2=line(t2)[1]/XH; hero=t2 in HERO; x2=min(176 if t2.isdigit() else (138 if hero else 118),930/w2)
    if not t1: x2=min(150 if hero else 128,930/w2)
    rec={'x2':x2}
    if t1: rec['x1']=min(.72*x2,930/(line(t1)[1]/XH)); rec['x1']=max(rec['x1'],min(60,930/(line(t1)[1]/XH)))
    for k,t in (('1',t1),('2',t2)):
        if not t: continue
        s,w,h=svgline(t,rec['x'+k],10,y); o.append(s); rec['r'+k]=[10,y,w,h]; y+=h+6
    rec['gap']=1.10*x2+(.40*rec['x1'] if t1 and any(c in 'gjpqy' for c in t1) else 0) if t1 else 0; M.append(rec)
open('sp.html','w').write('<body style="margin:0;background:transparent">'+''.join(o)); json.dump([M,y],open('sp.json','w'))

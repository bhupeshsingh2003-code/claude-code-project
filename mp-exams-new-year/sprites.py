import json; from plan import *; from glyphs import line
o=[];meta=[];y=0
for k,(a,b,L,hero) in enumerate(C):
    R=[line(t) for t in L]; W=max(r[1] for r in R); cap=min(118 if hero else 96, 940/W*232); row=[]
    for g,lw in R:
        s=cap/232; w=int(lw*s+3);h=int(cap+3)
        o.append(f'<svg style="position:absolute;left:10px;top:{y}px" width="{w}" height="{h}" viewBox="0 0 {w/s} {h/s}"><clipPath id="c{len(o)}"><rect width="{w/s}" height="232"/></clipPath><g clip-path="url(#c{len(o)})" fill="none" stroke="#FFF9EC" stroke-width="64" stroke-linejoin="round">{g}</g></svg>')
        row.append([10,y,w,h]); y+=h+10
    meta.append([cap,row])
open('sp.html','w').write('<body style="margin:0;background:transparent">'+''.join(o)); json.dump([meta,y],open('sp.json','w'))

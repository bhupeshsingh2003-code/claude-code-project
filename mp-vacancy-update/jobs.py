import json,re,subprocess; from plan import *
ev=re.search(r"window\.EV=(\[\[.*?\]\]);",open('gfx.html').read(),re.S)[1]
E=json.loads(subprocess.run(['node','-e',f'console.log(JSON.stringify({ev}))'],capture_output=True,text=True).stdout); J=[]
for n in range(N):
    s=o2s(n/FPS)
    for i,e in enumerate(E):
        if e[1]-.001<=s<e[2]-.001: J.append([i,round(s,4),f'{e[3]}_{n}'])
json.dump(J,open('jobs.json','w')); print(len(J),N); assert len({j[2] for j in J})==len(J)

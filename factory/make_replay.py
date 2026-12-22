import json
c={k:json.load(open(f'factory/cell_{k}.json')) for k in('R1','R2','R3')}
D=dict(tr=json.load(open('factory/trace.json')),cells={k:dict(cycle=v['cycle'],track=[[a,[round(x,4) for x in q],l] for a,q,l in v['track']]) for k,v in c.items()})
open('factory/replay.html','w',encoding='utf-8').write(open('factory/replay_template.html',encoding='utf-8').read().replace('/*DATA*/null',json.dumps(D,separators=(',',':'))))

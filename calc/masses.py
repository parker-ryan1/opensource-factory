"""Component masses and centres from the CAD volumes, written for torque.py."""
import json
r=json.load(open('cad/run.json'))['bodies']; g=json.load(open('cad/groups.json'))
DS={'DS51150':.175,'DS5160':.160,'DS3235':.060}
def mass(n,v):
    for k,m in DS.items():
        if n.startswith(k): return m
    if n.startswith(('6802','608','PIN','P06','SO35','P22','P16')): rho=7.8
    elif n[:3] in ('P01','P03','P05','P07','P09','P11','P14','P15','P17','P23','P31'): rho=2.70 if n[:3]!='P31' else 1.2
    else:
        rho=1.18*({'P12':.55,'P13':.45,'P19':.55,'P08':.6,'P02':.6}.get(n[:3],1.0 if n[:3]=='P18' else .85))   # printed fill [EST]
    return v*rho/1e6
key='name' if 'name' in r[0] else 'body'
out=[];jt={'UpperArm':'J2','Forearm':'J3','Wrist':'J4','Tool':'J4','Pinion':'J4','FingerR':'J4','FingerL':'J4'}
tot=0; parts={}
for b in r:
    m=mass(b[key],b['volume_mm3']); tot+=m; parts[b[key]]=round(m*1000,1)
    gr=[k for k,v in g.items() if b[key] in v][0]
    b['g']=gr; b['m']=m
for k in g:
    bs=[b for b in r if b['g']==k]; m=sum(b['m'] for b in bs); x=sum(b['m']*b['center_of_mass'][0] for b in bs)/m
    print(f"{k:12} {m:.3f} kg  x={x:.0f}")
    if k in jt: out.append((k,round(m,4),round(x,1),jt[k]))
out+=[("screws+tie rods upper arm",.09,95,'J2'),("cables",.06,215,'J3'),("screws forearm",.05,300,'J3'),("screws wrist/tool",.03,460,'J4')]
json.dump(out,open('calc/cad_masses.json','w'),indent=1); json.dump(parts,open('calc/part_masses.json','w'),indent=1)
print({k:v for k,v in parts.items() if k[0]=='P'}); print('total',tot)

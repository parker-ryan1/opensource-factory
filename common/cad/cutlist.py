"""Lists the aluminium profiles and rails in a machine's model with their lengths. python common/cad/cutlist.py NAME"""
import sys,os,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import clash as K
def cuts(m):
    C=collections.Counter(); N=collections.defaultdict(set); B=K.load(m)
    for b,o in B.items():
        if len(b)>2 and b[0].isupper() and b[1:3].isdigit(): continue
        a,z=K.box(o); d=sorted(float(round(v,1)) for v in z-a); k={(20,20):'2020 profile',(20,40):'2040 profile',(8,12):'MGN12 rail'}.get((d[0],d[1])) or (f'rod or screw {d[0]:g} mm' if d[0]==d[1] and d[0]<=12 and d[2]>60 else None)
        if k and d[2]>50: C[(k,d[2])]+=1; N[(k,d[2])].add(b)
    return [(k,l,n,sorted(N[(k,l)])) for (k,l),n in sorted(C.items(),key=lambda x:(x[0][0],-x[0][1]))]
if __name__=='__main__':
    for m in sys.argv[1:]:
        print('==',m)
        for k,l,n,w in cuts(m): print(f'{k} {l:g} mm x{n}  ',', '.join(w)[:90])

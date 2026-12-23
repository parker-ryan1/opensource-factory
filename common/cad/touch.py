"""Finds parts that hang in mid-air: nudges each part 0.7 mm six ways and sees what it bumps into. python common/cad/touch.py NAME"""
import json,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from clash import *
R=np.random.default_rng(1)
def near(A,B):
    for d in((0,0,-.7),(0,0,.7),(.7,0,0),(-.7,0,0),(0,.7,0),(0,-.7,0)):
        Q=shift(A,d); la,ha=box(Q); lb,hb=box(B); lo,hi=np.maximum(la,lb),np.minimum(ha,hb)
        if (hi-lo<.02).any(): continue
        P=lo+R.random((20000,3))*(hi-lo); P=P[solid(Q,P)]
        if len(P) and solid(B,P).any(): return True
def main(M):
    J=json.load(open(M+'/cad/bodies.json')); C=set(J['context']); B=load(M); N=[b for b in B if M=='scout' or b not in C]; bb={b:box(B[b]) for b in N}
    P={b:b for b in N}
    def f(b):
        while P[b]!=b: b=P[b]
        return b
    c=[b for b in N if b in C]
    for b in c: P[f(b)]=f(c[0])                                     # surroundings count as one lump
    for i,x in enumerate(N):
        for y in N[i+1:]:
            if f(x)!=f(y) and (np.minimum(bb[x][1],bb[y][1])-np.maximum(bb[x][0],bb[y][0])>=-.7).all() and near(B[x],B[y]): P[f(x)]=f(y)
    G={}; [G.setdefault(f(b),[]).append(b) for b in N]; G=sorted(G.values(),key=len,reverse=True)
    print(M,len(G[0]),'parts joined up; loose:',G[1:],flush=True)
if __name__=='__main__': main(sys.argv[1])

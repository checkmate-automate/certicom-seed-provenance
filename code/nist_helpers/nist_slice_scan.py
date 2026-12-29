"""Scan contiguous bit windows of the public srand48 stream, exact lattice enumeration.
Partial-width matches identify a state modulo 2^(shift+width), not necessarily a full state.
"""
import csv,sys,math,time
from functools import lru_cache
from fractions import Fraction as F
from sympy import Matrix
from nist_seed_inversion import A,C
@lru_cache(None)
def basis_for(m,d):
    raw=[[pow(A,i,m) for i in range(d)]]+[[m if j==i else 0 for j in range(d)] for i in range(1,d)]
    basis=[list(map(int,r)) for r in Matrix(raw).lll(delta=F(3,4)).tolist()];stars=[];norms=[];mu=[]
    for v in basis:
        w=list(map(F,v));row=[]
        for u,n in zip(stars,norms):
            z=sum(a*b for a,b in zip(v,u))/n;row.append(z);w=[a-z*b for a,b in zip(w,u)]
        stars.append(w);norms.append(sum(a*a for a in w));mu.append(row)
    return basis,stars,norms,mu

def recover(values,width,shift):
    if any(v>=1<<width for v in values):return []
    m=1<<(width+shift);B=1<<shift;d=min(10,len(values));basis,stars,norms,mu=basis_for(m,d);c=0;target=[]
    for y in values[:d]:target.append(F(y*B-c)+F(B-1,2));c=(A*c+C)%m
    t=[sum(a*b for a,b in zip(target,u))/n for u,n in zip(stars,norms)];radius=F(d*(B-1)**2,4);coeff=[0]*d;out=[]
    def visit(i,left):
        if i<0:
            x=sum(k*v[0] for k,v in zip(coeff,basis))%m;y=x
            for v in values:
                if y>>shift!=v:return
                y=(A*y+C)%m
            out.append(x);return
        center=t[i]-sum(coeff[j]*mu[j][i] for j in range(i+1,d));p,q=center.numerator,center.denominator;bound=left/norms[i]*q*q;r=math.isqrt(bound.numerator//bound.denominator)
        for k in range(-((r-p)//q),(p+r)//q+1):
            coeff[i]=k;visit(i-1,left-(k-center)**2*norms[i])
    visit(d-1,radius);return sorted(set(out))

def main():
    data={r['seed']:r['name'] for r in csv.DictReader(open(sys.argv[1]))};hits=[];tests=0;start=time.perf_counter()
    for h,name in data.items():
        seed=bytes.fromhex(h)
        for size,width in [(1,8),(2,16),(4,31),(4,32)]:
            for endian in (['big'] if size==1 else ['big','little']):
                v=[int.from_bytes(seed[i:i+size],endian) for i in range(0,20,size)]
                if any(x>=1<<width for x in v):continue
                for reverse in [False,True]:
                    vs=v[::-1] if reverse else v
                    for shift in range(49-width):
                        tests+=1;states=recover(vs,width,shift)
                        for state in states:hits.append(dict(name=name,seed=h,word_bytes=size,width=width,shift=shift,endian=endian,reverse=reverse,state_hex=f'{state:x}',state_bits=width+shift))
    with open(sys.argv[2],'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=hits[0]);w.writeheader();w.writerows(hits)
    print('seeds',len(data),'tests',tests,'hits',len(hits),'distinct matching seeds',len({r['seed'] for r in hits}),'seconds',time.perf_counter()-start)
    for h in hits:print(h)
if __name__=='__main__':main()

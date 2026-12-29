"""Invert public 160-bit curve-generation seeds, not ECC private keys.
Python 3 + SymPy. OpenSSL needed only for --sweep. No timestamp prior in inversion.
Exact rational lattice enumeration of first 10 bytes, then verify all 20.
"""
import argparse, csv, datetime as dt, math, re, subprocess, time
from fractions import Fraction as F
from functools import lru_cache
from sympy import Matrix
A=0x5DEECE66D; C=11; M=1<<48; MASK=M-1; B=1<<40; INV=pow(A,-1,M); D=10

def advance(x): return (A*x+C)&MASK
def reverse(x): return ((x-C)*INV)&MASK

def affine_power(a,c,k,mod=M):
    r,s=1,0
    while k:
        if k&1:r,s=a*r%mod,(a*s+c)%mod
        a,c=a*a%mod,(a*c+c)%mod;k>>=1
    return r,s

def rewind(x,k):
    a,c=affine_power(INV,-C*INV,k);return (a*x+c)&MASK

def output(x,n=20):
    out=[]
    for _ in range(n):out.append(x>>40);x=advance(x)
    return bytes(out)

@lru_cache(None)
def lattice():
    # x_i = A^i*x_0 + c_i (mod M); subtract c_i to obtain lattice coset.
    raw=[[pow(A,i,M) for i in range(D)]]+[[M if j==i else 0 for j in range(D)] for i in range(1,D)]
    basis=[list(map(int,row)) for row in Matrix(raw).lll(delta=F(3,4)).tolist()]
    stars=[]; norms=[]; mu=[]
    for v in basis:
        w=list(map(F,v));row=[]
        for u,n in zip(stars,norms):
            z=sum(a*b for a,b in zip(v,u))/n;row.append(z);w=[a-z*b for a,b in zip(w,u)]
        stars.append(w);norms.append(sum(a*a for a in w));mu.append(row)
    return basis,stars,norms,mu

def recover(seed):
    if len(seed)!=20:raise ValueError('expected 20 bytes')
    basis,stars,norms,mu=lattice();c=0;target=[]
    for y in seed[:D]:
        # Centre of each integer interval. All valid points lie in this sphere.
        target.append(F(y*B-c)+F(B-1,2));c=advance(c)
    t=[sum(a*b for a,b in zip(target,u))/n for u,n in zip(stars,norms)]
    radius=F(D*(B-1)**2,4); coeff=[0]*D; matches=[]
    def visit(i,left):
        if i<0:
            x=sum(k*v[0] for k,v in zip(coeff,basis))&MASK
            if output(x)==seed:matches.append(x)
            return
        center=t[i]-sum(coeff[j]*mu[j][i] for j in range(i+1,D))
        # exact bound: |k*q-p|^2 <= (left/norm)*q^2
        p,q=center.numerator,center.denominator;bound=left/norms[i]*q*q
        r=math.isqrt(bound.numerator//bound.denominator)
        lo=-((r-p)//q);hi=(p+r)//q
        for k in range(lo,hi+1):
            coeff[i]=k;visit(i-1,left-(k-center)**2*norms[i])
    visit(D-1,radius)
    return sorted(set(matches))

@lru_cache(None)
def low16_offsets():
    x=0x330e;d={}
    for i in range(65536):d[x]=i;x=(A*x+C)&65535
    assert x==0x330e and len(d)==65536
    return d

def ancestors(first,max_steps=400000,year_min=1990,year_max=2001,aligned=True,per=20,clock_scale=1):
    before=reverse(first);r=low16_offsets()[before&65535];ans=[]
    for k in range(r,max_steps+1,65536):
        if aligned and k%per:continue
        x=rewind(before,k);assert x&65535==0x330e
        stamp=x>>16;date=dt.datetime.fromtimestamp(stamp*clock_scale,dt.timezone.utc)
        if year_min<=date.year<=year_max:ans.append((stamp,date.isoformat(),k//per+1 if k%per==0 else None,k))
    return ans

def recover_words(seed, endian='big', shift=17):
    """Five 32-bit stored words, each the top 31 or 32 bits of the state."""
    if len(seed)!=20:return []
    words=[int.from_bytes(seed[i:i+4],endian) for i in range(0,20,4)]
    if any(w >= 1<<(48-shift) for w in words):return []
    first=words[0]<<shift;out=[]
    for low in range(1<<shift):
        x=first+low;y=advance(x)
        if y>>shift!=words[1]:continue
        for w in words[2:]:
            y=advance(y)
            if y>>shift!=w:break
        else:out.append(x)
    return out

def openssl_seeds():
    s=subprocess.check_output(['openssl','ecparam','-list_curves'],text=True)
    for line in s.splitlines():
        m=re.match(r'^\s*([\w-]+)\s*:',line)
        if not m:continue
        name=m[1]
        try:s=subprocess.check_output(['openssl','ecparam','-name',name,'-param_enc','explicit','-text','-noout'],text=True,stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:continue
        m=re.search(r'^Seed:\s*\n((?:    [0-9a-f:]+\n)+)',s,re.M)
        if m:yield name,bytes.fromhex(re.sub(r'[^0-9a-f]','',m[1]))

def sweep(path,extra=()):
    rows=[];cache={}
    for name,seed in list(openssl_seeds())+list(extra):
        if seed not in cache:
            t=time.perf_counter();states=recover(seed) if len(seed)==20 else [];elapsed=(time.perf_counter()-t)*1000
            words=recover_words(seed) if len(seed)==20 else []
            cache[seed]=(states,elapsed,words)
        states,elapsed,words=cache[seed]
        a=[(s,hit) for s in states for hit in ancestors(s)]
        u=[(s,hit) for s in states for hit in ancestors(s,aligned=False)]
        word_anc=[hit for w in words for hit in ancestors(w,per=5,clock_scale=2)]
        rows.append(dict(name=name,seed=seed.hex(),length=len(seed),states=';'.join(f'{s:012x}' for s in states),ms=round(elapsed,3),aligned=';'.join(str(hit) for _,hit in a),unaligned_including_aligned=';'.join(str(hit) for _,hit in u),word_states=';'.join(f'{w:012x}' for w in words),word_halfclock_ancestors=';'.join(str(hit) for hit in word_anc)))
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('seed',nargs='*');p.add_argument('--sweep');p.add_argument('--extra',action='append',default=[],help='name=hex');a=p.parse_args()
    t=time.perf_counter();lattice();print('lattice setup ms',round((time.perf_counter()-t)*1000,3))
    for h in a.seed:
        t=time.perf_counter();states=recover(bytes.fromhex(h));print(h,'states',[f'{s:012x}' for s in states],'ms',round((time.perf_counter()-t)*1000,3));print('ancestors',[(s,ancestors(s)) for s in states])
    if a.sweep:
        rows=sweep(a.sweep,[(x.split('=',1)[0],bytes.fromhex(x.split('=',1)[1])) for x in a.extra]);print('rows',len(rows),'unique',len({r['seed'] for r in rows}),'state hits',sum(bool(r['states']) for r in rows));
        for r in rows:
            if r['states'] or r['word_states']:print(r['name'],r['seed'],r['states'],r['aligned'],r['word_states'],r['word_halfclock_ancestors'])

import csv,math,subprocess,concurrent.futures
from pathlib import Path
from sympy import isprime
from sympy.ntheory.modular import crt
from certicom_neighbourhood import make,derive,GF,S,M
B=Path(__file__).resolve().parent; R=B.parent.parent/'data'
F=int(S['c2tnb359v1'].replace(M,''),16)
q=1<<97;bound=math.isqrt(4*q);lo=q+1-bound;hi=q+1+bound
published='2b354920b724d696e67687561517585ba1332dc8'
assert make(F+2,11)==published
pub_n=int('010000000000007383e2de1e81',16)
assert derive(published,97)==int('9687742b6329e70680231988',16)
assert GF(q|65).tr(int('01ea5ce2b7f0a58e01b4389418',16))==1
pr=[3,5,7,11,13,17,19,23]
def count(key):
 d,k=key;s=make(F+d,k//4);b=derive(s,97)
 p=subprocess.run([str(B/'certicom_schoof97'),hex(b),*map(str,pr)],text=True,capture_output=True,check=True)
 res={int(l):int(t) for l,t,_ in (line.split() for line in p.stdout.splitlines())};assert set(res)==set(pr),p.stderr
 r,m=map(int,crt([4]+pr,[2]+[(q+1-res[l])%l for l in pr]));n0=lo+(r-lo)%m;K=(hi-n0)//m
 p2=subprocess.run([str(B/'certicom_bsgs97'),hex(b),str(n0),str(m),str(K)],text=True,capture_output=True,check=True);hits=list(map(int,p2.stdout.split()));assert len(hits)==1,(d,k,hits,p2.stderr)
 n=hits[0];assert lo<=n<=hi and n%4==2 and all((q+1-n)%l==res[l] for l in pr)
 if s==published:assert n==2*pub_n
 sub=n//2;prime=bool(isprime(sub));mov=all(pow(q,i,sub)!=1 for i in range(1,21));eligible=prime and mov and n!=q and sub.bit_length()>=96
 row=dict(delta=d,offset=k,seed=s,b=hex(b),order=n,subgroup=sub,subgroup_bits=sub.bit_length(),prime=prime,mov_gt20=mov,eligible=eligible,published=s==published,trace_residues=';'.join(f'{l}:{res[l]}' for l in pr),hasse_search=K+1)
 print(d,k,n,eligible,flush=True);return row
if __name__=='__main__':
 keys=[(d,k) for d in range(3) for k in range(0,89,4) if (d,k)<=(2,44)]
 count((2,44))
 with open(R/'certicom_transfer_results.csv','w') as f,concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
  w=None
  for row in ex.map(count,keys):
   if w is None:w=csv.DictWriter(f,fieldnames=row);w.writeheader()
   w.writerow(row);f.flush()

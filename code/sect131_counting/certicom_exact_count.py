import csv,subprocess,math,concurrent.futures
from pathlib import Path
from sympy import isprime, factorint
from sympy.ntheory.modular import crt
from certicom_neighbourhood import curve
B=Path(__file__).resolve().parent; R=B.parent.parent/'data'
pr=[3,5,7,11,13,17,19,23,29,31]
q=1<<131;bound=math.isqrt(4*q);lo=q+1-bound;hi=q+1+bound
rows=list(csv.DictReader(open(R/'certicom_full_offset_loop.csv')))
rows=[x for x in rows if x['kind'] in ('intermediate','published')]
def count(x):
 p=subprocess.run([str(B/'certicom_schoof'),x['b'],*map(str,pr)],text=True,capture_output=True,check=True);res={int(l):int(t) for l,t,_ in (line.split() for line in p.stdout.splitlines())};assert set(res)==set(pr),p.stderr
 # trace(a)=1, so the order is 2 mod 4
 mod, rem=[4]+pr,[2]+[(q+1-res[l])%l for l in pr];r,m=map(int,crt(mod,rem));n0=lo+(r-lo)%m;K=(hi-n0)//m
 p2=subprocess.run([str(B/'certicom_bsgs'),x['b'],str(n0),str(m),str(K)],text=True,capture_output=True,check=True);hits=list(map(int,p2.stdout.split()));assert len(hits)==1,(x['seed'],hits,p2.stderr)
 n=hits[0];assert lo<=n<=hi and n%4==2 and all((q+1-n)%l==res[l] for l in pr)
 x.update(order=str(n),prime_subgroup=str(isprime(n//2)),trace=str(q+1-n),residues=';'.join(f'{l}:{res[l]}' for l in pr),search_candidates=K+1,first_small_factor=next((str(l) for l in pr+[37,41,43,47,53,59,61] if n%l==0),''))
 if x['kind']=='published':assert n==curve('sect131r1' if x['delta']=='0' else 'sect131r2')['Order']*2
 print(x['delta'],x['marker_offset'],n,x['prime_subgroup'],x['first_small_factor'],flush=True)
 return x
if __name__=='__main__':
 # Prioritise eight unresolved and the two controls; rest have exact torsion rejections.
 target=[x for x in rows if x['status']=='unresolved']
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
  with open(R/'certicom_exact_counts.csv','w') as f:
   w=None
   for x in ex.map(count,target):
    if w is None:w=csv.DictWriter(f,fieldnames=x);w.writeheader()
    w.writerow(x);f.flush()

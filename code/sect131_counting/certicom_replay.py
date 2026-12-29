"""Reconstruct all 46 candidates and count/sieve from scratch."""
import csv,subprocess,concurrent.futures
from pathlib import Path
from sympy import factorint
from certicom_neighbourhood import make,derive
from certicom_exact_count import count
B=Path(__file__).resolve().parent; R=B.parent.parent/'data'
F=int('985bd3adbada21b43a97e2',16)
keys=[(d,k) for d in (0,1) for k in range(0,89,4)]
def work(key):
 d,k=key;seed=make(F+d,k//4);b=derive(seed,131);published=key in ((0,0),(1,44))
 r=dict(delta=str(d),marker_offset=str(k),seed=seed,b=hex(b),kind='published' if published else 'counterfactual')
 p=subprocess.run([str(B/'certicom_sieve'),r['b'],'3','5','7','11','13','17','19','23','29','31'],capture_output=True,text=True,check=True)
 fs=[l.split()[0] for l in p.stdout.splitlines() if l.split()[1]=='1']
 if fs:
  assert not published;r.update(first_small_factor=fs[0],prime_subgroup='False',method='Exact rational torsion sieve');return r
 r=count(r);r['method']='Schoof residues + exhaustive Hasse-range BSGS'
 if r['prime_subgroup']=='False':
  n=int(r['order'])//2;f=min(factorint(n,limit=100000));assert 1<f<n and n%f==0;r['first_small_factor']=str(f)
 return r
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(work,keys))
 fields=sorted(set().union(*(r.keys() for r in rows)))
 with open(R/'certicom_replay.csv','w') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 print('Eligible:',[(r['delta'],r['marker_offset']) for r in rows if r['prime_subgroup']=='True'])

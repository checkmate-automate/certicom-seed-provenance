"""Run: sage -python certicom_full_count.py [input.csv] [output.csv].
Exact curve cardinalities via Sage; do not infer a historical search order.
"""
import csv,sys
from pathlib import Path
from sage.all import GF,PolynomialRing,EllipticCurve,ZZ
root=Path(__file__).resolve().parent.parent/'data'
src=Path(sys.argv[1]) if len(sys.argv)>1 else root/'certicom_neighbourhood_sieved.csv'
out=Path(sys.argv[2]) if len(sys.argv)>2 else root/'certicom_full_counts.csv'
rows=list(csv.DictReader(src.open()));done={};fields={}
for r in rows:
 key=(r['polynomial'],r['b'],r['trace_a'])
 if key in done:continue
 m=int(r['m']);p=int(r['polynomial'],16);q=ZZ(2)**m
 if p not in fields:
  P=PolynomialRing(GF(2),'z');z=P.gen();mod=sum(z**i for i in range(m+1) if (p>>i)&1);fields[p]=GF(q,'t',modulus=mod)
 K=fields[p];a=K.fetch_int(int(r['a'],16));b=K.fetch_int(int(r['b'],16));E=EllipticCurve(K,[1,a,0,0,b]);N=ZZ(E.cardinality());n=N//2;prime=bool(N%2==0 and n.is_prime(proof=True));mov=next((i for i in range(1,21) if pow(int(q),i,int(n))==1),None) if prime else None
 d=dict(order=str(N),order_over_two=str(n),cofactor2_prime=prime,mov_le20=mov,non_anomalous=N!=q,subgroup_bits=n.nbits(),hasse=(N-q-1)**2<=4*q,cofactor2_and_mov20=prime and mov is None and N!=q)
 if r['status'].startswith('reject'):assert not prime
 done[key]=d;print(r['curve'],r['seed'],d,flush=True)
 # Write results so far, including every equivalent input row.
 with out.open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0])+list(d));w.writeheader()
  for s in rows:
   k=(s['polynomial'],s['b'],s['trace_a'])
   if k in done:w.writerow({**s,**done[k]})

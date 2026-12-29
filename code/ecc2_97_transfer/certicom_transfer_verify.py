import csv,math,json
from pathlib import Path
from sympy import factorint
from certicom_neighbourhood import derive,GF
B=Path(__file__).resolve().parent; R=B.parent.parent/'data'
# Complete factorization n-1 + Lucas witnesses, recursively proved down to 2.
def prove(n):
 if n==2:return {'n':2}
 fac=factorint(n-1); assert math.prod(int(p)**int(e) for p,e in fac.items())==n-1
 for a in range(2,1000):
  if pow(a,n-1,n)==1 and all(math.gcd(pow(a,(n-1)//int(p),n)-1,n)==1 for p in fac):break
 else:raise ValueError(n)
 return {'n':n,'a':a,'factors':[[int(e),prove(int(p))] for p,e in fac.items()]}
def verify(c):
 n=c['n'];
 if n==2:return True
 f=c['factors'];a=c['a'];return math.prod(v['n']**e for e,v in f)==n-1 and all(e>0 and verify(v) for e,v in f) and pow(a,n-1,n)==1 and all(math.gcd(pow(a,(n-1)//v['n'],n)-1,n)==1 for _,v in f)
rows=list(csv.DictReader(open(R/'certicom_transfer_results.csv')))
cs=[prove(int(x['subgroup'])) for x in rows if x['eligible']=='True'];assert all(map(verify,cs))
(R/'certicom_transfer_prime_certificates.json').write_text(json.dumps(cs,indent=2))
for x in rows:
 if x['eligible']=='True':print('certified',x['delta'],x['offset'],x['subgroup'],'MOV>1024',all(pow(1<<97,j,int(x['subgroup']))!=1 for j in range(1,1025)))
# Cross-role seed links: compare SHA expansions with public raw parameters.
links=[('ECC2-353 b / ECC2-97 b','2b354920b724d696e67687561517585ba1332dc6',359,'2472e2d0197c49363f1fe7f5b6db075d52b6947d135d8ca445805d39bc345626089687742b6329e70680231988','2b354920b724d696e67687561517585ba1332dc8',97,'9687742b6329e70680231988'),('ECC2-238 Vx / ECC2-97 Vx','315ada964d696e67687561517535fa24cbf48396',239,'68d5eafae6e5f00ddd6528140d7f74bd3c318e2b2cc85ecf1cc67ffa66c7','315ada964d696e67687561517535fa24cbf48397',97,'018e2b2cc85ecf1cc67ffa66c7'),('ECC2K-163 Ux / ECC2-109 b','4d696e67687561517503727226fee987e96a11fd',163,'01d99596b02a3df13e000010da0469ab982d270f45','4d696e67687561517503727226fee987e96a11fd',109,'1333be219e61625e4c2b6b1032d9')]
for name,s1,m1,x1,s2,m2,x2 in links:
 v1,v2=derive(s1,m1),derive(s2,m2);assert v1==int(x1,16) and v2==int(x2,16)
 print(name,'delta',int(s2,16)-int(s1,16),'suffix_equal',v1%(1<<m2)==v2)

from pathlib import Path; import sys; sys.path.insert(0,str(Path(__file__).resolve().parent/'sect131_counting'))
import csv, itertools
from certicom_neighbourhood import GF,R,S,M

def mulp(g,a,b):
 z=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):z[i+j]^=g.mul(x,y)
 return g.trim(z)
def torsion5(g,a,b):
 psi3=[b,0,0,1,1];f=g.add(mulp(g,mulp(g,psi3,psi3),psi3),[0]*5+[b,0,0,0,1]);x=[0,1];z=x
 for _ in range(g.m):z=g.sqp(z,f)
 h=g.gcd(f,g.add(z,x));d=len(h)-1
 if d<=0:return False,False,d
 invx=[g.mul(c,g.inv(h[0])) for c in h[1:]];sb=g.sqrt(b)
 s=g.rem(g.add([a,1],[g.mul(c,sb) for c in invx]),h);tr=s
 for _ in range(g.m-1):s=g.sqp(s,h);tr=g.add(tr,s)
 return len(g.gcd(h,tr))>1,len(g.gcd(h,g.add(tr,[1])))>1,d

def controls():
 c=0
 for f in (0b1011,0b10011,0b100101):
  g=GF(f);q=1<<g.m
  for a,b in itertools.product((0,1),range(1,q)):
   n=2+sum(2 for x in range(1,q) if g.tr(x^a^g.mul(g.sqrt(b),g.inv(x)))==0)
   for l,t in ((3,g.torsion3(a,b)),(5,torsion5(g,a,b))):assert (t[0],t[1])==(n%l==0,(2*(q+1)-n)%l==0),(f,a,b,n,l,t)
   c+=1
 print('Brute-force controls:',c,'curves, two primes each')

def main():
 controls();rows=list(csv.DictReader(open(R/'certicom_neighbourhood.csv')));cache={}
 for r in rows:
  key=(r['polynomial'],r['b'],r['trace_a']);
  if r['div3']=='True':v='not_tested_reject3'
  else:
   if key not in cache:
    g=GF(int(r['polynomial'],16));cache[key]=torsion5(g,int(r['a'],16),int(r['b'],16))[0]
   v=str(cache[key]);
  r['div5']=v;r['status']='reject_3' if r['div3']=='True' else 'reject_5' if v=='True' else 'unresolved'
  if r['published']=='True':assert r['status']=='unresolved'
 with open(R/'certicom_neighbourhood_sieved.csv','w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 for fam,grp in itertools.groupby(rows,key=lambda r:r['family']):
  z={(r['polynomial'],r['b'],r['trace_a']):r for r in grp};print(fam,len(z),{s:sum(r['status']==s for r in z.values()) for s in ['reject_3','reject_5','unresolved']})
 for r in rows:
  if r['family']=='131' and int(r['flank'],16)-int(S['sect131r1'].replace(M,''),16) in (0,1):print('KEY',r['curve'],r['flank'],r['marker_offset'],r['status'])
 for family,names in [('113_163',['sect113r2','c2pnb163v1']),('193_163',['sect193r2','sect163r1'])]:
  for r in rows:
   if r['family']==family and r['seed'] in [S[n] for n in names]:print('CROSS',r['curve'],r['seed'],r['status'],r['published'])
if __name__=='__main__':main()

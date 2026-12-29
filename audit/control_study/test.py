from pathlib import Path
import csv,hashlib,itertools,math
R=Path(__file__).resolve().parent
seeds={r['id']:r for r in csv.DictReader(open(R/'seeds.csv'))}
raw={r.split('|')[0]:r.split('|') for r in (R/'challenge.tsv').read_text().splitlines() if not r.startswith('#')}
class Curve:
 def __init__(self,kind,f,a,b):self.bin=kind=='binary';self.f=f;self.a=a;self.b=b;self.m=f.bit_length()-1 if self.bin else f.bit_length()
 def red(self,x):
  while x.bit_length()>self.m:x^=self.f<<(x.bit_length()-self.m-1)
  return x
 def mul(self,x,y):
  if not self.bin:return x*y%self.f
  z=0
  while y:
   if y&1:z^=x
   y>>=1;x<<=1
   if x>>self.m:x^=self.f
  return z
 def inv(self,x):
  if not self.bin:return pow(x,-1,self.f)
  assert x
  u,v=x,self.f;g,h=1,0
  while u!=1:
   j=u.bit_length()-v.bit_length()
   if j<0:u,v=v,u;g,h=h,g;j=-j
   u^=v<<j;g^=h<<j
  return self.red(g)
 def sq(self,x):return self.mul(x,x)
 def add(self,P,Q):
  if P is None:return Q
  if Q is None:return P
  x,y=P;u,v=Q;a=self.a;p=self.f;M=self.mul
  if self.bin:
   if x==u:
    if y!=v or not x:return None
    l=x^M(y,self.inv(x));z=self.sq(l)^l^a;w=self.sq(x)^M(l^1,z)
   else:
    l=M(y^v,self.inv(x^u));z=self.sq(l)^l^x^u^a;w=M(l,x^z)^z^y
   return z,w
  if x==u:
   if (y+v)%p==0:return None
   l=(3*x*x+a)*pow(2*y,-1,p)%p
  else:l=(v-y)*pow(u-x,-1,p)%p
  z=(l*l-x-u)%p;return z,(l*(x-z)-y)%p
 def scale(self,k,P):
  Q=None
  while k:
   if k&1:Q=self.add(Q,P)
   P=self.add(P,P);k>>=1
  return Q
 def on(self,P):
  x,y=P;M=self.mul
  if self.bin:return self.sq(y)^M(x,y)==M(self.sq(x),x)^M(self.a,self.sq(x))^self.b
  return (y*y-x*x*x-self.a*x-self.b)%self.f==0
 def neg(self,P):return None if P is None else (P[0],P[0]^P[1] if self.bin else -P[1]%self.f)
 def lift(self,x):
  if not self.bin:
   from sympy.ntheory import sqrt_mod
   y=sqrt_mod((x*x*x+self.a*x+self.b)%self.f,self.f)
   return None if y is None else (x,int(y))
  if x==0:
   y=self.b
   for _ in range(self.m-1):y=self.sq(y)
   return x,y
  assert self.m%2
  z=x^self.a^self.mul(self.b,self.inv(self.sq(x)))
  t=z;w=z
  for _ in range((self.m-1)//2):t=self.sq(self.sq(t));w^=t
  if self.sq(w)^w!=z:return None
  return x,self.mul(x,w)
def chain(s,m,prime=False,second=None):
 k=(m+159)//160;v=0
 for i in range(k):
  a=s if i==0 or second is None else second
  v=(v<<160)|int.from_bytes(hashlib.sha1(((a+i)%(1<<160)).to_bytes(20,'big')).digest(),'big')
 return v&((1<<(m-prime))-1)
def read(file):
 for line in (R/file).read_text().splitlines():
  if line.startswith('#'):continue
  name,kind,*x=line.split('|');f,a,b,n,h,px,py,qx,qy,*d=map(lambda x:int(x,16),x);yield name,Curve(kind,f,a,b),n,h,(px,py),(qx,qy),d[0] if d else None
base=[int(x,16) for x in (R/'candidates.txt').read_text().splitlines()]
with open(R/'results.csv','w') as out:
 w=csv.writer(out);w.writerow(['name','known_key_verified','P_seed_reconstructed','Q_seed_reconstructed','candidate_values','scalar_matches','P_valid_preceding_32','Q_valid_preceding_32'])
 for name,E,n,h,P,Q,d in itertools.chain(read('controls.tsv'),read('unsolved.tsv')):
  assert E.on(P) and E.on(Q) and E.scale(n,P) is None and E.scale(n,Q) is None, name
  if d is not None:assert E.scale(d,P)==Q,(name,'scalar')
  vals={v%n for v in base};s1,s2=[int(seeds[name+':'+r]['seed'],16) for r in ('P','Q')]
  # Fixed direct arithmetic and digest combinations, not fitted to known keys.
  for f in (lambda x:x,lambda x:int.from_bytes(hashlib.sha1(x.to_bytes(20,'big')).digest(),'big'),lambda x:int.from_bytes(hashlib.sha256(x.to_bytes(20,'big')).digest(),'big')):
   x,y=f(s1),f(s2)
   vals.update(v%n for v in (x+y,x-y,y-x,x^y,x*y))
   if math.gcd(x,n)==1:vals.add(y*pow(x,-1,n)%n)
   if math.gcd(y,n)==1:vals.add(x*pow(y,-1,n)%n)
  vals|={(-v)%n for v in vals};vals.discard(0)
  hits=int(d in vals) if d is not None else None
  deriv=[];counts=[]
  for s,T in ((s1,P),(s2,Q)):
   x=chain(s,E.m,not E.bin);U=E.lift(x);assert U and E.on(U),name
   H=E.scale(h,U);assert T in (H,E.neg(H)),(name,'derivation')
   deriv.append(True)
   # Point validity only: does a strictly lower raw seed already lift and survive cofactor clearing?
   c=0
   for i in range(1,33):
    V=E.lift(chain(s-i,E.m,not E.bin));c+=V is not None and E.scale(h,V) is not None
   counts.append(c)
  w.writerow([name,d is not None,*deriv,len(vals),hits if hits is not None else 'not tested',*counts]);out.flush()
  print(name,'control',d is not None,'derivation',deriv,'scalar set',len(vals),'hits',hits,'predecessors',counts,flush=True)

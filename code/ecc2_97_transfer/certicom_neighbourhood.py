import re,subprocess,hashlib,csv,itertools
from pathlib import Path
B=Path(__file__).resolve().parent; R=B.parent.parent/'data'; M='MinghuaQu'.encode().hex()
S={r['name']:r['seed'] for r in csv.DictReader(open(R/'certicom_seed_structure.csv'))};S['c2pnb163v1']=S['wap-wsg-idm-ecid-wtls5']
def curve(name):
 s=subprocess.check_output(['openssl','ecparam','-name',name,'-param_enc','explicit','-text','-noout'],text=True,stderr=subprocess.DEVNULL)
 def get(k):
  r=re.search(r'^'+re.escape(k)+r':[ \t]*([^\n]*)\n((?:    [0-9a-f:]+\n)*)',s,re.M)
  if not r:return None
  return int(re.sub('[^0-9a-f]','',r[2]),16) if r[2] else int(r[1].split()[0],0)
 d={k:get(k) for k in ['Prime','Polynomial','A','B','Order','Cofactor','Seed']};m=d['Polynomial'].bit_length()-1 if d['Polynomial'] else d['Prime'].bit_length();w=(m+7)//8
 g=get('Generator (uncompressed)').to_bytes(2*w+1,'big');assert g[0]==4
 d.update(name=name,m=m,gx=int.from_bytes(g[1:1+w]),gy=int.from_bytes(g[1+w:]));return d
def derive(seed,m):
 z=int(seed,16);v=(m-1)//160;w=m-160*v;b=int.from_bytes(hashlib.sha1(z.to_bytes(20,'big')).digest())&((1<<w)-1)
 for i in range(1,v+1):b=(b<<160)|int.from_bytes(hashlib.sha1(((z+i)%(1<<160)).to_bytes(20,'big')).digest())
 return b
SQ=[sum(((x>>i)&1)<<(2*i) for i in range(8)) for x in range(256)]
class GF:
 def __init__(self,f):self.f=f;self.m=f.bit_length()-1
 def red(self,x):
  while x.bit_length()>self.m:x^=self.f<<(x.bit_length()-self.m-1)
  return x
 def sq(self,x):
  r=0;i=0
  while x:r|=SQ[x&255]<<i;x>>=8;i+=16
  return self.red(r)
 def mul(self,x,y):
  if not x or not y:return 0
  if x==1:return y
  if y==1:return x
  a=[0,x,x<<1,(x<<1)^x,x<<2,(x<<2)^x,(x<<2)^(x<<1),(x<<2)^(x<<1)^x];a += [v^(x<<3) for v in a];r=0;i=0
  while y:r^=a[y&15]<<i;y>>=4;i+=4
  return self.red(r)
 def inv(self,x):
  assert x;u,v=x,self.f;a,b=1,0
  while u!=1:
   j=u.bit_length()-v.bit_length()
   if j<0:u,v=v,u;a,b=b,a;j=-j
   u^=v<<j;a^=b<<j
  return self.red(a)
 def tr(self,x):
  s=x
  for _ in range(self.m-1):x=self.sq(x);s^=x
  assert s in (0,1);return s
 def sqrt(self,x):
  for _ in range(self.m-1):x=self.sq(x)
  return x
 @staticmethod
 def trim(a):
  while a and a[-1]==0:a.pop()
  return a
 def add(self,a,b):return self.trim([(a[i] if i<len(a) else 0)^(b[i] if i<len(b) else 0) for i in range(max(len(a),len(b)))])
 def rem(self,a,b):
  a=self.trim(list(a));b=self.trim(list(b));assert b;ib=self.inv(b[-1]) if b[-1]!=1 else 1
  while len(a)>=len(b):
   k=len(a)-len(b);c=self.mul(a[-1],ib)
   for j,x in enumerate(b):a[k+j]^=self.mul(c,x)
   self.trim(a)
  return a
 def gcd(self,a,b):
  while b:a,b=b,self.rem(a,b)
  if not a:return []
  z=self.inv(a[-1]);return [self.mul(x,z) for x in a]
 def sqp(self,a,f):
  z=[0]*max(0,2*len(a)-1)
  for i,x in enumerate(a):z[2*i]=self.sq(x)
  return self.rem(z,f)
 def torsion3(self,a,b):
  f=[b,0,0,1,1];x=[0,1];z=x
  for _ in range(self.m):z=self.sqp(z,f)
  g=self.gcd(f,self.add(z,x));degree=len(g)-1
  if degree<=0:return False,False,degree
  invx=[self.mul(c,self.inv(g[0])) for c in g[1:]];sb=self.sqrt(b)
  s=self.rem(self.add([a,1],[self.mul(c,sb) for c in invx]),g);tr=s
  for _ in range(self.m-1):s=self.sqp(s,g);tr=self.add(tr,s)
  return len(self.gcd(g,tr))>1,len(self.gcd(g,self.add(tr,[1])))>1,degree

def make(F,k):
 f=f'{F:022x}';assert len(f)==22;return f[:k]+M+f[k:]
def main():
 pairs=[('131','sect131r1','sect131r2'),('113_163','sect113r2','c2pnb163v1'),('193_163','sect193r2','sect163r1')];out=[]
 for family,na,nb in pairs:
  seeds=[S[na],S[nb]];flanks=[int(s.replace(M,''),16) for s in seeds];ks=[s.index(M) for s in seeds];curves=[curve(n) for n in (na,nb)]
  print('PAIR',family,'full XOR',(int(seeds[0],16)^int(seeds[1],16)).bit_count(),'flank XOR',(flanks[0]^flanks[1]).bit_count(),'flanks',[hex(v) for v in flanks],'offsets',[4*k for k in ks],flush=True)
  for c,seed in zip(curves,seeds):
   b=derive(seed,c['m']);b=int(f'{b:0163b}'[::-1],2) if c['name']=='sect163r1' else b;print('CONTROL',c['name'],'b match',b==c['B'],flush=True);assert b==c['B']
  fs=set(range(flanks[0],flanks[0]+17)) if family=='131' else {v+i for v in flanks for i in range(-2,3)}
  for c in curves:
   field=GF(c['Polynomial']);a=c['A'];at=field.tr(a);print('FIELD',c['name'],'trace(a)',at,flush=True)
   for F,k in itertools.product(sorted(fs),sorted(set(ks))):
    seed=make(F,k);b=derive(seed,c['m']);b=int(f'{b:0163b}'[::-1],2) if c['name']=='sect163r1' else b;assert b;r3,t3,d3=field.torsion3(a,b)
    row=dict(family=family,curve=c['name'],m=c['m'],a=hex(a),polynomial=hex(c['Polynomial']),flank=f'{F:022x}',marker_offset=4*k,seed=seed,b=hex(b),published=seed==S[c['name']],trace_a=at,div3=r3,twist_div3=t3,rational_3_x_count=d3,cofactor2_status='reject_3' if r3 else 'unresolved')
    if row['published']:assert r3==(c['Order']*c['Cofactor']%3==0) and t3==((2*((1<<c['m'])+1)-c['Order']*c['Cofactor'])%3==0)
    out.append(row)
   print('DONE',c['name'],flush=True)
 with open(R/'certicom_neighbourhood.csv','w') as f:w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
 for fam,group in itertools.groupby(out,key=lambda r:r['family']):
  rr=list(group);print('RESULT',fam,len(rr),'rejected',sum(r['div3'] for r in rr),'unresolved',sum(not r['div3'] for r in rr),flush=True)
 for r in out:
  if r['family']=='131' and int(r['flank'],16)-int(S['sect131r1'].replace(M,''),16) in (0,1):print('KEY',r['curve'],r['flank'],r['marker_offset'],r['cofactor2_status'],r['published'])
if __name__=='__main__':main()

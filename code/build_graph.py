import csv, hashlib, itertools, collections, pathlib, json, re, subprocess, math
import networkx as nx
import basis
R=pathlib.Path(__file__).parent.parent/'data'
M='4d696e676875615175'; MOD=1<<160

def sha(s):return int.from_bytes(hashlib.sha1((s%MOD).to_bytes(20,'big')).digest(),'big')
def chain(s,l):return ''.join(f'{sha(s+i):0160b}' for i in range(l))
def exp(s,m,prime=False):return int(chain(s,(m+159)//160),2)% (1<<(m-int(prime)))
def rev(x,m):return int(f'{x:0{m}b}'[::-1],2)
def write(name,rows,keys):
 with open(R/name,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
seeds={}; targets={}; sources={}; own=[]
def seed(name,s,m,kind,source,aliases=''):
 assert len(s)==40,(name,s); s=s.lower();seeds[name]={'id':name,'seed':s,'bits':m,'kind':kind,'source':source,'aliases':aliases,'marker_offset':4*s.index(M) if M in s else '', 'flank':s.replace(M,'') if M in s else ''}
def target(name,x,m,kind,source,owner='',prime_mask=False):
 x=int(x,16) if isinstance(x,str) else x
 assert 0<=x<1<<m,(name,m,x)
 targets[name]={'id':name,'value':f'{x:x}','bits':m,'kind':kind,'source':source,'owner':owner,'prime_mask':int(prime_mask)}
# Collapse only exact domain aliases in the requested standard families, not different challenge/standard curves.
std=collections.defaultdict(dict)
for r in csv.DictReader(open(R/'standards_openssl.csv')):
 if r['curve'].startswith(('secp','sect','prime','c2','wap-wsg-idm-wtls','wap-wsg-idm-ecid-wtls')):std[r['curve']][r['parameter']]=r['hex']
std['sect163r2']['Seed']='85e25bfe5c86226cdb12016f7553f9d0e693a268'
groups=collections.defaultdict(list)
for n,d in std.items():groups[tuple(d.get(k) for k in ('Prime','Polynomial','A','B','Order','Cofactor','gx','gy'))].append(n)
for ns in groups.values():
 n=sorted(ns,key=lambda x:(x.startswith('wap'),x))[0]; d=std[n]; aliases=';'.join(x for x in ns if x!=n); p=int(d['Prime'],16) if 'Prime' in d else None;m=p.bit_length() if p else int(d['Polynomial'],16).bit_length()-1
 sd={std[x]['Seed'] for x in ns if 'Seed' in std[x]}; assert len(sd)<=1,(ns,sd); owner=n+':E' if sd else ''
 if sd:seed(owner,sd.pop(),m,'prime' if p else 'binary','OpenSSL 3.5.5 / SEC 2 v1 supplemental B-163',aliases)
 target(n+':b',d['B'],m,'b','OpenSSL',owner if not p else '')
 target(n+':Gx',d['gx'],m,'Gx','OpenSSL')
 if p and int(d['B'],16):target(n+':r',pow(int(d['A'],16),3,p)*pow(pow(int(d['B'],16),2,p),-1,p)%p,m,'r','derived from OpenSSL a,b,p',owner,True)
for line in open(R/'normal_basis.tsv'):
 if line.startswith('#'):continue
 n,m,s,b,x=line.strip().lower().split('|');m=int(m);seed(n+':E',s,m,'binary','X9.62-1998 Annex J.4');target(n+':b',b,m,'b','X9.62-1998 Annex J.4',n+':E');target(n+':Gx',x,m,'Gx','X9.62-1998 Annex J.4')
# challenge raw source values, not conflated with final points
for line in open(R/'challenge.tsv'):
 if line.startswith('#'):continue
 n,m,e,b,p,u,q,v,px,qx=line.strip().split('|');m=int(m);prime=n.startswith('ECCp'); src='Certicom Curves List'
 for role,s,x,k in [('E',e,b,'r' if prime else 'b'),('P',p,u,'Px' if prime else 'Ux'),('Q',q,v,'Qx' if prime else 'Vx')]:
  if s=='-':continue
  name=n+':'+role;seed(name,s,m,'prime' if prime else 'binary',src);target(n+':'+k,x,m,k,src,name,prime)
  assert exp(int(s,16),m,prime)==int(x,16),(n,role,'transcription or derivation mismatch',hex(exp(int(s,16),m,prime)),x)
 if not prime:
  if e=='-':target(n+':b',b,m,'b',src)
  target(n+':Px',px,m,'Px',src);target(n+':Qx',qx,m,'Qx',src)
for line in open(R/'prime_b.tsv'):
 n,b=line.strip().split('|');target(n+':b',b,seeds[n+':E']['bits'],'b','Certicom Curves List')
write('seeds.csv',seeds.values(),list(next(iter(seeds.values()))));write('targets.csv',targets.values(),list(next(iter(targets.values()))))
# All pairs, flag raw small integer differences; separately stripped-flank differences.
pairs=[];near=[];flank=[];edge_edit=[]
for a,b in itertools.combinations(seeds,2):
 s,t=seeds[a],seeds[b]; x,y=int(s['seed'],16),int(t['seed'],16)
 if x>y:a,b,s,t,x,y=b,a,t,s,y,x
 d=y-x; row={'source':a,'target':b,'delta':str(d),'within_256':int(d<=256)};pairs.append(row)
 if d<=256:near.append(row)
 if s['flank'] and t['flank']:
  f,g=s['flank'],t['flank']; diff=int(g,16)-int(f,16)
  if abs(diff)<=256:flank.append({'source':a,'target':b,'delta_flank':diff,'offset_source':s['marker_offset'],'offset_target':t['marker_offset'],'delta_raw':d})
  # Explicit aligned, exact middle run >=60 bits, excluding already small flank neighbours.
  same=''.join('1' if i==j else '0' for i,j in zip(f,g)); best=max(re.finditer('1+',same),key=lambda z:len(z.group()),default=None)
  if best and len(best.group())>=15 and abs(diff)>256:edge_edit.append({'source':a,'target':b,'shared_bits':4*len(best.group()),'start_bit':4*best.start(),'shared_hex':f[best.start():best.end()],'hamming':(int(f,16)^int(g,16)).bit_count()})
write('all_pair_differences.csv',pairs,['source','target','delta','within_256']);write('near_seed_edges.csv',near,['source','target','delta','within_256']);write('flank_edges.csv',flank,['source','target','delta_flank','offset_source','offset_target','delta_raw']);write('edge_edit_matches.csv',edge_edit,['source','target','shared_bits','start_bit','shared_hex','hamming'])
# Verify self derivation using field width and historical reverse on sect163r1 / B163 as secondary check.
# For the NIST pseudorandom binary curves FIPS 186-2/4 give SEED and the SHA-1 output b in the
# Gaussian normal basis and print the polynomial-basis coefficient separately, so the derived value
# is a normal-basis element and must be converted before it can equal the published one.
def converted(t,z,m):
 n=t['id'].split(':')[0]
 if not n.startswith('sect') or m not in basis.ROWS or 'Polynomial' not in std.get(n,{}):return None
 return basis.to_polynomial(z,m,int(std[n]['Polynomial'],16))
for t in targets.values():
 if not t['owner']:continue
 s=seeds[t['owner']]; m=t['bits']; x=int(t['value'],16); z=exp(int(s['seed'],16),m,bool(t['prime_mask']))
 c=converted(t,z,m) if z!=x and rev(z,m)!=x else None
 method='direct' if z==x else 'reverse_bits' if rev(z,m)==x else 'normal_basis' if c==x else 'not_reproduced'
 own.append({'seed':s['id'],'parameter':t['id'],'method':method,'derived':f'{z:x}','published':t['value'],'converted':f'{c:x}' if c is not None else ''})
write('own_derivations.csv',own,['seed','parameter','method','derived','published','converted'])
# Scan each *actual* block chain, without extending arbitrary hundreds of blocks. Full bit windows; mask highest bit only for prime r/coordinates with documented mask.
hits=[];checks=0;chains={}
for a,s in seeds.items():
 n=(s['bits']+159)//160; z=int(s['seed'],16); raw=chain(z,n); chains[a]=raw
 for b,t in targets.items():
  if a.split(':')[0]==b.split(':')[0]:continue
  m=t['bits']; x=int(t['value'],16); xbits=f'{x:0{m}b}'
  if m<64 or m>len(raw):continue
  for k in range(len(raw)-m+1):
   w=raw[k:k+m]; checks+=1
   methods=[]
   if w==xbits:methods.append('exact')
   elif t['prime_mask'] and '0'+w[1:]==xbits:methods.append('clear_msb')
   if t['id']=='sect163r1:b' and w[::-1]==xbits:methods.append('reverse_bits')
   if methods:hits.append({'source_seed':a,'target_parameter':b,'target_seed':t['owner'],'start_bit':k,'width':m,'source_field_bits':s['bits'],'source_chain_used':int(k>=len(raw)-s['bits']),'method':'+'.join(methods),'hex':t['value']})
write('cross_hash_edges.csv',hits,['source_seed','target_parameter','target_seed','start_bit','width','source_field_bits','source_chain_used','method','hex'])
# actual shared SHA-1 inputs between independently published derivations: interval intersection of used bits, not inferred from numerical nearness alone.
block_rows=[]
for a,b in itertools.combinations(seeds,2):
 sa,sb=seeds[a],seeds[b]; xa,xb=int(sa['seed'],16),int(sb['seed'],16); ma,mb=sa['bits'],sb['bits'];na,nb=(ma+159)//160,(mb+159)//160
 for i in range(na):
  for j in range(nb):
   if (xa+i)%MOD != (xb+j)%MOD:continue
   # prime leading cleared bit excludes one from shared unmodified bits
   wa=160 if i else ma-160*(na-1)-int(sa['kind']=='prime');wb=160 if j else mb-160*(nb-1)-int(sb['kind']=='prime')
   block_rows.append({'source':a,'target':b,'source_block':i,'target_block':j,'input':f'{(xa+i)%MOD:040x}','sha1':f'{sha(xa+i):040x}','shared_used_bits':min(wa,wb)})
write('shared_blocks.csv',block_rows,['source','target','source_block','target_block','input','sha1','shared_used_bits'])
# graph of seed roles and cross-derived parameters. Distinguish unconnected roles in full graph; only connected component plot.
G=nx.MultiGraph()
for a,s in seeds.items():G.add_node(a,**s)
for r in near:G.add_edge(r['source'],r['target'],kind='same seed' if r['delta']=='0' else 'integer neighbour',label='Δ='+r['delta'])
for r in flank:
 if int(r['delta_raw'])>256:G.add_edge(r['source'],r['target'],kind='stripped flank',label='flank Δ='+str(r['delta_flank']))
for r in edge_edit:G.add_edge(r['source'],r['target'],kind='edge edit similarity',label=str(r['shared_bits'])+' shared flank bits')
for r in hits:
 b=r['target_seed'] or r['target_parameter'];a=r['source_seed'];
 if b not in G:G.add_node(b,**targets[b]);
 # only include actual used bit windows in primary graph; extended unused leading bits remain in CSV.
 G.add_edge(a,b,kind='hash match',label=str(r['width'])+'-bit '+r['method']+(' (outside used bits)' if not r['source_chain_used'] else ''),target_parameter=r['target_parameter'])
# block sharing also represented even if not full target match (but only >=64 shared bits for figure).
for r in block_rows:
 if r['shared_used_bits']>=64:G.add_edge(r['source'],r['target'],kind='shared block',label=str(r['shared_used_bits'])+' shared hash bits')
nx.write_graphml(G,R/'provenance.graphml')
components=sorted(nx.connected_components(G),key=lambda c:(-len(c),sorted(c)))
write('components.csv',[{'component':i+1,'size':len(c),'node':a} for i,c in enumerate(components) for a in sorted(c)],['component','size','node'])
print('standard names',len(std),'unique domains',len(groups)+4,'challenge curves',sum(1 for l in open(R/'challenge.tsv') if not l.startswith('#')))
print('seeds',len(seeds),'distinct',len({s['seed'] for s in seeds.values()}),'marker',sum(bool(s['flank']) for s in seeds.values()),'distinct marker',len({s['seed'] for s in seeds.values() if s['flank']}),'targets',len(targets),'pairs',len(pairs),'near',len(near),'flank',len(flank),'edit',len(edge_edit),'hash checks',checks,'hits',len(hits),'used hits',sum(r['source_chain_used'] for r in hits),'shared blocks',len(block_rows),'components',[len(c) for c in components])
print('own',collections.Counter(x['method'] for x in own));print('own failures',[x['seed'] for x in own if x['method']=='not_reproduced'])
for r in near:print('NEAR',r['source'],r['target'],r['delta'])
for r in hits:print('HASH',r['source_seed'],r['target_parameter'],r['start_bit'],r['width'],r['method'],r['source_chain_used'])
for r in edge_edit:print('EDIT',r['source'],r['target'],r['shared_bits'])
print('component lists',*[sorted(c) for c in components if len(c)>1],sep='\n')
# Create readable component panels, combine multi-edges and retain evidence classes. No arrows imply chronology.
colors={'same seed':'#244b80','integer neighbour':'#244b80','stripped flank':'#aa6400','edge edit similarity':'#aa6400','hash match':'#00776e','shared block':'#00776e'}
q=lambda s:json.dumps(str(s))
lines=['graph provenance {','graph [bgcolor="white", pad="0.3", nodesep="0.28", ranksep="0.55", fontname="DejaVu Sans", fontsize=16, label="Certicom parameter provenance | non-isolated components\\nBlue: full seed equality / integer proximity   Teal: exact SHA-1 evidence   Amber: stripped-flank similarity\\nUndirected links do not establish chronological ancestry", labelloc=t];','node [shape=box, style="rounded,filled", fillcolor="#f4f7fb", color="#acb8c8", fontname="DejaVu Sans", fontsize=11, margin="0.14,0.08"];','edge [fontname="DejaVu Sans", fontsize=9, color="#666666"];']
for i,c in enumerate(components):
 if len(c)<2:continue
 lines.append(f'subgraph cluster_{i} {{ label="Component {i+1} ({len(c)} roles)"; color="#d4dce5"; style="rounded";')
 for a in sorted(c):
  role=a.split(':')[-1]; lines.append(f'{q(a)} [label={q(a)}, fillcolor="'+('#e9f6f2' if role in ['P','Q'] else '#f4f7fb')+'" ];')
 for a,b in sorted({tuple(sorted((a,b))) for a,b in G.subgraph(c).edges()}):
  ds=list(G.get_edge_data(a,b).values());labs=[]
  for d in ds:
   if d['label'] not in labs:labs.append(d['label'])
  # Prefer exact raw integer edges visually; hash evidence secondary labels.
  cc=colors[ds[0]['kind']]; lines.append(f'{q(a)} -- {q(b)} [label={q(" / ".join(labs))}, color="{cc}", fontcolor="{cc}"];')
 lines.append('}')
lines.append('}');(R/'provenance.dot').write_text('\n'.join(lines))

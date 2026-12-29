import csv, collections, math, pathlib, html, networkx as nx, json
R=pathlib.Path(__file__).parent.parent/'data'; FIG=pathlib.Path(__file__).parent.parent/'figures'
read=lambda x:list(csv.DictReader(open(R/x)))
s={r['id']:r for r in read('seeds.csv')}; near=read('near_seed_edges.csv'); hits=read('cross_hash_edges.csv'); edits=read('edge_edit_matches.csv'); flanks=read('flank_edges.csv')
# Represent the same 160-bit seed once. Exact seed reuse appears as multiple roles within a node.
by=collections.defaultdict(list)
for a,r in s.items():by[r['seed']].append(a)
G=nx.Graph();G.add_nodes_from(by)
for r in near:
 a,b=s[r['source']]['seed'],s[r['target']]['seed'];
 if a!=b:G.add_edge(a,b,label='Δ = '+r['delta'],kind='raw')
# Additional relations use the same seed roles as endpoints; source direction stored in CSV.
for r in hits:
 a=s[r['source_seed']]['seed'];b=s[r['target_seed']]['seed'] if r['target_seed'] else None
 if b and a!=b:
  if not G.has_edge(a,b):G.add_edge(a,b,label='',kind='hash')
  G[a][b].setdefault('hashes',set()).add(r['width']+'-bit hash match')
# 9 groups include isolated seed values with >1 distinct publication role.
comps=sorted([c for c in nx.connected_components(G) if len(c)>1 or any(len(by[x])>1 for x in c)],key=lambda c:(-len(c),sorted(c)))
print('strict components',len(comps),'unique seeds',sum(map(len,comps)), 'roles',sum(len(by[x]) for c in comps for x in c));print('strict unique-value edges',len(G.edges))
# Custom SVG 3 columns x3. Each component has <=2 distinct values; show source roles inside each node, and explicit delta on connecting edge.
W=1500; pw=470; ph=315; top=132; H=top+math.ceil(len(comps)/3)*ph+90
esc=html.escape
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>','<style>text{font-family:Arial,Helvetica,sans-serif;fill:#1c2d41}.title{font-size:33px;font-weight:700}.sub{font-size:18px;fill:#506177}.label{font-size:15px;font-weight:700}.role{font-size:17px;font-weight:600}.hex{font:11px monospace;fill:#42556c}.edge{font-size:15px;font-weight:700;fill:#126f69}.small{font-size:14px;fill:#51657a}</style>']
def txt(x,y,t,cl='small',anchor='start'):parts.append(f'<text x="{x}" y="{y}" class="{cl}" text-anchor="{anchor}">{esc(t)}</text>')
def rect(x,y,w,h,fill,stroke,rad=10):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{fill}" stroke="{stroke}"/>')
txt(28,47,'Certicom seed provenance | exact evidence','title');txt(30,78,'9 connected groups · 21 published seed roles · 15 distinct seed values within groups','sub');txt(30,105,'A box is one 160-bit seed. Multiple roles in a box mean exact reuse. Lines encode numerical proximity, not chronology.','sub')
for i,c in enumerate(comps):
 x=30+(i%3)*490;y=top+(i//3)*ph;rect(x,y,pw,ph-14,'#fff','#cbd5e1');txt(x+15,y+25,f'Group {i+1:02d}','label')
 ss=sorted(c); assert len(ss)<=2
 for j,k in enumerate(ss):
  yy=y+42+j*141 if len(ss)==2 else y+85;h=79 if len(ss)==2 else 100
  rect(x+15,yy,pw-30,h,'#edf4fa','#9bb1c7')
  for n,a in enumerate(sorted(by[k])):txt(x+27,yy+22+n*20,a,'role')
  txt(x+27,yy+h-10,k,'hex')
 if len(ss)==2:
  a,b=ss; dat=G[a][b];xx=x+pw/2;parts.append(f'<line x1="{xx}" y1="{y+121}" x2="{xx}" y2="{y+183}" stroke="#244b80" stroke-width="2"/>');rect(xx-100,y+131,200,22,'#fff','#fff',0);txt(xx,y+147,dat['label'],'edge','middle')
  if dat.get('hashes'):rect(xx-125,y+153,250,22,'#fff','#fff',0);txt(xx,y+169,'; '.join(sorted(dat['hashes'])),'edge','middle')
  hh=[r for r in hits if any(r['source_seed'] in by[z] and r['target_seed'] in by[z] for z in ss)]
  if hh:txt(x+16,y+284,'Within shared seed: '+', '.join(str(w) for w in sorted({int(r['width']) for r in hh}))+'-bit hash match','small')
 else:
  h=[r for r in hits if r['source_seed'] in by[ss[0]] and r['target_seed'] in by[ss[0]]]; widths=sorted({int(r['width']) for r in h});txt(x+15,y+216,'Exact seed reuse'+(' · '+', '.join(map(str,widths))+'-bit hash match' if widths else ''),'edge')
  txt(x+15,y+240,'The direction of historical reuse is unknown.','small')
txt(30,H-47,'Roles: E = curve seed; P and Q = point seeds. SHA-1 edges are verified against published parameters; not evidence of weak keys.','sub');txt(30,H-20,'Source: SEC 2 / X9.62 / WTLS via OpenSSL and standard supplements; Certicom ECC Challenge Curves List. Full witnesses in CSV files.','small');parts.append('</svg>');(FIG/'figure1_exact_provenance.svg').write_text('\n'.join(parts))
# Expanded graph laid out as a 4-column set of component cards (all nonisolated roles).
A=nx.Graph();A.add_nodes_from(s)
for r in near:A.add_edge(r['source'],r['target'],kind='raw',label='Δ='+r['delta'])
for r in hits:
 if r['target_seed'] and not A.has_edge(r['source_seed'],r['target_seed']):A.add_edge(r['source_seed'],r['target_seed'],kind='hash',label=r['width']+'-bit hash')
for r in flanks:
 if int(r['delta_raw'])>256:A.add_edge(r['source'],r['target'],kind='edit',label='flank Δ='+r['delta_flank'])
for r in edits:A.add_edge(r['source'],r['target'],kind='edit',label=r['shared_bits']+'-bit shared flank')
C=sorted([c for c in nx.connected_components(A) if len(c)>1],key=lambda c:(-len(c),sorted(c)))
# Use a separate card with edge list, visually tied to the connected component; full graphML keeps all edges.
W=1500;ph=280;top=115;H=top+math.ceil(len(C)/3)*ph+62
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>','<style>text{font-family:Arial,Helvetica,sans-serif;fill:#1c2d41}.title{font-size:31px;font-weight:700}.sub{font-size:17px;fill:#506177}.label{font-size:15px;font-weight:700}.role{font-size:15px;font-weight:600}.small{font-size:14px;fill:#51657a}</style>']
txt(30,45,'Expanded provenance | exact links and edited-flank families','title');txt(30,75,f'{len(C)} groups · {sum(map(len,C))} connected seed roles · amber lines are structural similarity, not recovered derivation','sub')
for i,c in enumerate(C):
 x=30+i%3*490;y=top+i//3*ph;rect(x,y,470,ph-13,'#fff','#cbd5e1');txt(x+15,y+26,f'Group {i+1:02d}','label');cs=sorted(c); pos={a:(x+235,y+59+j*65) for j,a in enumerate(cs)}
 for j,a in enumerate(cs):
  xx,yy=pos[a];rect(xx-105,yy-15,210,29,'#f2f6fa','#a9bacb');txt(xx,yy+5,a,'role','middle')
 for j,(a,b,d) in enumerate(sorted(((min(u,v),max(u,v),d) for u,v,d in A.subgraph(c).edges(data=True)),key=lambda e:(e[0],e[1],e[2].get('label','')))):
  xx,yy=pos[a];_,zz=pos[b];color='#aa6400' if d['kind']=='edit' else '#244b80'; side=-1 if abs(yy-zz)<100 else 1; lane=xx+side*(120+12*j);end=xx+side*105
  parts.append(f'<path d="M {end} {yy} H {lane} V {zz} H {end}" fill="none" stroke="{color}" stroke-width="1.7"/>')
  # Put label outside/inside lane depending on available space; small text below cards is more legible.
  ly=y+222+j*15 if len(cs)==3 else y+155+j*15
  parts.append(f'<text x="{x+15}" y="{ly}" font-size="12" fill="{color}" style="fill:{color}">{esc(a+" ↔ "+b+": "+d["label"])}</text>')
txt(30,H-28,'Exact comparisons and hash witnesses are in the accompanying CSV and GraphML. Unconnected seeds are retained in the machine-readable graph.','small');parts.append('</svg>');(FIG/'figure2_expanded_provenance.svg').write_text('\n'.join(parts))

import subprocess,shutil
if shutil.which('rsvg-convert'):
    for n in ('figure1_exact_provenance','figure2_expanded_provenance'):
        subprocess.run(['rsvg-convert','-o',str(FIG/(n+'.png')),str(FIG/(n+'.svg'))],check=True)
else:
    print('rsvg-convert not found; SVGs written, PNGs not regenerated')

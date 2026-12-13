import math,json,csv
from pathlib import Path

OUT=Path('work/dimensionamiento');OUT.mkdir(exist_ok=True)
rho=1.18;nu=1.53e-5;eps=.00009
rows=[];paths={};groups={}
def calc(q,a,b):
 v=q/1000/(a*b);dh=2*a*b/(a+b);re=v*dh/nu
 f=.25/math.log10(eps/(3.7*dh)+5.74/re**.9)**2
 return v,dh,re,f,f/dh*rho*v*v/2
def size(q,leaf):
 candidates=[]
 for bi in range(3,17 if not leaf else 10):
  for ai in range(bi,41 if not leaf else 21):
   a,b=ai*.05,bi*.05
   if a/b>3:continue
   v,dh,re,f,r=calc(q,a,b)
   if v<=(4 if leaf else 7.5) and r<=.8:candidates.append((a*b,a/b,a,b,v,dh,re,f,r))
 if not candidates:raise ValueError(q)
 return min(candidates)
def edge(net,name,q,pts,kextra=0,leaf=False,z=0):
 area,ratio,a,b,v,dh,re,f,r=size(q,leaf)
 length=sum(math.dist(x,y) for x,y in zip(pts,pts[1:]))+z
 elbows=max(0,len(pts)-2)+(2 if leaf else 0)
 k=elbows*.30+(.75+.50 if leaf else .10)+.15+kextra
 rec=dict(red=net,tramo=name,Q_Ls=q,L_horizontal_m=length-z,L_vertical_m=z,L_m=length,a_mm=round(a*1000),b_mm=round(b*1000),v_ms=v,Dh_m=dh,Re=re,f_Darcy=f,R_Pam=r,K=k,codos=elbows,dp_recta_Pa=r*length,dp_acc_Pa=k*rho*v*v/2)
 rec['dp_Pa']=rec['dp_recta_Pa']+rec['dp_acc_Pa'];rec['puntos_planta_m']=pts;rec['terminal']=leaf;rows.append(rec)
 return len(rows)-1
def branch(net,rootx,y,targets,prefix,basepath,z=2,leafy=None):
 for sign in [-1,1]:
  tt=sorted([t for t in targets if (t[0]-rootx)*sign>=0],key=lambda t:abs(t[0]-rootx))
  # No target is placed exactly on the root in this layout.
  xx=rootx;pp=basepath.copy()
  for j,(x,name,q) in enumerate(tt):
   remaining=sum(t[2] for t in tt[j:])
   ix=edge(net,f'{prefix}-{sign:+d}-{j+1}',remaining,[(xx,y),(x,y)]);pp=pp+[ix]
   dy=leafy(name) if leafy else (4.5 if y<15 else 29.2)
   leaf=edge(net,name,q,[(x,y),(x,dy)],leaf=True,z=z)
   paths[(net,name)]=pp+[leaf];xx=x

offs=[(0,7.44),(10.84,18.28),(18.4,25.84),(30.34,37.78),(37.9,45.34),(49.84,57.28),(57.4,64.84),(68.24,75.68)]
xs=[(a+b)/2 for a,b in offs]
N=[('L01',702),('L02',674),('L03',674),('C1',668),('C2',668),('L04',674),('L05',674),('L06',704)]
S=[('L07',706),('L08',675),('L09',675),('L10',675),('L11',675),('L12',675),('L13',675),('L14',706)]
tn=[(x,'P2-'+n,q) for x,(n,q) in zip(xs,N) if n.startswith('L')]
ts=[(x,'P2-'+n,q) for x,(n,q) in zip(xs,S)]
assert sum(q for _,_,q in tn+ts)==9564
# Supply: one common connection and two distribution arms, following the drawn axes.
common=edge('S1','S1-00',9564,[(27,-2.2),(27,-.2)])
fn=edge('S1','S1-N0',sum(t[2] for t in tn),[(27,-.2),(27,2)])
fs=edge('S1','S1-S0',sum(t[2] for t in ts),[(27,-.2),(37.8,-.2),(37.8,31.6),(3.72,31.6)])
# South root at first room: use root just upstream to avoid coincident branch duplication.
branch('S1',27,2,tn,'S1N',[common,fn])
branch('S1',3.70,31.6,ts,'S1S',[common,fs])
# Return: add flow from each room, use the same tree in reverse for pressure sums.
rn=[(x,n,q-182) for x,n,q in tn];rs=[(x,n,q-182) for x,n,q in ts]
assert sum(t[2] for t in rn+rs)==7016
r0=edge('R1','R1-00',7016,[(24.5,-3.7),(39.8,-3.7)])
rnn=edge('R1','R1-N0',sum(t[2] for t in rn),[(39.8,-3.7),(39.8,7.7)])
rss=edge('R1','R1-S0',sum(t[2] for t in rs),[(39.8,-3.7),(39.8,25.4),(3.70,25.4)])
branch('R1',39.8,7.7,rn,'R1N',[r0,rnn],leafy=lambda n:6.0)
branch('R1',3.70,25.4,rs,'R1S',[r0,rss],leafy=lambda n:27)
# Exhaust chains to east, 182 L/s each lab, 3 m high discharge connection.
for net,tt,y in [('EX-LN',tn,9.3),('EX-LS',ts,24)]:
 feed=edge(net,net+'-00',len(tt)*182,[(74,y),(74,y)],z=3,kextra=1)
 branch(net,74,y,[(x,n,182) for x,n,q in tt],net,[feed],leafy=lambda n:y-1,z=2)
# Computer rooms: two P2 rooms plus two downfeeds. End connection geometry follows plotted shafts.
comp=[(34.06,'P2-C1',668),(41.62,'P2-C2',668),(28.8,'P1-C1',781),(47,'P1-C2',781)]
s20=edge('S2','S2-00',2898,[(32.5,-2.2),(32.5,3.7)])
def computer_tree(net,root,y,base):
 for sign in [-1,1]:
  tt=sorted([t for t in comp if (t[0]-root)*sign>0],key=lambda t:abs(t[0]-root));xx=root;pp=base.copy()
  for j,(x,n,q) in enumerate(tt):
   ix=edge(net,f'{net}-{sign:+d}-{j+1}',sum(t[2] for t in tt[j:]),[(xx,y),(x,y)]);pp=pp+[ix]
   if n.startswith('P1'):
    cx=19.84 if n.endswith('C1') else 55.84
    points=[(x,y),(x,10),(x,6.2 if net=='S2' else 7.6),(cx,6.2 if net=='S2' else 7.6)]
    # Floors occupy different elevation planes; the repeated projection is not a backtracking duct.
    leaf=edge(net,n,q,points,leaf=True,z=6)
   else:leaf=edge(net,n,q,[(x,y),(x,y+1)],leaf=True,z=2)
   paths[(net,n)]=pp+[leaf];xx=x
computer_tree('S2',32.5,3.7,[s20])
r20=edge('R2','R2-00',2898,[(34.5,-2.2),(34.5,5.1),(43,5.1)])
computer_tree('R2',43,5.1,[r20])
for net in ['EX-S1','EX-S2']:
 ix=edge(net,net+'-01',315,[(0,0),(0,7)],leaf=True,z=6,kextra=1)
 paths[(net,net)]=[ix]

checks=[]
for (net,n),inds in paths.items():
 fr=sum(rows[i]['dp_recta_Pa'] for i in inds);acc=sum(rows[i]['dp_acc_Pa'] for i in inds)
 terminal=70 if net.startswith('S') else 30 if net.startswith('R') else 50
 checks.append(dict(red=net,terminal=n,L_m=sum(rows[i]['L_m'] for i in inds),recta_Pa=fr,accesorios_Pa=acc,terminal_Pa=terminal,total_Pa=fr+acc+terminal,tramos=' > '.join(rows[i]['tramo'] for i in inds)))
crit={net:max([p for p in checks if p['red']==net],key=lambda r:r['total_Pa']) for net in set(p['red'] for p in checks)}
# Highest supply + return path in the same zone, not sum of all branches.
fan=[]
for n in ['1','2']:
 pairs=[]
 for (net,room),inds in paths.items():
  if net!='S'+n:continue
  ps=next(p for p in checks if p['red']==net and p['terminal']==room)
  pr=next(p for p in checks if p['red']=='R'+n and p['terminal']==room)
  pairs.append((ps['total_Pa']+pr['total_Pa'],room,ps,pr))
 total,room,ps,pr=max(pairs)
 # Outside-air/relief connection pressure budget on intake side, conservative added to whole circuit.
 external=total+50
 fan.append(dict(UTA='UTA-0'+n,zona=room,suministro_Pa=ps['total_Pa'],retorno_Pa=pr['total_Pa'],toma_alivio_Pa=50,externa_Pa=external,filtros_Pa=150,bateria_Pa=200,silenciador_Pa=60,total_presupuesto_Pa=external+410))
for name,data in [('tramos',rows),('caminos',checks),('ventiladores',fan)]:
 with (OUT/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as h:
  w=csv.DictWriter(h,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
(OUT/'calculo.json').write_text(json.dumps(dict(tramos=rows,caminos=checks,criticos=crit,ventiladores=fan),ensure_ascii=False,indent=2),encoding='utf-8')

tex=[r'\begingroup\scriptsize\setlength{\tabcolsep}{3pt}',r'\begin{longtable}{llrrrrrr}',r'\caption{Dimensionamiento por tramo. Dimensiones interiores; pérdidas de presión total.}\label{tab:ductos_tramos}\\',r'\toprule',r'Red & Tramo & $Q$ & $L$ & $a\times b$ & $v$ & $\Delta p_f$ & $\Delta p_K$ \\',r' & & L/s & m & mm & m/s & Pa & Pa \\ \midrule',r'\endfirsthead',r'\toprule Red & Tramo & $Q$ & $L$ & $a\times b$ & $v$ & $\Delta p_f$ & $\Delta p_K$ \\ \midrule',r'\endhead',r'\bottomrule\endfoot']
for r in rows:
 tex.append(f"{r['red']} & {r['tramo']} & {r['Q_Ls']:.0f} & {r['L_m']:.1f} & ${r['a_mm']}\\times {r['b_mm']}$ & {r['v_ms']:.2f} & {r['dp_recta_Pa']:.1f} & {r['dp_acc_Pa']:.1f} \\\\")
tex+=[r'\end{longtable}',r'\endgroup']
(OUT/'tramos_ductos.tex').write_text('\n'.join(tex)+'\n',encoding='utf-8')
print(json.dumps(dict(ntramos=len(rows),max_R=max(r['R_Pam'] for r in rows),ventiladores=fan,criticos=crit),indent=2,ensure_ascii=False))

// Research only. Node.js: node replay.mjs Main.jsonl XTRA.jsonl main-ledger.jsonl xtra-ledger.jsonl
// First two inputs are E0045 archives pinned at b8ed920508cd872564664e91a9ac5acc148cebf1; last two are canonical 56-row ledgers at 63241b9d5dabfd70da24c1e19e7ccdfe09079331.
import {readFileSync} from 'node:fs';
function run(lanes){
 const N=2118760,eps=1e-14,range=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((s,x)=>s+x,0),C=(n,k)=>{if(k<0||k>n)return 0;let z=1;for(let i=1;i<=k;i++)z=z*(n-i+1)/i;return Math.round(z)},check=(x,m)=>{if(!x)throw Error(m)},over=(a,b)=>a.filter(n=>b.includes(n)).length;
 const template=[];for(const seed of [[0,1,2,4,8],[0,1,5,10,12],[0,4,5,6,11],[0,7,8,9,10],[4,6,8,10,12]]){let b=seed;while(!template.some(x=>x.join()===b.join())){template.push(b);b=b.map(i=>i<12?4*Math.floor(i/4)+(i+1)%4:i).sort((a,b)=>a-b)}}template.push([0,1,6,9,13],[0,2,5,7,13]);check(template.length===20,"template");for(let i=0;i<20;i++)for(let j=0;j<i;j++)check(over(template[i],template[j])<=2,"overlap");
 const pop=n=>{let s=0;while(n){n&=n-1;s++}return s},blocks=template.map(l=>sum(l.map(i=>1<<i))),options=range(1<<14).map(mask=>{const hist=Array(6).fill(0);for(const b of blocks)hist[pop(mask&b)]++;return {mask,k:pop(mask),hist}});
 const labels=range(14).map(i=>template.map((l,j)=>l.includes(i)?1<<j:0).reduce((s,x)=>s|x,0));
 check(new Set(labels).size===14,"label signatures");
 function neighborhood(lines){const m=new Map();for(const l of lines){m.set(l.join(),l);for(let j=0;j<5;j++)for(let n=1;n<=50;n++)if(!l.includes(n)){const w=l.filter((_,i)=>i!==j).concat(n).sort((a,b)=>a-b);m.set(w.join(),w)}}return [...m.values()]}
 function measure(lines,G,p){const u=neighborhood(lines);check(u.length===4520,"packing coverage");return {p4:sum(u.map(l=>p[l.filter(n=>G.has(n)).length])),p5:sum(lines.map(l=>p[l.filter(n=>G.has(n)).length]))}}
 const byGame={};
 for(const {game,records,rows} of lanes){
 check(rows.length===56&&records.length===48,"cutoff");let details=[];
 for(const [i,rec] of records.entries()){
  const target=rows[i+8];check(rec.t===i+9&&rec.date===target.draw_date&&rec.win.join()===target.main_numbers.join(),"target mismatch");
  const G=new Set(rec.group),g=G.size,q=rec.q;check(G.size===rec.group.length&&q.length===6&&Math.abs(sum(q)-1)<1e-12,"q");
  const p=q.map((x,r)=>{const z=C(g,r)*C(50-g,5-r);if(!z){check(Math.abs(x)<eps,"impossible class");return 0}return x/z});check(Math.abs(sum(p.map((x,r)=>x*C(g,r)*C(50-g,5-r)))-1)<1e-12,"normalization");
  const f4=range(6).map(r=>{if(r>g||5-r>50-g)return 0;const same=1+r*(g-r)+(5-r)*(50-g-(5-r)),down=r*(50-g-(5-r)),up=(5-r)*(g-r);check(same+down+up===226,"ball count");return same*p[r]+down*(p[r-1]||0)+up*(p[r+1]||0)});
  const feasible=range(6).filter(r=>r<=g&&5-r<=50-g),upper4=Math.min(1,20*Math.max(...feasible.map(r=>f4[r]))),upper5=Math.min(1,20*Math.max(...feasible.map(r=>p[r])));
  const baseline=rec.plans.exchangeable["14"],numbers=baseline.pool;check(numbers.length===14&&new Set(numbers).size===14,"pool");
  const mapping=labels.map(sig=>numbers.find(n=>baseline.lines.reduce((s,l,j)=>s|(l.includes(n)?1<<j:0),0)===sig));check(mapping.every(n=>n!==undefined)&&new Set(mapping).size===14,"mapping");
  const mapped=template.map(l=>l.map(j=>mapping[j]).sort((a,b)=>a-b));check(mapped.every((l,j)=>l.join()===baseline.lines[j].join()),"archive template");
  const bm=sum(mapping.map((n,j)=>G.has(n)?1<<j:0)),value=(opt,law)=>sum(opt.hist.map((h,r)=>h*law[r])),b4=value(options[bm],f4),b5=value(options[bm],p);
  check(Math.abs(b4-baseline.p4)<eps&&Math.abs(b5-baseline.p5)<eps,"archive masses");
  let best=options[bm],v4=b4,v5=b5;
  for(const o of options){if(o.k>g||14-o.k>50-g)continue;const a=value(o,f4),b=value(o,p);if(a>v4+eps||(Math.abs(a-v4)<=eps&&(b>v5+eps||(Math.abs(b-v5)<=eps&&(pop(o.mask^bm)<pop(best.mask^bm)||(pop(o.mask^bm)===pop(best.mask^bm)&&o.mask<best.mask)))))){best=o;v4=a;v5=b}}
  check(v4<=upper4+eps&&v5<=upper5+eps&&v4>=b4-eps,"bound");
  const next=mapping.map((n,j)=>((best.mask>>j)&1)===+G.has(n)?n:null),used=new Set(next.filter(n=>n!==null));
  const priority=numbers.concat(range(50).map(n=>n+1).filter(n=>!numbers.includes(n)));
  for(let j=0;j<14;j++)if(next[j]===null){const n=priority.find(n=>!used.has(n)&&+G.has(n)===((best.mask>>j)&1));check(n!==undefined,"assignment");next[j]=n;used.add(n)}
  const lines=template.map(l=>l.map(j=>next[j]).sort((a,b)=>a-b));const a=measure(lines,G,p),b=measure(baseline.lines,G,p),e=measure(rec.plans.E0039["14"].lines,G,p);
  check(Math.abs(a.p4-v4)<eps&&Math.abs(a.p5-v5)<eps&&Math.abs(b.p4-b4)<eps&&Math.abs(b.p5-b5)<eps,"enumeration check");
  const score=ls=>({best:Math.max(...ls.map(l=>over(l,target.main_numbers))),n4:ls.filter(l=>over(l,target.main_numbers)>=4).length,n5:ls.filter(l=>over(l,target.main_numbers)===5).length});const bs=score(baseline.lines),as=score(lines),es=score(rec.plans.E0039["14"].lines);
  check(bs.best===rec.outcomes.exchangeable["14"].best&&bs.n4===rec.outcomes.exchangeable["14"].n4,"archive score");
  details.push({date:rec.date,groupSize:g,baselineMask:bm,optimalMask:best.mask,baseline:b,optimized:a,e0039:e,upper4,upper5,ratio4:a.p4/upper4,delta4:a.p4-b.p4,delta5:a.p5-b.p5,remaining4:upper4-a.p4,baselineScore:bs,optimizedScore:as,e0039Score:es,lines});
 }
 const mean=k=>sum(details.map(k))/details.length,scoreSummary=k=>({fourPlus:details.filter(d=>d[k].best>=4).length,exactFive:details.filter(d=>d[k].best===5).length});
 byGame[game]={summary:{targets:details.length,changedMasks:details.filter(d=>d.optimalMask!==d.baselineMask).length,improved4:details.filter(d=>d.delta4>eps).length,baseline4:mean(d=>d.baseline.p4),optimized4:mean(d=>d.optimized.p4),e0039CommonLaw4:mean(d=>d.e0039.p4),meanGain4:mean(d=>d.delta4),maxGain4:Math.max(...details.map(d=>d.delta4)),minRatio4:Math.min(...details.map(d=>d.ratio4)),meanRemaining4:mean(d=>d.remaining4),maxRemaining4:Math.max(...details.map(d=>d.remaining4)),meanGain5:mean(d=>d.delta5),baseline:scoreSummary("baselineScore"),optimized:scoreSummary("optimizedScore"),e0039:scoreSummary("e0039Score")},details};
 }
 return {template,uniform:{states:4520,prob4:4520/N,prob5:20/N},byGame};
}
const args=process.argv.slice(2);if(args.length!==4)throw Error('Expected four JSONL paths');
const read=p=>readFileSync(p,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const results=run(['Main','XTRA'].map((game,i)=>({game,records:read(args[i]),rows:read(args[i+2])})));console.log(JSON.stringify(results,null,2));

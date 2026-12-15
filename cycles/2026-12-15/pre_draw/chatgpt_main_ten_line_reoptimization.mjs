// Research only. node replay.mjs canonical-main.jsonl original-freeze.json
import {readFileSync} from 'node:fs';
function run(rows,old){
 const N=50,U=2118760,eps=1e-16,nums=Array.from({length:N},(_,i)=>i+1),sum=a=>a.reduce((s,x)=>s+x,0),check=(b,m)=>{if(!b)throw Error(m)};
 check(rows.length===56&&rows.at(-1).draw_date==="2026-12-11"&&rows.every((r,i)=>r.draw_id===i+1&&r.main_numbers.length===5&&r.main_numbers.every((n,j)=>n>=1&&n<=50&&(!j||n>r.main_numbers[j-1]))),"ledger");
 function priority(seed){
  let mt=new Uint32Array(624);mt[0]=19650218;
  for(let i=1;i<624;i++)mt[i]=(Math.imul(mt[i-1]^(mt[i-1]>>>30),1812433253)+i)>>>0;
  let i=1;for(let k=0;k<624;k++){mt[i]=((mt[i]^Math.imul(mt[i-1]^(mt[i-1]>>>30),1664525))+seed)>>>0;i++;if(i>=624){mt[0]=mt[623];i=1}}
  for(let k=0;k<623;k++){mt[i]=((mt[i]^Math.imul(mt[i-1]^(mt[i-1]>>>30),1566083941))-i)>>>0;i++;if(i>=624){mt[0]=mt[623];i=1}}
  mt[0]=0x80000000;let pos=624;
  function word(){if(pos===624){for(let j=0;j<624;j++){let x=(mt[j]&0x80000000)|(mt[(j+1)%624]&0x7fffffff);mt[j]=mt[(j+397)%624]^(x>>>1)^((x&1)?0x9908b0df:0)}pos=0}let x=mt[pos++];x^=x>>>11;x^=(x<<7)&0x9d2c5680;x^=(x<<15)&0xefc60000;x^=x>>>18;return x>>>0}
  function below(n){let k=32-Math.clz32(n),r;do{r=word()>>>(32-k)}while(r>=n);return r}
  let pool=nums.slice(),out=[];for(let j=0;j<N;j++){let k=below(N-j);out.push(pool[k]);pool[k]=pool[N-j-1]}return out
 }
 function elementary(w,d){let e=[1,...Array(d).fill(0)];for(let x of w)for(let j=d;j>0;j--)e[j]+=x*e[j-1];return e[d]}
 function model(w){let z=elementary(w,5);return {w,z,m:w.map((v,i)=>v*elementary(w.filter((_,j)=>i!==j),4)/z)}}
 function prob(m,l){return l.reduce((p,n)=>p*m.w[n-1],1)/m.z}
 const count=Array(N).fill(0);let logs=[Math.log(.8),Math.log(.1),Math.log(.1)],odds=0,F;
 for(let t=1;t<=rows.length;t++){
  for(let n of rows[t-1].main_numbers)count[n-1]++;
  if(t<5)continue;
  let recent=nums.map(n=>rows.slice(t-5,t).filter(r=>r.main_numbers.includes(n)).length);
  let simple=[model(nums.map(()=>1)),model(count.map(x=>1+x/10)),model(recent.map(x=>1+x/10))];
  let max=Math.max(...logs),raw=logs.map(x=>Math.exp(x-max)),s=sum(raw),mix=[.5+.5*raw[0]/s,.5*raw[1]/s,.5*raw[2]/s];
  let pri=priority(20260905+t),rank=m=>pri.slice().sort((a,b)=>Math.round(m[b-1]*1e14)-Math.round(m[a-1]*1e14));
  let core=new Set(rank(nums.map(n=>sum(simple.map((m,i)=>mix[i]*m.m[n-1])))).slice(0,13));
  let tilt=model(simple[2].w.map((x,i)=>x*(core.has(i+1)?.8:1))),share=1/(1+Math.exp(-odds)),parts=[simple[2],tilt],shares=[1-share,share],marg=nums.map(n=>sum(parts.map((m,i)=>shares[i]*m.m[n-1]))),ranking=rank(marg);
  if(t===rows.length){F={parts,shares,marg,ranking,core:[...core].sort((a,b)=>a-b),priority:pri};break}
  let actual=rows[t].main_numbers;logs=logs.map((v,i)=>v+Math.log(prob(simple[i],actual)));odds+=Math.log(prob(tilt,actual)/prob(simple[2],actual));
 }
 check(Math.abs(F.shares[1]-old.adaptive_tilt_share)<1e-12&&F.ranking.slice(0,14).sort((a,b)=>a-b).join()===old.k14.join(),"frozen field mismatch");
 const P=l=>sum(F.parts.map((m,j)=>F.shares[j]*prob(m,l)));
 const W=F.parts.map(m=>F.priority.map(n=>m.w[n-1])),total=W.map(sum),coef=F.parts.map((m,j)=>F.shares[j]/m.z);
 const bitsL=F.priority.map(n=>n<=32?1<<(n-1):0),bitsH=F.priority.map(n=>n>32?1<<(n-33):0);
 // All legal centers in the original seeded tie order. Exact single-ball mass using product-law replacement identity.
 const masses=new Float64Array(U),atoms=new Float64Array(U),lo=new Uint32Array(U),hi=new Uint32Array(U),codes=new Uint32Array(U);
 let ix=0;const top=[];
 for(let a=0;a<46;a++)for(let b=a+1;b<47;b++)for(let c=b+1;c<48;c++)for(let d=c+1;d<49;d++)for(let e=d+1;e<50;e++){
  let ball=0,atom=0;
  for(let j=0;j<2;j++){let w=W[j],v=w[a]*w[b]*w[c]*w[d]*w[e]*coef[j];atom+=v;ball+=v*(1+(total[j]-w[a]-w[b]-w[c]-w[d]-w[e])*(1/w[a]+1/w[b]+1/w[c]+1/w[d]+1/w[e]))}
  masses[ix]=ball;atoms[ix]=atom;lo[ix]=bitsL[a]|bitsL[b]|bitsL[c]|bitsL[d]|bitsL[e];hi[ix]=bitsH[a]|bitsH[b]|bitsH[c]|bitsH[d]|bitsH[e];codes[ix]=a|(b<<6)|(c<<12)|(d<<18)|(e<<24);
  if(top.length<10||ball>top.at(-1)){top.push(ball);top.sort((x,y)=>y-x);if(top.length>10)top.pop()}
  ix++;
 }
 check(ix===U,"enumeration count");
 function pop(v){v=v-((v>>>1)&0x55555555);v=(v&0x33333333)+((v>>>2)&0x33333333);return (((v+(v>>>4))&0x0f0f0f0f)*0x01010101)>>>24}
 function decode(i){return [0,6,12,18,24].map(s=>F.priority[(codes[i]>>>s)&63]).sort((a,b)=>a-b)}
 // Greedy packing: among all 2,118,760 centers, best disjoint radius-one ball, exact mass tie-break.
 const selected=[];
 for(let t=0;t<10;t++){
  let best=-1,bestB=-1,bestA=-1;
  for(let i=0;i<U;i++){
   const b=masses[i],a=atoms[i];if(b<bestB-eps||Math.abs(b-bestB)<=eps&&a<=bestA+eps)continue;
   let ok=true;for(let j of selected)if(pop(lo[i]&lo[j])+pop(hi[i]&hi[j])>2){ok=false;break}
   if(ok){best=i;bestB=b;bestA=a}
  }
  check(best>=0,"no candidate");selected.push(best)
 }
 function measure(lines){let covered=new Map(),exact=0,maxOverlap=0;
  for(let i=0;i<lines.length;i++){let l=lines[i];exact+=P(l);for(let j=0;j<i;j++)maxOverlap=Math.max(maxOverlap,l.filter(n=>lines[j].includes(n)).length);covered.set(l.join(),l);for(let j=0;j<5;j++)for(let n=1;n<=50;n++)if(!l.includes(n)){let w=l.filter((_,k)=>k!==j).concat(n).sort((a,b)=>a-b);covered.set(w.join(),w)}}
  return {states:covered.size,maxOverlap,model4:sum([...covered.values()].map(P)),model5:exact,null4:covered.size/U,null5:lines.length/U};
 }
 const chosen=selected.map(i=>decode(i)),metrics=measure(chosen),old10=measure(old.slates.slice(0,10).map(x=>x.main)),old20=measure(old.slates.map(x=>x.main)),upper=sum(top);
 check(metrics.states===2260&&metrics.maxOverlap<=2&&Math.abs(metrics.model4-sum(selected.map(i=>masses[i])))<1e-13&&metrics.model4<=upper+1e-13,"certificate");
 // Preserve original seeded PB sequence, unrelated to main probability.
 const prior=rows.at(-1).main_numbers,slates=chosen.map((l,i)=>({rank:i+1,main:l,powerball:old.slates[i].powerball,hlr:l.map((n,j)=>n<prior[j]?"L":n>prior[j]?"H":"R").join(""),p4:masses[selected[i]],p5:atoms[selected[i]]}));
 const used=new Set(slates.map(x=>x.main.join()+"/"+x.powerball));
 return {method:"E0042 reconstructed exactly; full 50-coordinate enumeration; greedy maximum ball mass with disjoint neighborhoods (intersection <=2), exact-five atom as tie-break, original seeded coordinate order, tolerance 1e-16; same original PB sequence; no forced or forbidden identities; not a proof of weighted global optimum unless gap closes",sourceThrough:rows.at(-1).draw_date,components:F.parts.map((m,i)=>({share:F.shares[i],weights:m.w,normalizer:m.z})),priority:F.priority,ranking:F.ranking,marginals:F.marg,slates,metrics,old10,old20,upper4:upper,gap:upper-metrics.model4,ratio:metrics.model4/upper,exposure:Object.fromEntries(nums.filter(n=>chosen.some(l=>l.includes(n))).map(n=>[n,chosen.filter(l=>l.includes(n)).length])),researchOnlyOriginal:old.slates.filter(x=>!used.has(x.main.join()+"/"+x.powerball))};
}
const [ledger,original]=process.argv.slice(2);console.log(JSON.stringify(run(readFileSync(ledger,'utf8').trim().split(/\r?\n/).map(JSON.parse),JSON.parse(readFileSync(original,'utf8'))),null,2));

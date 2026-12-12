// Prefix-only adapter of PR #11 replay.mjs (git blob e25bb1b6).
// Shared functions and field calculations copied verbatim from lines 7-29, 34-38, 42-46.
// Removed the oracle pool, online comparator and outcome evaluation.
import {createInterface} from 'node:readline';
const N=1287,T=2118760,U=Array.from({length:50},(_,i)=>i+1),cuts=[200,100,50,20];function comb(n,k){if(k<0||k>n)return 0;let a=1;for(let j=1;j<=k;j++)a=a*(n-j+1)/j;return a}function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}const idx=[];for(let a=0;a<9;a++)for(let b=a+1;b<10;b++)for(let c=b+1;c<11;c++)for(let d=c+1;d<12;d++)for(let e=d+1;e<13;e++)idx.push([a,b,c,d,e]);if(idx.length!==N)throw Error("bad K13");

// Johnson geometry on abstract labels. No winner information in portfolio selection.
const masks=idx.map(a=>a.reduce((m,j)=>m|(1<<j),0)),maskMap=new Map(masks.map((v,i)=>[v,i]));
const nb=masks.map(m=>{let a=[maskMap.get(m)];for(let j=0;j<13;j++)if(m&(1<<j))for(let k=0;k<13;k++)if(!(m&(1<<k)))a.push(maskMap.get(m^(1<<j)^(1<<k)));return a});
if(nb.some(a=>a.length!==41||new Set(a).size!==41))throw Error("neighborhood");
function greedy(q,exactBonus=0,forced=[]){
 let chosen=[],used=new Uint8Array(N),covered=new Uint8Array(N),gain=Float64Array.from(nb,a=>a.reduce((s,i)=>s+q[i],0));
 function add(i){if(used[i])throw Error("duplicate");used[i]=1;chosen.push(i);for(let w of nb[i])if(!covered[w]){covered[w]=1;for(let j of nb[w])gain[j]-=q[w]}}
 for(let i of forced)add(i);
 while(chosen.length<20){let best=-1,bv=-Infinity;for(let i=0;i<N;i++)if(!used[i]){let v=gain[i]+exactBonus*q[i];if(v>bv+1e-12){best=i;bv=v}}add(best)}
 return chosen;
}
const uniform=new Float64Array(N).fill(1/N),pure=greedy(uniform);
if(new Set(pure.flatMap(i=>nb[i])).size!==788)throw Error("Johnson baseline mismatch");
const feat=a=>[a.reduce((s,n)=>s+n%10,0),a.reduce((s,n)=>s+n,0),a[4]-a[0]];let nc=[new Float64Array(46),new Float64Array(251),new Float64Array(50)];for(let a=1;a<=46;a++)for(let b=a+1;b<=47;b++)for(let c=b+1;c<=48;c++)for(let d=c+1;d<=49;d++)for(let e=d+1;e<=50;e++){nc[0][a%10+b%10+c%10+d%10+e%10]++;nc[1][a+b+c+d+e]++;nc[2][e-a]++}if(nc.some(a=>a.reduce((s,v)=>s+v,0)!==T))throw Error("bad null");
const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
function pct(x){let order=Array.from({length:N},(_,i)=>i).sort((a,b)=>x[a]-x[b]||a-b),out=new Float64Array(N);for(let s=0;s<N;){let e=s+1;while(e<N&&Math.abs(x[order[e]]-x[order[s]])<=1e-12)e++;let v=(s+e-1)/2/(N-1);for(let i=s;i<e;i++)out[order[i]]=v;s=e}return out}
function eig(L){let n=50,A=L.map(a=>a.slice()),V=Array.from({length:n},(_,i)=>Float64Array.from({length:n},(_,j)=>+(i===j)));for(let it=0;it<28;it++){let mx=0;for(let p=0;p<n-1;p++)for(let q=p+1;q<n;q++){let apq=A[p][q];mx=Math.max(mx,Math.abs(apq));if(Math.abs(apq)<=1e-11)continue;let app=A[p][p],aqq=A[q][q],tau=(aqq-app)/(2*apq),t=tau===0?1:Math.sign(tau)/(Math.abs(tau)+Math.sqrt(1+tau*tau)),c=1/Math.sqrt(1+t*t),s=t*c;for(let k=0;k<n;k++){if(k!==p&&k!==q){let a=A[k][p],b=A[k][q];A[k][p]=A[p][k]=c*a-s*b;A[k][q]=A[q][k]=s*a+c*b}let a=V[k][p],b=V[k][q];V[k][p]=c*a-s*b;V[k][q]=s*a+c*b}A[p][p]=c*c*app-2*s*c*apq+s*s*aqq;A[q][q]=s*s*app+2*s*c*apq+c*c*aqq;A[p][q]=A[q][p]=0}if(mx<=1e-11)break}let all=U.map(n=>n-1).sort((a,b)=>A[a][a]-A[b][b]),take=all.filter(i=>A[i][i]>1e-8).slice(0,3);for(let i of all)if(take.length<3&&!take.includes(i))take.push(i);return V.map(a=>take.map(i=>a[i]))}
function spectral(count,pair,t){let A=Array.from({length:50},()=>new Float64Array(50));for(let i=0;i<50;i++)for(let j=i+1;j<50;j++)A[i][j]=A[j][i]=Math.max(0,Math.log((pair[(i+1)*51+j+1]+.5)*t/((count[i+1]+1)*(count[j+1]+1))));let D=A.map(a=>a.reduce((s,v)=>s+v,0));let L=A.map((a,i)=>a.map((v,j)=>i===j?1:v>0?-v/Math.sqrt(D[i]*D[j]):0));let E=eig(L),S=new Float64Array(2601);for(let a=1;a<=50;a++)for(let b=a+1;b<=50;b++)S[a*51+b]=-Math.hypot(...E[a-1].map((v,j)=>v-E[b-1][j]));return S}
const patterns=[];for(let h=0;h<=5;h++)for(let w=0;w<=5-h;w++)patterns.push([h,w,5-h-w]);function fcp(hist){let ob=new Float64Array(36),ex=new Float64Array(36);for(let t=5;t<hist.length;t++){let c=new Int32Array(51);for(let a of hist.slice(t-5,t))for(let n of a)c[n]++;let size=[0,0,0],b=[0,0,0],cl=n=>c[n]>=2?0:c[n]===1?1:2;for(let n of U)size[cl(n)]++;for(let n of hist[t])b[cl(n)]++;ob[b[0]*6+b[1]]++;for(let [h,w,k] of patterns)ex[h*6+w]+=comb(size[0],h)*comb(size[1],w)*comb(size[2],k)/T}return ob.map((v,i)=>Math.log((v+5)/(ex[i]+5)))}
function normalized(s){let max=Math.max(...s),a=s.map(v=>Math.exp(v-max)),z=a.reduce((x,y)=>x+y,0);return a.map(v=>v/z)}
function assemble({hist,pool,g}) {
 const t=hist.length;
 let prev=hist.at(-1),pf=feat(prev),counts=new Int32Array(51),rc=new Int32Array(51),pair=new Int32Array(2601),pl=new Int32Array(2601).fill(-999);for(let [i,a] of hist.entries()){for(let n of a){counts[n]++;if(i>=t-5)rc[n]++}for(let j=0;j<5;j++)for(let k=j+1;k<5;k++){let p=a[j]*51+a[k];pair[p]++;pl[p]=i}}
 let S=spectral(counts,pair,t),W=new Float64Array(2601);for(let a=1;a<=50;a++)for(let b=a+1;b<=50;b++){let p=a*51+b;if(pair[p]<2||t-pl[p]>3)continue;let dset=new Set(),add=(x,y)=>{if(x>=1&&y<=50&&x<y)dset.add(x*51+y)};for(let d=1;d<=3;d++){if(g){add(a+d,b+d);add(a-d,b-d)}else{add(a+d,b);add(a,b-d)}}if(!dset.size)dset.add(p);for(let q of dset)W[q]+=(pair[p]-1)/dset.size}
 let Q=new Float64Array(132651),M=W.reduce((s,v)=>s+v,0),qt=0;for(let a=1;a<=50;a++)for(let b=a+1;b<=50;b++)for(let c=b+1;c<=50;c++){let x=W[a*51+b],y=W[a*51+c],z=W[b*51+c],v=x*y+x*z+y*z;Q[(a*51+b)*51+c]=v;qt+=v}
 let delta=nc.map((n,j)=>{let ex=new Float64Array(n.length),ob=new Float64Array(n.length);for(let i=1;i<t;i++){let p=feat(hist[i-1])[j],q=feat(hist[i])[j];ob[Math.abs(p-q)]++;for(let v=0;v<n.length;v++)ex[Math.abs(v-p)]+=n[v]/T}return ob.map((v,k)=>ex[k]>0?Math.log((v+20*ex[k]/(t-1))/(t-1+20)/(ex[k]/(t-1))):0)});
 let hlookup=prev.map((p,j)=>{let p0=[0,0,0];for(let x=1;x<=50;x++)p0[Math.sign(x-p)+1]+=comb(x-1,j)*comb(50-x,4-j)/T;let seq=hist.slice(1).map((a,i)=>Math.sign(a[j]-hist[i][j])+1);function run(i){if(i<0||seq[i]===1)return 0;let r=1;while(i-r>=0&&seq[i-r]===seq[i])r++;return r}let rr=run(seq.length-1);if(!rr)return [0,0,0];let ex=[],pool=[];for(let i=0;i<seq.length;i++)if(run(i-1)>0&&seq[i]!==1){pool.push(seq[i]);if(run(i-1)===rr)ex.push(seq[i])}let a=ex.length>=3?ex:pool,od=(a.filter(x=>x===2).length+1)/(a.filter(x=>x===0).length+1)*Math.pow(p0[2]/Math.max(p0[0],1e-15),.6),q=[(1-p0[1])/(1+od),p0[1],(1-p0[1])*od/(1+od)];return q.map((v,i)=>Math.log(Math.max(v,1e-15)/Math.max(p0[i],1e-15)))});
 const F=fcp(hist);
 let raw=Object.fromEntries(["recent","fcp","spectral","hlr","ld","sum","span","disp","pdcn"].map(n=>[n,new Float64Array(N)])),shape=new Int32Array(N);
 for(let i=0;i<N;i++){let a=idx[i].map(j=>pool[j]);let ft=feat(a),h=0,w=0,sp=0,dp=0,cv=0;for(let j=0;j<5;j++){let n=a[j];raw.recent[i]+=Math.log(1+rc[n]/10);raw.hlr[i]+=hlookup[j][Math.sign(n-prev[j])+1];if(rc[n]>=2)h++;else if(rc[n]===1)w++;for(let k=j+1;k<5;k++){let id=n*51+a[k];sp+=S[id];dp+=W[id];for(let l=k+1;l<5;l++)cv+=Q[id*51+a[l]]}}shape[i]=h*6+w;raw.fcp[i]=F[shape[i]];raw.spectral[i]=sp;raw.ld[i]=delta[0][Math.abs(ft[0]-pf[0])];raw.sum[i]=delta[1][Math.abs(ft[1]-pf[1])];raw.span[i]=delta[2][Math.abs(ft[2]-pf[2])];raw.disp[i]=(100+122.5*dp)/(100+M);raw.pdcn[i]=qt?.95*raw.disp[i]+.05*1960*cv/qt:raw.disp[i]}
 let P=Object.fromEntries(Object.entries(raw).map(([n,v])=>[n,pct(v)]));let rF=raw.recent.map((v,i)=>v+raw.fcp[i]),pF=pct(rF),pat=P.hlr.map((v,i)=>(v+P.ld[i]+P.sum[i]+P.span[i])/4);
 let families=[pF,pct(pat),P.spectral,P.pdcn],probs=families.map(a=>normalized(a.map(v=>Math.log(4)*v)));probs.push(new Float64Array(N).fill(1/N));
 let eq=probs[0].map((_,i)=>avg(probs.map(a=>a[i])));
 return greedy(eq,4).map(i=>idx[i].map(j=>pool[j]));
}
for await (const line of createInterface({input:process.stdin})) {
 console.log(JSON.stringify(assemble(JSON.parse(line))));
}

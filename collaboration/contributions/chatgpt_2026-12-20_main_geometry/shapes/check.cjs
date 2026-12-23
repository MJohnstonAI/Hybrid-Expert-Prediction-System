const assert=require('node:assert'),vm=require('vm'),fs=require('fs')
const html=fs.readFileSync('HEPS-Main-Shape-Explorer.html','utf8');
const el=new Map()
const document={getElementById(id){if(!el.has(id)){assert(html.includes('id="'+id+'"')||/^r\d+$/.test(id));el.set(id,{querySelectorAll(){return []},getBoundingClientRect(){return {top:0}},scrollTop:0})}return el.get(id)}}
const ctx=vm.createContext({assert,document})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
vm.runInContext(`
assert(stats.length===50 && rows.length===58)
assert($('info').innerHTML.includes('5,377'))
assert($('info').innerHTML.includes('37–42'))
for(let k=8;k<=57;k++){
 const s=stats[k-8],Y=rows[k]
 const L=new Set()
 for(let [name,x,y,a] of s.shapes){
  assert(a.every(j=>j<(k-2)*5))
  let missing=a.map(j=>rows[Math.floor(j/5)][j%5]).filter(x=>!rows[k-1].includes(x)&&!rows[k-2].includes(x)).sort((x,y)=>x-y)
  assert(missing.join()===[x,y].join())
  if(Y.includes(x)&&Y.includes(y)){L.add(x);L.add(y)}
 }
 assert(L.size===s.h)
 for(let i=0;i<=4;i++)for(let reveal of [true,false]){
  visible=reveal;tab=i;go(k);
  assert(($('grid').innerHTML.match(/<tr id=/g)||[]).length===k-2)
  if(!reveal){assert(!$('grid').innerHTML.includes('class="win'));assert($('refs').innerHTML.includes('Hidden'))}
 }
}
`,ctx)
console.log("All shapes, 50 dates × 5 modes × 2 reveal states checked with Node DOM stub.")

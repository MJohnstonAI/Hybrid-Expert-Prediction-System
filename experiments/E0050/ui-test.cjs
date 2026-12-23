const vm=require('vm'),fs=require('fs'),assert=require('node:assert/strict')
let html=fs.readFileSync('HEPS-E0050-Explorer.html','utf8')
const elements={}
const document={getElementById(id){assert(html.includes('id="'+id+'"'));return elements[id]??={querySelectorAll(){return []}}}}
const ctx=vm.createContext({document,assert,console})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
function file(name){let lines=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/),head=lines.shift().split(',');return lines.map(s=>Object.fromEntries(s.split(',').map((v,i)=>[head[i],v])))}
ctx.expected=[file('opportunities'),file('placement_dates'),file('swap_dates')]
vm.runInContext(`
for(let id of ['july','sept','miss','diamond','longL','tee','diag']){
 $(id).onclick();assert.equal(rows[sel].hit,id!=='miss');$('toggle').onclick();assert($('result').innerHTML.includes('hidden'));$('toggle').onclick()
}
let n=0
for(let m=0;m<3;m++){
 let list=library(m)
 for(let i=8;i<59;i++)for(let j=0;j<list.length;j++){
  let found=find(m,i,list[j]),cmp=expected[m][(i-8)*list.length+j]
  assert.equal(D[i].date,cmp.date)
  assert.equal(found.length,+(cmp.edges??cmp.flags??cmp.cells))
  assert.equal(found.filter(v=>v.hit).length,+(cmp.complete_edges??cmp.hits??cmp.exact))
  n++
 }
}
console.log('All',n,'date-rule cells agree with archived results and all example buttons pass.')
`,ctx)

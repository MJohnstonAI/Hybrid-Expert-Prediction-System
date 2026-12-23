/* Offline logic checks with a minimal DOM. No browser dependency. */
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict')
const html=fs.readFileSync('HEPS-E0052-Pair-Explorer.html','utf8'),elements={}
const document={getElementById(id){
    assert.ok(html.includes('id="'+id+'"'))
    return elements[id]??={value:id==='pick'?'all':'',innerHTML:'',textContent:'',style:{}}
}}
const ctx=vm.createContext({document,console,assert})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
vm.runInContext(`
assert.equal($('title').textContent,'Pair 09 + 21')
$('pick').value='yes';$('pick').onchange()
assert.equal(($('list').innerHTML.match(/data-key/g)||[]).length,2)
$('hidden').onclick()
assert.equal(($('list').innerHTML.match(/data-key/g)||[]).length,87)
assert(!$('list').innerHTML.includes('✓'))
$('hidden').onclick()
$('one').onclick()
$('pick').value='yes';$('pick').onchange()
assert.equal(($('list').innerHTML.match(/data-key/g)||[]).length,2)
$('list').onclick({target:{dataset:{key:'10'}}})
assert($('title').textContent.includes('48'))
$('prev').onclick();assert.equal(t,57);$('next').onclick();assert.equal(t,58)
let n=0
for(mode=0;mode<2;mode++)for(t=8;t<59;t++){
    change(t)
    for(let v of cases[t-8][mode]){
        review(v)
        assert.equal(($('grid').innerHTML.match(/"blank"/g)||[]).length,mode+1)
        assert(!$('history').innerHTML.includes('on .'))
        assert.equal(v[3],Number(v[0].every(x=>h[t].includes(x))))
        assert(v[2].every(p=>p[0]<t-2))
        n++
    }
}
assert.equal(n,2413)
console.log('All 2,413 historical cases, labels, dates, outcomes and controls passed.')
`,ctx)

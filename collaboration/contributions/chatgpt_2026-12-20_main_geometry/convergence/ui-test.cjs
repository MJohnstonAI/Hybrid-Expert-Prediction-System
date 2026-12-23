const fs=require('fs'),vm=require('vm'),assert=require('node:assert');
let map={}
function elem(){return {children:[],appendChild(e){this.children.push(e)},set innerHTML(h){this.html=h;this.children=[]},get innerHTML(){return this.html}}}
let document={createElement:elem,getElementById(id){return map[id]??=elem()}}
let html=fs.readFileSync('HEPS-Main-Convergence.html','utf8')
let ctx=vm.createContext({document,assert,console})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
vm.runInContext(`
assert($('result').innerHTML.includes('Hit · 26'));$('miss').onclick();assert($('result').innerHTML.includes('Miss · 34'))
$('best').onclick();assert($('result').innerHTML.includes('4 of 5'));$('toggle').onclick();assert(!$('result').innerHTML.includes('Retained'))
let total=0;
for(let i=8;i<58;i++){load(i);for(let k=0;k<cells.length;k++){$('cell').selectedIndex=k;$('cell').onchange();for(let button of $('rules').children){button.onclick();assert(($('matrix').innerHTML.match(/class="target"/g)||[]).length===1);assert(($('matrix').innerHTML.match(/class="used"/g)||[]).length>=2)}total++}}
assert.equal(total,535);console.log('PASS · all 535 cells and every family view')
`,ctx)

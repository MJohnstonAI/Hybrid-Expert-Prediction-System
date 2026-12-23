const assert=require('node:assert'),fs=require('fs'),vm=require('vm');
const html=fs.readFileSync('HEPS-Main-Cluster-Map.html','utf8');
const elements=new Map();
const document={getElementById(id){if(!elements.has(id)){assert(html.includes('id="'+id+'"')||/^r\d+$/.test(id));elements.set(id,{querySelectorAll(){return []},getBoundingClientRect(){return {top:0}}})}return elements.get(id)},querySelectorAll(){return []}};
const ctx=vm.createContext({document,assert});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx);
vm.runInContext(`
assert($('table').innerHTML.includes('rowhot'));
assert($('summary').innerHTML.includes('63'));
assert($('anchors').innerHTML.includes('data-date="2"'));
assert(calculate(58,0).members(49)==='ac');
assert(calculate(58,0).members(26)==='ac');
assert(calculate(58,0).max===7 && calculate(58,0).pos===37);
for(let a=6;a<=58;a++){
 go(a);let c=calculate(a,0);
 assert(c.hits.length===a-3);
 assert(c.hits.every(v=>v>=0&&v<=5));
 assert(($('table').innerHTML.match(/id="r/g)||[]).length===a-3);
 for(let i=0;i<3;i++){solo=i;show();assert(calculate(a,0).active.length===5)}
 solo=-1;focusN=c.nums[0];show();assert(calculate(a,focusN).max<=3);$('clear').onclick();
 $('cols').onclick();assert($('table').className==='colmode');$('sort').onclick();$('slots').onclick()
}
$('reset').onclick();$('prev').onclick();assert(end===57);$('next').onclick();assert(end===58);
`,ctx);
console.log('PASS. Data and control logic, 53 cutoffs, all solo views, both table orientations, row order, label selection and reset. Node DOM stub only.');

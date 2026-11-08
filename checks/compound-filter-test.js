// Execute shipped private functions, without changing the production assets.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const file=path.resolve(__dirname,'../inst/assets/tableengine-grid.js');
const text=fs.readFileSync(file,'utf8');
const instrumented=text.replace('  global.TableEngineGrid = {','  global.FilterWitness = { rowsForScope };\n  global.TableEngineGrid = {');
assert.notStrictEqual(text,instrumented);
const sandbox={};vm.createContext(sandbox);vm.runInContext(instrumented,sandbox);
const columns=[{id:'label',field:'c0',header:'label',numeric:false}];
const rows=['Alpha','Beta','Gamma'].map((t,i)=>({id:'r'+i,c0:{t,k:'v',s:t}}));
const leaf=(type,filter)=>({filterType:'text',type,filter});
const models=[
 ['simple',leaf('equals','Alpha'),['Alpha']],
 ['OR',{operator:'OR',conditions:[leaf('equals','Alpha'),leaf('equals','Beta')]},['Alpha','Beta']],
 ['AND',{operator:'AND',conditions:[leaf('contains','a'),leaf('notEqual','Gamma')]},['Alpha','Beta']],
 ['nested',{operator:'AND',conditions:[{operator:'OR',conditions:[leaf('equals','Alpha'),leaf('equals','Beta')]},leaf('notContains','Gamma')]},['Alpha','Beta']],
 ['legacy condition pair',{operator:'OR',condition1:leaf('equals','Alpha'),condition2:leaf('equals','Beta')},['Alpha','Beta']],
 ['blank',leaf('blank'),[]],
];
let count=0;
for(const [name,model,expected] of models){
 const api={forEachNode:f=>rows.forEach(data=>f({data,isSelected:()=>data.id==='r1'})),getFilterModel:()=>({label:model})};
 const selected=sandbox.FilterWitness.rowsForScope(api,{columns},'filtered','').map(r=>r.c0.t);
 assert.deepStrictEqual(Array.from(selected),expected,name);count++;
 assert.deepStrictEqual(Array.from(sandbox.FilterWitness.rowsForScope(api,{columns},'all','').map(r=>r.c0.t)),['Alpha','Beta','Gamma']);count++;
 assert.deepStrictEqual(Array.from(sandbox.FilterWitness.rowsForScope(api,{columns},'selected','').map(r=>r.c0.t)),['Beta']);count++;
}
console.log(JSON.stringify({passed:count,level:'shared JavaScript function execution; actual downloads require scientific-browser.py'}));

// Direct execution of actual immutable renderer functions. NOT browser evidence.
const fs=require('fs'),vm=require('vm'),crypto=require('crypto'),path=require('path');
const source=path.resolve(__dirname,'../../python/tableengine/assets/tableengine-grid.js');
const original=fs.readFileSync(source,'utf8');
const injected=original.replace('  global.TableEngineGrid = {','  global.AuditPrivate = { passesFilters, rowsForScope, matchesText, buildCsv, leaf };\n  global.TableEngineGrid = {');
if(injected===original)throw new Error('Instrumentation anchor absent');
const context={};vm.createContext(context);vm.runInContext(injected,context);
const f=context.AuditPrivate;
const columns=[{id:'label',field:'c0',header:'label',numeric:false}];
const rows=['Alpha','Beta','Gamma'].map((s,i)=>({id:'r'+i,c0:{t:s,k:'v',s:s}}));
const cases=[
 ['simple equals',{label:{filterType:'text',type:'equals',filter:'Alpha'}},['Alpha']],
 ['combined OR',{label:{filterType:'text',operator:'OR',conditions:[{filterType:'text',type:'equals',filter:'Alpha'},{filterType:'text',type:'equals',filter:'Beta'}]}},['Alpha','Beta']],
 ['combined AND',{label:{filterType:'text',operator:'AND',conditions:[{filterType:'text',type:'contains',filter:'a'},{filterType:'text',type:'notEqual',filter:'Gamma'}]}},['Alpha','Beta']],
];
const result={level:'direct actual JavaScript function execution, not browser interaction',asset_sha256:crypto.createHash('sha256').update(original).digest('hex'),results:cases.map(([name,model,expected])=>{const api={forEachNode:fn=>rows.forEach(data=>fn({data})),getFilterModel:()=>model};const actual=f.rowsForScope(api,{columns},'filtered','').map(r=>r.c0.t);return{name,model,expected,actual,pass:JSON.stringify(actual)===JSON.stringify(expected)}})};
fs.writeFileSync(path.join(__dirname,'filter-export-results.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));

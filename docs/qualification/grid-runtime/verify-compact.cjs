const assert = require('node:assert/strict');
require('../../../inst/assets/tableengine-grid.js');
const columns = [
  {id:'value',field:'c0',header:'Value',mode:'number',numeric:true},
  {id:'case',field:'c1',header:'Case',mode:'text',pin:'left'},
];
const payload = {contract:'tableengine.grid',version:1,columns,
  count:3,fullCount:3,ids:['9007199254740993','r2','r3'],
  window:{materialization:'full',offset:0},interaction:{},
  text:{case:['<b>&,test','"quoted"',null],value:['1.23',null,'-0']},
  sort:{value:['1.2345678901234567',null,'-0.0']}};
const before=JSON.stringify(payload);
const expected=[['<b>&,test','1.23'],['"quoted"',null],[null,'-0']];
const view=TableEngineGrid.compactView(payload);
assert.deepEqual(view.rows,expected);
assert.deepEqual(view.ids,payload.ids);
assert.deepEqual(TableEngineGrid.initialPrintView(payload),{headers:['Case','Value'],rows:expected});
assert.equal(before,JSON.stringify(payload));
for(const change of [{tree:{}},{bands:['a']},{count:0},{interaction:{editable:true}},
    {marks:[{row:1}]},{window:{materialization:'window'}}]){
  assert.equal(TableEngineGrid.compactView({...payload,...change}),null);
}
assert.throws(()=>TableEngineGrid.initialPrintView({...payload,sort:{value:[]}}),/WINDOW_BOUND/);
console.log('Compact and print projections preserve exact formatted values, pinned columns and row IDs.');

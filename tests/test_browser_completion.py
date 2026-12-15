from pathlib import Path
import json, shutil, subprocess
import pytest
import tableengine as te


def test_width_error_has_supported_recovery():
    with pytest.raises(ValueError, match="48 to 1200") as caught:
        te.ColumnStyleParams(column="x", width=20)
    assert te.explain_agent_error(str(caught.value))["code"] == "WIDTH"


def test_shipped_sort_and_scope_contract(tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is needed to execute shipped grid helpers")
    script = Path(te.grid_assets()["boot"]).read_text(encoding="utf8")
    # Export only private test hooks in this in-memory evaluation.
    script = script.replace("mount: mount,", "mount: mount, leaf: leaf, treeOrder: treeOrder,")
    driver = r"""
const vm=require('vm');const code=require('fs').readFileSync(process.argv[1],'utf8');
let c={};vm.createContext(c);vm.runInContext(code,c);let g=c.TableEngineGrid;
let col={id:'x',field:'x',numeric:true,mode:'number'};
let def=g.leaf(col,0,{interaction:{}},{bridge:{}});
for (let descending of [false,true]) {
 let rows=[{data:{x:{s:null,t:null}}},{data:{x:{s:'2',t:'2'}}},{data:{x:{s:'-0.0',t:'-0'}}},{data:{x:{s:null,t:''}}}];
 rows.sort((a,b)=>def.comparator(null,null,a,b,descending)*(descending?-1:1));
 if(rows.slice(-2).some(n=>n.data.x.t!==null && n.data.x.t!==''))throw Error('BLANK_ORDER');
}
console.log('native comparator blank-last asc/desc passed');
"""
    path = tmp_path / "grid.js"
    path.write_text(script, encoding="utf8")
    result = subprocess.run([node, "-e", driver, str(path)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_paired_browser_assets_and_host_contract():
    assets = te.grid_assets()
    css = Path(assets["style"]).read_text(encoding="utf8")
    js = Path(assets["boot"]).read_text(encoding="utf8")
    assert ":where(.te-grid-host) .ag-header" in css
    assert "inspect: inspect" in js and "destroy: destroy" in js
    assert "tableengine:change" in js


def test_linked_rows_require_identical_layout_and_ids(tmp_path):
    script = Path(te.grid_assets()["boot"]).read_text(encoding="utf8")
    script = script.replace("mount: mount,", "mount: mount, testInstances: instances,")
    path = tmp_path / "linked.js"
    path.write_text(script, encoding="utf8")
    driver = r"""
const assert=require('node:assert/strict'), vm=require('vm');
const host={querySelector:()=>null};
const c={document:{getElementById:()=>host}};
vm.createContext(c);
vm.runInContext(require('fs').readFileSync(process.argv[1],'utf8'),c);
const g=c.TableEngineGrid;
const old={columns:[{id:'v',field:'v',numeric:true}],count:1,ids:['one'],interaction:{},
           text:{v:['1']},sort:{v:['1']}};
const updated={...old,columns:[{numeric:true,id:'v',field:'v'}],text:{v:['2']},sort:{v:['2.000000000000001']}};
let transactions=0;
const api={getColumnState:()=>[],getSelectedNodes:()=>[],isAnyFilterPresent:()=>false,
           applyTransaction:tx=>{transactions++;assert.equal(tx.update[0].v.s,updated.sort.v[0])}};
g.testInstances.set('g',{payload:old,api,baseline:{columns:[]}});
for(const difference of [{ids:['two']},{columns:[{id:'v',numeric:false}]},
    {theme:'new'},{interaction:{editable:true}},{suppressed:{v:[1]}}]){
  assert.equal(g.replaceRows('g',{...updated,...difference}),false);
}
assert.throws(()=>g.replaceRows('g',{...updated,text:{v:[]}}),/WINDOW_BOUND/);
assert.equal(transactions,0);
assert.equal(g.replaceRows('g',updated),true);
assert.equal(transactions,1);
assert.equal(g.testInstances.get('g').payload,updated);
"""
    subprocess.run(["node", "-e", driver, str(path)], check=True)


def test_expansion_storage_only_for_trees(tmp_path):
    script = Path(te.grid_assets()["boot"]).read_text(encoding="utf8")
    path = tmp_path / "options.js"
    path.write_text(script.replace("mount: mount,", "mount: mount, optionsFor: optionsFor,"), encoding="utf8")
    driver = r"""
const assert=require("node:assert/strict"),vm=require("vm");
const c={agGrid:{themeQuartz:{withParams:p=>p}},getComputedStyle:()=>({getPropertyValue:()=>""})};
vm.createContext(c);
vm.runInContext(require("fs").readFileSync(process.argv[1],"utf8"),c);
const host={dataset:{},style:{setProperty(){}}};
const rows=[{id:"a"},{id:"b",parent:"a"}];
function options(tree) {
  return c.TableEngineGrid.optionsFor(host,{tree,columns:[],ids:["a","b"],interaction:{}},rows,{bridge:{}});
}
assert.deepEqual(Object.keys(options(null).context.expanded),[]);
const tree=options({parent:[null,"a"]});
assert.deepEqual(Object.keys(tree.context.expanded),["a","b"]);
assert.ok(tree.options.doesExternalFilterPass({data:rows[1]}));
tree.context.expanded.a=false;
assert.equal(tree.options.doesExternalFilterPass({data:rows[1]}),false);
"""
    subprocess.run(["node", "-e", driver, str(path)], check=True)


def test_linked_grid_queries_use_full_columns_without_building_offscreen_cells(tmp_path):
    path = tmp_path / "reader.js"
    script = Path(te.grid_assets()["boot"]).read_text(encoding="utf8")
    path.write_text(script.replace("mount: mount,", "mount: mount, localSource, buildCsv,"), encoding="utf8")
    driver = r"""
const assert=require("node:assert/strict"),vm=require("vm");
const c={};vm.createContext(c);
vm.runInContext(require("fs").readFileSync(process.argv[1],"utf8"),c);
const columns=[{field:"c0",id:"name",mode:"text"},{field:"c1",id:"profit",numeric:true,mode:"number"}];
const ids=["9007199254740993","9007199254740994","9007199254740995","9007199254740996"];
const payload={count:4,columns,ids,text:{name:["A, B","North","=cmd","South"],profit:["2.00",null,"10.00","0.00"]},
 sort:{profit:["2.000000000000001",null,"10","-0.0"]}};
let model={},sort=[],selected=[];
const holder={payload,api:{getFilterModel:()=>model,getColumnState:()=>sort,getSelectedRows:()=>selected,onFilterChanged(){}}};
const {localSource,buildCsv}=c.TableEngineGrid;
const source=localSource(holder);
let rows,count;
function read(startRow,endRow){
 source.source.getRows({startRow,endRow,filterModel:model,sortModel:sort,successCallback:(r,n)=>{rows=r;count=n;}});
 return Array.from(rows,r=>r.id);
}
assert.deepEqual(read(3,5),[ids[3]]);
assert.equal(count,4);
selected=rows;
sort=[{colId:"profit",sort:"desc"}];
assert.deepEqual(read(0,4),[ids[2],ids[0],ids[3],ids[1]]);
model={name:{operator:"OR",conditions:[{type:"equals",filter:"a, b"},{type:"startsWith",filter:"="}]}};
assert.deepEqual(read(0,4),[ids[2],ids[0]]);
assert.deepEqual([...source.indices()],[0,2]);
assert.equal(buildCsv(columns,source.scope("filtered")),"name,profit\n\"A, B\",2.000000000000001\n'=cmd,10");
assert.equal(buildCsv(columns,source.scope("selected")),"name,profit\nSouth,-0.0");
source.search("cmd");
assert.deepEqual(read(0,4),[ids[2]]);
assert.equal(source.scope("all").length,4);
source.search("absent");
assert.equal(source.scope("filtered").length,0);
source.search("");model={profit:{type:"blank"}};
assert.deepEqual(read(0,4),[ids[1]]);
"""
    subprocess.run(["node", "-e", driver, str(path)], check=True)

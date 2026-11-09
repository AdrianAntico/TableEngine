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

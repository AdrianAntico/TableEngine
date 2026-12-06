from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('before',type=Path)
parser.add_argument('after',type=Path)
args=parser.parse_args()
out=[]
with sync_playwright() as pw:
 for rep in range(3):
  cases=[(args.after,'r'),(args.before,'python'),(args.after,'python'),(args.before,'r')]
  for build,h in cases[::1 if rep%2==0 else -1]:
   b=pw.chromium.launch(channel='chrome');p=b.new_page(offline=True,viewport={'width':1440,'height':900});p.goto(Path(f'{build}/bike-1-{h}.html').resolve().as_uri())
   p.wait_for_function('!!window.TableEngineGrid')
   p.evaluate("""()=>{window.stats={};function wrap(obj,k){let f=obj[k];obj[k]=function(...args){let t=performance.now();try{return f.apply(this,args)}finally{(stats[k]??=[]).push(performance.now()-t)}}}wrap(agGrid.ModuleRegistry,'registerModules');wrap(agGrid.themeQuartz,'withParams');wrap(TableEngineGrid,'mount');}""")
   p.locator('#cases-card').evaluate("e=>e.scrollIntoView({behavior:'instant',block:'center'})");p.wait_for_function("document.querySelector('#cases-card .ag-row')")
   p.wait_for_timeout(200)
   p.evaluate("""()=>{let api=TableEngineGrid.api('cases');window.mountStats=stats;window.stats={};for(let k of ['forEachNode','getSelectedNodes','updateGridOptions']){let f=api[k];api[k]=function(...args){let t=performance.now();try{return f.apply(this,args)}finally{(stats[k]??=[]).push(performance.now()-t)}}}}""")
   key=json.loads((build/'bike-1.json').read_text())['records'][-1]['Case']
   p.locator('#cases-card .te-search').fill(str(key));p.wait_for_function("v=>{let rows=[...document.querySelectorAll('#cases-card .ag-row')];return rows.length===2&&rows.every(r=>r.innerText.includes(v))}",arg=str(key))
   out.append(dict(rep=rep,build='after' if build==args.after else 'before',host=h,**p.evaluate('()=>({mount:mountStats,filter:stats})')));b.close()
Path('grid-runs.json').write_text(json.dumps(out,indent=2))

"""Optional real native SC screenshots; requires separately authorized SC and Edge."""
import argparse,hashlib,json,socket,subprocess,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

def run(a):
 out=Path(a.output);out.mkdir(parents=True,exist_ok=False);results=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True)
  for name in a.views:
   folder=out/name;folder.mkdir();doc=Path(a.documents).resolve()/(name+'.json')
   with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
   # R_LIBS selects only the caller-supplied task-local library for this child process.
   import os
   env=dict(os.environ);env['R_LIBS']=str(Path(a.r_library).resolve())
   with (folder/'server.log').open('w',encoding='utf-8') as log:
    proc=subprocess.Popen([a.rscript,str(Path(a.source).resolve()/'dev/examples/render-gallery.R'),str(Path(a.adapter_root).resolve()),str(doc),str(folder.resolve()/'saved.json'),str(port)],env=env,stdout=log,stderr=subprocess.STDOUT)
    page=browser.new_page(viewport={'width':2200,'height':1200},device_scale_factor=1);errors=[];page.on('pageerror',lambda ex:errors.append(str(ex)))
    try:
     url=f'http://127.0.0.1:{port}'
     for _ in range(200):
      try:urllib.request.urlopen(url,timeout=.2).close();break
      except Exception:time.sleep(.1)
     page.goto(url);page.wait_for_selector('#studio [data-main]');page.wait_for_timeout(350)
     geometry=page.evaluate('() => [...document.querySelectorAll("#studio table")].map(t=>({right:t.getBoundingClientRect().right,containerRight:t.parentElement.getBoundingClientRect().right}))')
     assert all(g['right']<=g['containerRight']+1 for g in geometry),geometry
     page.locator('#studio').screenshot(path=str(folder/'studio.png'))
     (folder/'aria.yml').write_text(page.locator('body').aria_snapshot(),encoding='utf-8')
     if errors:raise RuntimeError(errors)
     results.append({'view':name,'document_sha256':hashlib.sha256(doc.read_bytes()).hexdigest(),'image_sha256':hashlib.sha256((folder/'studio.png').read_bytes()).hexdigest(),'geometry':geometry,'passed':True})
    finally:page.close();proc.terminate();proc.wait(timeout=10)
    (out/'RESULTS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
  browser.close()
 return results
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['source','r-library','adapter-root','documents','rscript','output']:p.add_argument('--'+name,required=True)
 p.add_argument('--views',nargs='+',default=['records','grouped','hierarchy','pivot','selective-breakdown','nested-detail','comparison','scientific','human-saved','agent-saved','undo','redo'])
 run(p.parse_args())

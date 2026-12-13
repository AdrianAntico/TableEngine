import base64,re,json
from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('export_dir',type=Path)
args=parser.parse_args()
times=[]
with sync_playwright() as pw:
 for h in ['r','python']:
  src=args.export_dir/f'bike-1-{h}.html';file=Path(f'eng2-attribution-{h}.html')
  def patch(m):
   raw=base64.b64decode(m[1])
   if not raw.startswith(b'/* TableEngine grid boot.'):return m[0]
   s=raw.decode()
   for needle,phase in [('function mount(id) {','start'),('var api = ag.createGrid(grid, built.options);','create'),('holder.api = api;','created'),('holder.syncScroll = bindHorizontalScroll(host, grid, api, controller.signal);','wired'),('host.dataset.teReady = "1";','ready')]:
    mark=f"if(id==='cases')(window.gridMarks??=[]).push(['{phase}',performance.now()]);"
    assert s.count(needle)==1
    s=s.replace(needle,needle+mark if phase=='start' else mark+needle)
   return 'data:text/javascript;base64,'+base64.b64encode(s.encode()).decode()
  file.write_bytes(re.sub(r'data:text/javascript;base64,([a-zA-Z0-9+/=\s]+)',patch,src.read_text(encoding='utf8')).encode())
  for i in range(5):
   b=pw.chromium.launch(channel='chrome');p=b.new_page(offline=True,viewport={'width':1440,'height':900});p.goto(file.resolve().as_uri());p.wait_for_function("!!window.TableEngineGrid");p.locator('#cases-card').evaluate("e=>e.scrollIntoView({behavior:'instant',block:'center'})");p.wait_for_function("window.gridMarks?.some(x=>x[0]==='ready')");times.append(dict(host=h,trial=i,marks=p.evaluate('gridMarks')));b.close()
Path('mount-phases.json').write_text(json.dumps(times,indent=2))

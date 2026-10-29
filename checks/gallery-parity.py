"""Compare installed R/Python gallery outputs, exact sources and published assets."""
import argparse,json,re,hashlib
from pathlib import Path
import tableintelligence as ti

def check(root,python_output,r_output):
 root=Path(root);py=Path(python_output);r=Path(r_output)
 names=['base','records','grouped','hierarchy','pivot','selective-breakdown','nested-detail','comparison','scientific','human-saved','agent-saved','undo','redo']
 docs={}
 for name in names:
  a=ti.load(py/(name+'.json'));b=ti.load(r/(name+'.json'));assert a==b,name;docs[name]=a
  assert a['sources']==ti.load(py/'base.json')['sources'],name
  if name!='base':assert json.loads((py/(name+'-plan.json')).read_text())==json.loads((r/(name+'-plan.json')).read_text()),name
 for name in ['recommendations','proposal','stale-refusal','RESULTS']:
  assert json.loads((py/(name+'.json')).read_text())==json.loads((r/(name+'.json')).read_text()),name
 source=docs['base']['sources'][0]
 assert [row['values']['estimate']['raw'] for row in source['rows']]==['0.12','0.16','0.10','0.15','0.19','0.13']
 assert len(source['rows'])==6 and source['subtotals'][0]['values']['estimate']['raw']=='0.14'
 assert source['scope']['denominator'] and source['qualifications']
 assert docs['human-saved']['layout']['branches'][1]==docs['agent-saved']['layout']['branches'][1]
 assert docs['undo']['layout']==docs['human-saved']['layout'] and docs['redo']['layout']==docs['agent-saved']['layout']
 links=[]
 for p in [root/'README.md',*sorted((root/'docs').glob('*.md'))]:
  for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
   if '://' in target or target.startswith('#'):continue
   path=(p.parent/target.split('#')[0]).resolve();assert path.exists(),(p,target);links.append(str(path.relative_to(root.resolve())))
 assets=json.loads((root/'docs/data/asset-manifest.json').read_text())
 for name,expected in assets['images'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,name
 return {'documents_equal':len(names),'all_sources_exact':True,'links_checked':len(links),'images_checked':len(assets['images'])}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('python_output');p.add_argument('r_output');a=p.parse_args();print(json.dumps(check(a.source,a.python_output,a.r_output),indent=2))

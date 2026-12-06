import sys,time,json
from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('matched_reader_directory',type=Path)
parser.add_argument('before',type=Path)
parser.add_argument('after',type=Path)
args=parser.parse_args()
sys.path.insert(0,str(args.matched_reader_directory))
from exercise import trial
with sync_playwright() as pw:
 for i in range(5):
  hosts=[(args.after,'r'),(args.before,'python'),(args.after,'jinja'),(args.after,'python'),(args.before,'r')]
  for build,host in hosts[i:]+hosts[:i]:
   b=pw.chromium.launch(channel='chrome')
   times=[]
   def watch(page):
    prev=time.perf_counter()
    def mark(name):
     nonlocal prev
     t=time.perf_counter();times.append([name,round((t-prev)*1000,2)]);prev=t
    return mark
   p=Path(build)/f'bike-1-{host}.html'
   result=trial(b,p.resolve(),p.parent,False,watch);b.close()
   assert not result.get('failure'),result
   with open('reader-runs.jsonl','a') as f: print(json.dumps(dict(iteration=i,build='after' if build==args.after else 'before',host=host,actions=times)),file=f)

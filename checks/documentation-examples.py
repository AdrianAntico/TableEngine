"""Execute README/guide snippets against installed packages in a fresh directory."""
import argparse,os,re,subprocess
from pathlib import Path

def run(source,output,rscript):
 root=Path(source).resolve();out=Path(output).resolve();out.mkdir(parents=True,exist_ok=False)
 py=out/'python';py.mkdir();r=out/'r';r.mkdir();os.chdir(py)
 scope={'__name__':'documentation_example'};r_code=["setwd("+repr(r.as_posix())+")"];counts={'python':0,'R':0}
 for name in ['README.md','docs/GALLERY.md','docs/COLLABORATION.md','docs/API-LAYERS.md','docs/TABLE.md']:
  text=(root/name).read_text(encoding='utf-8')
  for code in re.findall(r'```python\n(.*?)```',text,re.S):exec(compile(code,name,'exec'),scope);counts['python']+=1
  for code in re.findall(r'```r\n(.*?)```',text,re.S):
   r_code.append(re.sub(r'if\(sys.nframe\(\)==0L\).*','',code));counts['R']+=1
 guide=(root/'docs/REPRODUCE.md').read_text(encoding='utf-8')
 r_code.insert(0,re.findall(r'```r\n(.*?)```',guide,re.S)[0]);counts['R']+=1
 script=out/'snippets.R';script.write_text('\n'.join(r_code),encoding='utf-8')
 subprocess.run([rscript,str(script)],check=True);return counts
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('output');p.add_argument('--rscript',default='Rscript');a=p.parse_args();print(run(a.source,a.output,a.rscript))

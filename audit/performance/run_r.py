import subprocess,os,json
from pathlib import Path
root=Path(__file__).resolve().parent; results=[]
env={**os.environ,'RHOME':'/tmp/te-r/usr/lib/R','R_HOME':'/tmp/te-r/usr/lib/R','R_LIBS_SITE':'/tmp/te-r/usr/lib/R/site-library','R_LIBS_USER':'/tmp/te-r-installed'}
for w in [(100,5,12),(10000,8,32),(100000,8,32),(1000,100,64),(1000,8,4096)]:
 for rep in range(3):
  out=root/f'r-{w[0]}-{w[1]}-{w[2]}-{rep}.json'; mem=out.with_suffix('.rss')
  p=subprocess.run(['/tmp/te-r/usr/lib/R/bin/Rscript',str(root/'independent_performance.R'),*map(str,w),str(out)],env=env,capture_output=True,text=True,timeout=240)
  if p.returncode:r={'workload':w,'error':p.stderr,'returncode':p.returncode}
  else:r=json.loads(out.read_text())
  r['repetition']=rep;results.append(r)
  (root/'r-results.json').write_text(json.dumps({'method':'Three fresh R processes per workload; elapsed wall-clock milliseconds; peak RSS from /proc/self/status VmHWM. No browser timings.','results':results},indent=2))
print(json.dumps(results))

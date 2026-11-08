import sys,time,json,platform,resource,tempfile,subprocess,os,statistics
from pathlib import Path
import polars as pl
import tableengine as te
BASE=Path(__file__).resolve().parent

def trial(rows,cols,textlen,styled=0):
    data=pl.DataFrame({**{'id':pl.Series(range(rows),dtype=pl.Int64)}, **{f'v{i}':pl.Series([float(j%1000)/7 for j in range(rows)]) for i in range(cols-2)},'text':['λ'+('x'*textlen)+str(j) for j in range(rows)]})
    result={'rows':rows,'columns':cols,'text_length':textlen,'times_ms':{}}
    def measured(name,f):
      s=time.perf_counter();value=f();result['times_ms'][name]=(time.perf_counter()-s)*1000;return value
    with tempfile.TemporaryDirectory() as d:
      d=Path(d)
      style={} if not styled else dict(ColumnStyleParams=te.ColumnStyleParams(column=[f'v{i}' for i in range(cols-2)],digits=2),ConditionalStyleParams=te.ConditionalStyleParams('v0','gt',50,fill='#ffeeaa'),CellStyleParams=te.CellStyleParams(row=1,column='text',note='Supplied value'),HeaderStyleParams=te.HeaderStyleParams(align='left'))
      t=measured('Table',lambda:te.Table(data,**style))
      result['styled']=bool(styled)
      measured('Update_data',lambda:te.Update(t,data=data.with_columns(pl.col('id')+1)))
      u=measured('Update_style',lambda:te.Update(t,theme='nocturne'))
      measured('Inspect',lambda:te.Inspect(u))
      html=measured('Render',lambda:te.Render(u))
      measured('Save',lambda:te.Save(u,d/'table.json'))
      v=measured('Open',lambda:te.Open(d/'table.json'))
      measured('Export_CSV',lambda:te.Export(v,d/'table.csv',format='csv'))
      result.update(json_bytes=(d/'table.json').stat().st_size,html_bytes=len(html.encode()),csv_bytes=(d/'table.csv').stat().st_size,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,digest_preserved=te.values_digest(t)==te.values_digest(v))
    return result
if len(sys.argv)>1:
 print(json.dumps(trial(*map(int,sys.argv[1:]))));sys.exit()
workloads=[(100,5,12),(10000,8,32),(100000,8,32),(1000,100,64),(1000,8,4096)]
results=[]
for w in workloads:
 for rep in range(3):
  p=subprocess.run([sys.executable,__file__,*map(str,w)],capture_output=True,text=True,env=os.environ,timeout=180)
  try:r=json.loads(p.stdout);r['repetition']=rep
  except:r={'workload':w,'repetition':rep,'error':p.stderr,'code':p.returncode}
  results.append(r); (BASE/'results.json').write_text(json.dumps({'source_commit':'3352daf21e4acda725705d6ca8faa0309c43c044','environment':{'platform':platform.platform(),'python':sys.version,'polars':pl.__version__,'cpu_count':os.cpu_count(),'cpu':Path('/proc/cpuinfo').read_text().split('model name')[1].split('\n')[0]},'method':'Three fresh processes per workload; wall-clock perf_counter, process maximum RSS (includes dependencies); no browser timings or extrapolation.','results':results},indent=2))
print(json.dumps(results))

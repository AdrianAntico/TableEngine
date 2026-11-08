"""Run after prepare_interop.py and test_scientific_independent.R."""
from pathlib import Path
import json,struct
import tableengine as te
p=Path(__file__).parent/'interop'
expected=p.joinpath('binary64.bin').read_bytes();out={}
for name in ['r-floats','python-r-floats']:
    vals=te.Open(p/(name+'.json'))['columns']['x']
    out[name]={'count':len(vals),'bits_equal':b''.join(struct.pack('<d',x) for x in vals)==expected}
    assert out[name]['bits_equal']
for name,expected in [('int64',[-2**63,-2**53-1,0,2**53+1,2**63-1]),('uint64',[0,2**53+1,2**64-1])]:
    out[name]={'exact':te.Open(p/('python-r-'+name+'.json'))['columns']['x']==expected}
    assert out[name]['exact']
(Path(__file__).parent/'interop-results.json').write_text(json.dumps(out,indent=2));print(out)

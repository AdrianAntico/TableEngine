import sys,struct,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from test_scientific_independent import finite_witnesses
import tableengine as te,polars as pl
p=Path(__file__).parent/'interop';p.mkdir(exist_ok=True)
v=finite_witnesses();(p/'binary64.bin').write_bytes(b''.join(struct.pack('<d',x) for x in v))
te.Save(te.Table(pl.DataFrame({'x':v})),p/'python-floats.json')
te.Save(te.Table(pl.DataFrame({'x':pl.Series([-2**63,-2**53-1,0,2**53+1,2**63-1],dtype=pl.Int64)})),p/'python-int64.json')
te.Save(te.Table(pl.DataFrame({'x':pl.Series([0,2**53+1,2**64-1],dtype=pl.UInt64)})),p/'python-uint64.json')
t=te.Table(pl.DataFrame({'id':['a','b'],'x':pl.Series([2147483648,9007199254740993],dtype=pl.Int64)}),Authoring=te.Authoring('s','id',['id'],['owner'],['supplied']))
te.Save(t,p/'authoring-wide.json')
te.Save(te.Table(pl.DataFrame({'x':pl.Series([2,10,9007199254740993],dtype=pl.Int64)})),p/'conditional-wide.json')

"""Independent oracles for admitted values and persistence, not self-comparison only."""
import copy, csv, datetime as dt, json, math, random, struct
from pathlib import Path
import numpy as np
import polars as pl
import pytest
import tableengine as te


def bits(x): return struct.pack('>d',x)
def finite_witnesses():
    fixed=[0.,-0.,5e-324,-5e-324,math.nextafter(0.,1.),float.fromhex('0x1.fffffffffffffp+1023'),float.fromhex('0x1p-1022'),math.nextafter(1.,2.),math.nextafter(1.,0.),1/3,1e-300,-1e300]
    rng=random.Random(20261108)
    while len(fixed)<5012:
        v=struct.unpack('>d',rng.getrandbits(64).to_bytes(8,'big'))[0]
        if math.isfinite(v):fixed.append(v)
    return fixed


def test_finite_binary64_against_original_bits(tmp_path):
    expected=finite_witnesses()
    table=te.Table(pl.DataFrame({'x':pl.Series(expected,dtype=pl.Float64)}))
    assert list(map(bits,table['columns']['x']))==list(map(bits,expected))
    te.Save(table,tmp_path/'binary64.json')
    opened=te.Open(tmp_path/'binary64.json')
    assert list(map(bits,opened['columns']['x']))==list(map(bits,expected))
    te.Export(opened,tmp_path/'binary64.csv',format='csv')
    with (tmp_path/'binary64.csv').open() as f: actual=[float(r[0]) for r in list(csv.reader(f))[1:]]
    assert list(map(bits,actual))==list(map(bits,expected))


@pytest.mark.parametrize('values,dtype', [([-2**63,-2**53-1,0,2**53+1,2**63-1],pl.Int64),([0,2**53+1,2**64-1],pl.UInt64)])
def test_exact_integers_original_decimal_oracle(values,dtype,tmp_path):
    table=te.Table(pl.DataFrame({'x':pl.Series(values,dtype=dtype)}))
    te.Save(table,tmp_path/'integers.json'); opened=te.Open(tmp_path/'integers.json')
    assert opened['columns']['x']==values
    te.Export(opened,tmp_path/'integers.csv',format='csv')
    with (tmp_path/'integers.csv').open() as f: actual=[int(r[0]) for r in list(csv.reader(f))[1:]]
    assert actual==values


def test_ulp_and_zero_sign_digest_separation():
    values=[0.,-0.,1.,math.nextafter(1.,2.),math.nextafter(1.,0.),5e-324]
    digests=[te.values_digest(te.Table(pl.DataFrame({'x':[x]}))) for x in values]
    assert len(set(digests))==len(values)


@pytest.mark.parametrize('unit',['ms','us','ns'])
def test_timestamp_precision_matches_native_epoch(unit,tmp_path):
    base={'ms':1700000000000,'us':1700000000000000,'ns':1700000000000000000}[unit]
    frame=pl.DataFrame({'when':pl.Series([base+1,base+2],dtype=pl.Int64).cast(pl.Datetime(unit))})
    t=te.Table(frame); te.Save(t,tmp_path/'time.json'); o=te.Open(tmp_path/'time.json')
    assert o['columns']['when'][0]!=o['columns']['when'][1], 'Distinct supplied timestamps collapse'
    assert te.values_digest(te.Table(frame.head(1)))!=te.values_digest(te.Table(frame.tail(1)))


def test_scalar_types_missing_dates_unicode_and_booleans(tmp_path):
    date=[dt.date(1969,12,31),None,dt.date(2026,11,8)]
    when=[dt.datetime(2026,11,8,1,2,3,456789,tzinfo=dt.timezone.utc),None,dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)]
    text=['<script>bad</script> café 猫 🐈\n\t" &',None,'x'*10000]
    frame=pl.DataFrame({'d':date,'when':when,'text':text,'flag':[True,None,False],'all_null':pl.Series([None]*3,dtype=pl.Float64)})
    t=te.Table(frame);te.Save(t,tmp_path/'types.json');o=te.Open(tmp_path/'types.json')
    assert o['columns']['d']==[x.isoformat() if x else None for x in date]
    assert o['columns']['when']==[x.isoformat() if x else None for x in when]
    assert o['columns']['text']==text and o['columns']['flag']==[True,None,False]
    assert o['types']=={'d':'date','when':'datetime','text':'character','flag':'logical','all_null':'number'}
    assert o['columns']['all_null']==[None]*3
    html=te.Render(o); assert '<script>bad</script>' not in html


def test_configuration_update_save_open_preserves_values(tmp_path):
    frame=pl.DataFrame({'id':['a','b'],'x':[1.5,None]})
    t=te.Table(frame,title='Original',theme='studio',footnotes=['Supplied values'],ColumnStyleParams=te.ColumnStyleParams('x',digits=2,header='Estimate'))
    original=te.values_digest(t)
    u=te.Update(t,title='Updated',theme='nocturne',ColumnStyleParams=te.ColumnStyleParams('x',digits=4),ConditionalStyleParams=te.ConditionalStyleParams('x','gt',1,fill='#FF0000'))
    te.Save(u,tmp_path/'styled.json');o=te.Open(tmp_path/'styled.json')
    assert o['presentation']==u['presentation']
    assert o['columns']=={'id':['a','b'],'x':[1.5,None]}
    assert te.values_digest(o)==original and te.Render(o)==te.Render(u)
    assert t['presentation']['title']=='Original'
    cleared=te.Update(o,ColumnStyleParams=None,ConditionalStyleParams=None)
    assert te.values_digest(cleared)==original


def test_input_mutation_isolation():
    data=np.array([1.,2.,3.]); frame=pl.DataFrame({'x':data}); t=te.Table(frame); before=te.Render(t)
    data[:]=999
    assert t['columns']['x']==[1.,2.,3.] and te.Render(t)==before


@pytest.mark.parametrize('bad',[float('nan'),float('inf'),-float('inf')])
def test_nonfinite_is_refused(bad):
    with pytest.raises(te.TableError,match='NONFINITE'):te.Table(pl.DataFrame({'x':[bad]}))


@pytest.mark.parametrize('kind',['version','short_column','logical_type','duplicate_order','unknown_type','extra_column'])
def test_open_refuses_malformed_table(kind,tmp_path):
    path=tmp_path/'malformed.json'; te.Save(te.Table(pl.DataFrame({'a':[1,2],'b':['one','two']})),path)
    data=json.loads(path.read_text())
    if kind=='version':data['version']='999'
    if kind=='short_column':data['columns']['b']=['one']
    if kind=='logical_type':data['types']['a']='logical'
    if kind=='duplicate_order':data['order']=['a','a','b']
    if kind=='unknown_type':data['types']['a']='fiction'
    if kind=='extra_column':data['columns']['omitted']=[3,4]
    path.write_text(json.dumps(data))
    with pytest.raises(te.TableError):te.Open(path)


def test_open_rejects_duplicate_json_keys(tmp_path):
    path=tmp_path/'duplicate.json';te.Save(te.Table(pl.DataFrame({'a':[1,2]})),path)
    text=path.read_text().replace('"columns":{"a":[1,2]}','"columns":{"a":[1,2],"a":[9,9]}')
    assert text!=path.read_text();path.write_text(text)
    with pytest.raises(te.TableError):te.Open(path)


def test_uncertainty_survives_explicit_estimate_format():
    table=te.Table(pl.DataFrame({'estimate':[1.25],'lo':[1.1],'hi':[1.4]}),UncertaintyStyleParams=te.UncertaintyStyleParams('estimate','lo','hi',digits=2),ColumnStyleParams=te.ColumnStyleParams('estimate',digits=2))
    html=te.Render(table)
    payload=json.loads(html.split('id="te-grid-payload">')[1].split('</script>')[0])
    assert payload['text']['estimate']==['1.25 (1.10, 1.40)']


@pytest.mark.parametrize('comparison',['eq','neq','gt','gte','lt','lte','between'])
def test_wide_integer_rules_use_exact_numeric_oracle(comparison):
    vals=[2**53-1,2**53,2**53+1,2**53+2]
    threshold=float(2**53)
    expected={'eq':lambda x:x==threshold,'neq':lambda x:x!=threshold,'gt':lambda x:x>threshold,'gte':lambda x:x>=threshold,'lt':lambda x:x<threshold,'lte':lambda x:x<=threshold,'between':lambda x:threshold<=x<=threshold}[comparison]
    value=[threshold,threshold] if comparison=='between' else threshold
    t=te.Table(pl.DataFrame({'x':pl.Series(vals,dtype=pl.Int64)}),ConditionalStyleParams=te.ConditionalStyleParams('x',comparison,value,fill='#FF0000'))
    p=json.loads(te.Render(t).split('id="te-grid-payload">')[1].split('</script>')[0])
    actual=[m['row'] for m in p['marks']]
    assert actual==[i for i,x in enumerate(vals,1) if expected(x)]

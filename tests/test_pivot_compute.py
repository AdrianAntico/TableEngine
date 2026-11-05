import copy
import polars as pl
import pytest
import tableengine as ti

def source():
 return ti.document([ti.dataset(pl.DataFrame({'id':[1,2,3,4],'zone':['A','A','B','B'],'period':['T','T','T','U'],'amount':[10.,30.,5.,8.],'rate':[.1,.3,.5,.8],'num':[1.,9.,5.,8.],'den':[10.,30.,10.,10.],'score':[2.,8.,4.,6.],'weight':[1.,3.,2.,1.],'customer':['x','x','y','z']}),id='sales',key='id',grain=['id'],lineage=['supplied-r1'],qualifications=['Synthetic; supplied observations'],revision='r1')])
def measures():return [ti.pivot_measure('amount','sum',authority='Finance additive amounts',missing='propagate'),ti.pivot_measure('rate','ratio',authority='Rate owner',missing='exclude',numerator='num',denominator='den'),ti.pivot_measure('score','weighted_mean',authority='Score owner',missing='exclude',weight='weight'),ti.pivot_measure('customer','distinct_count',authority='Customer count owner',missing='exclude')]
def arranged(d=None):
 d=d or source();p=ti.propose_pivot(d,rows=['zone'],columns=['period'],pivot_measure=measures(),rows_are_disjoint=True,expected_revision=d['revision'],operation_id='pivot',totals=[{'rows_depth':0,'columns_depth':0}]);return ti.commit_proposal(d,p)
def test_authorized_math_and_totals():
 d=arranged();rows=ti.preview(d)['pivot'];a=next(r for r in rows if r['kind']=='detail' and r['coordinates']['zone']['raw']=='A')
 assert {k:v['raw'] for k,v in a['values'].items()}=={'amount':'40','rate':'0.25','score':'6.5','customer':'1'}
 total=next(r for r in rows if r['kind']=='total');assert total['values']['amount']['raw']=='53';assert float(total['values']['rate']['raw'])==23/60;assert total['values']['customer']['raw']=='3'
 assert len(rows)==4 # missing A/U coordinate stays absent
def test_shared_lifecycle(tmp_path):
 d=source();old=copy.deepcopy(d);x=arranged(d);assert d==old and x['sources']==d['sources'];path=tmp_path/'pivot.json';ti.save_document(x,path);assert ti.load_document(path)==x
 u=ti.command(x,expected_revision=1,operation_id='undo',action='undo');assert u['layout']==d['layout'];r=ti.command(u,expected_revision=2,operation_id='redo',action='redo');assert r['layout']==x['layout']
 with pytest.raises(ValueError,match='STALE'):ti.propose_pivot(x,rows=['zone'],columns=['period'],pivot_measure=measures(),rows_are_disjoint=True,expected_revision=0,operation_id='stale')
def test_authority_and_grain_refusal():
 d=source();ms=measures();ms[0]['authority']='';
 with pytest.raises(ValueError,match='AUTHORITY'):ti.propose_pivot(d,rows=['zone'],columns=['period'],pivot_measure=ms,rows_are_disjoint=True,expected_revision=0,operation_id='bad')
 with pytest.raises(ValueError,match='GRAIN'):ti.propose_pivot(d,rows=['zone'],columns=['period'],pivot_measure=measures(),rows_are_disjoint=False,expected_revision=0,operation_id='bad')
def test_missing_and_zero_denominator():
 d=source();d['sources'][0]['rows'][0]['values']['amount']=ti.cell(None);d['sources'][0]['rows'][0]['values']['den']=ti.cell(0.);d['sources'][0]['rows'][1]['values']['den']=ti.cell(0.)
 a=next(r for r in ti.preview(arranged(d))['pivot'] if r['kind']=='detail' and r['coordinates']['zone']['raw']=='A');assert a['values']['amount']==ti.cell(None) and a['values']['rate']==ti.cell(None)
def test_exact_supplied_refusal_and_no_suppression_leak():
 d=source();m=[ti.pivot_measure('rate','supplied',authority='Scientific owner',missing='propagate')]
 with pytest.raises(ValueError,match='SUPPLIED_AGGREGATE'):ti.propose_pivot(d,rows=['zone'],columns=['period'],pivot_measure=m,rows_are_disjoint=True,expected_revision=0,operation_id='bad')
 d['sources'][0]['rows'][0]['values']['amount']={'type':'suppressed','raw':None,'reason':'withheld'}
 with pytest.raises(ValueError,match='SUPPRESSED'):arranged(d)
def test_negative_weights_and_decimal_precision_refuse():
 d=source();d['sources'][0]['rows'][0]['values']['weight']=ti.cell(-1.)
 with pytest.raises(ValueError,match='NEGATIVE_WEIGHT'):arranged(d)
 d=source();d['sources'][0]['rows'][0]['values']['amount']={'type':'decimal','raw':'0.123456789012345678901'}
 with pytest.raises(ValueError,match='BINARY64'):arranged(d)
def test_ratio_of_sums_is_not_the_mean_and_count_propagate_does_not_count_partial_rows():
    detail=next(r for r in ti.preview(arranged())['pivot'] if r['kind']=='detail' and r['coordinates']['zone']['raw']=='A' and r['coordinates']['period']['raw']=='T')
    assert detail['values']['rate']['raw']=='0.25'
    assert abs(((0.1+0.3)/2)-0.25)>1e-12
    d=source();d['sources'][0]['rows'][0]['values']['customer']=ti.cell(None)
    measure=ti.pivot_measure('customer','count',authority='Customer count owner',missing='propagate')
    pivoted=ti.commit_proposal(d, ti.propose_pivot(d, rows=['zone'], columns=['period'], pivot_measure=[measure], rows_are_disjoint=True, expected_revision=0, operation_id='count-missing', totals=[{'rows_depth':0,'columns_depth':0}]))
    group=next(r for r in ti.preview(pivoted)['pivot'] if r['kind']=='detail' and r['coordinates']['zone']['raw']=='A')
    assert group['values']['customer']==ti.cell(None)
def test_filtered_totals_recompute():
 d=arranged();x=ti.command(d,expected_revision=1,operation_id='filter',changes={'filters':[{'field':'zone','value':ti.cell('A')}]});t=next(r for r in ti.preview(x)['pivot'] if r['kind']=='total');assert t['values']['amount']['raw']=='40' and t['observation_count']==2

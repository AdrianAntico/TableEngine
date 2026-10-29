from pathlib import Path
import tableintelligence as ti
def test_explainable_alternatives_no_aggregation():
    d=ti.load(Path(__file__).resolve().parents[1]/'fixtures/records.json')
    r=ti.discover(d,{'compare':True,'nonadditive':True,'supporting_detail':True,'hierarchical':True})
    assert r['recommendations'][0]['representation']=='grouped'
    assert next(x for x in r['recommendations'] if x['representation']=='hierarchy')['supported']
    assert 'No aggregation selected' in r['aggregation_policy']
    r['fields']['observations'][0]['id']='changed'
    # Discovery is a read API and must not alias the caller document.
    assert d['sources'][0]['fields'][0]['id']=='id'

def test_real_executable_alternatives():
    root=Path(__file__).resolve().parents[1];d=ti.load(root/'demos/scientific.json')
    found=ti.discover(d,{'compare':True,'attributes':True,'hierarchical':True},bindings={'rows':['period'],'columns':['entity'],'values':['estimate']})
    for suggestion in found['recommendations']:
        if suggestion['executable']:
            candidate=ti.command(d,**suggestion['command']);assert ti.preview(candidate)['matched']==2
    assert not next(x for x in found['recommendations'] if x['representation']=='hierarchy')['executable']
    assert next(x for x in found['recommendations'] if x['representation']=='comparison')['executable']

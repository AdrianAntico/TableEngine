"""Expected-contract regression tests. Known findings fail on the audited commit.

These are not xfailed and do not modify the package to accommodate expectations.
Set TABLEENGINE_R_LIBRARY and RSCRIPT for R adapter coverage.
"""
import asyncio
import json
import os
import pytest
from mcp import Client
from tableengine.mcp_server import build_server
from tableengine.agent.runner import run_spec
from tableengine.core import TableError


def data(result):
    return result.structured_content or json.loads(result.content[0].text)


def require_r():
    if not os.environ.get('TABLEENGINE_R_LIBRARY'):
        pytest.skip('R installed package not configured; not an R pass')


def test_discovery_example_id_can_be_consumed():
    async def run():
        async with Client(build_server()) as client:
            found=data(await client.call_tool('discover_capabilities',{'task':'freeze the identifier column'}))
            example=await client.call_tool('get_example',{'example_id':found['example_id']})
            assert not example.is_error, 'The advertised example ID must resolve.'
    asyncio.run(run())


@pytest.mark.parametrize('kind',['integer','number','logical'])
@pytest.mark.parametrize('values',[[None,None],[]])
def test_declared_null_column_type_is_preserved(kind,values):
    result=run_spec({'columns':{'x':values},'column_kinds':{'x':kind}},'python')
    assert result['inspect']['types']['x']==kind


@pytest.mark.parametrize('text',['abc','NA','NaN'])
def test_r_malformed_number_is_refused(text):
    require_r()
    with pytest.raises(TableError):
        run_spec({'columns':{'x':[text]},'column_kinds':{'x':'number'}},'r')


@pytest.mark.parametrize('text',['9223372036854775808','-9223372036854775808','99999999999999999999999999999999'])
def test_r_integer_preserves_exact_value_or_explicitly_refuses(text):
    require_r()
    try:
        result=run_spec({'columns':{'x':[text]},'column_kinds':{'x':'integer'}},'r','inspect')
    except TableError as error:
        assert str(error).startswith(('INTEGER_RANGE','UNSUPPORTED_TYPE'))
        return
    assert result['preview']['admitted_preview'][0]['x']==text


@pytest.mark.parametrize('key',['column_style','interaction','hierarchy','uncertainty','header_path','chrome','title_style','text_style','header_style','cell_style','conditional','footnote_style','annotation'])
def test_falsy_wrong_shape_configuration_is_not_ignored(key):
    with pytest.raises(TableError):
        run_spec({'columns':{'x':[1]},key:False},'python')


@pytest.mark.parametrize('extra',[
    {'column_style':[{'column':'x','digits':2,'typo':123}]},
    {'hierarchy':{'column':'x','typo':123}},
    {'uncertainty':{'estimate':'x','lower':'lo','upper':'hi','typo':123}},
    {'header_path':[{'column':'x','level':'Group','typo':123}]},
])
def test_r_unknown_nested_fields_refuse(extra):
    require_r()
    with pytest.raises(TableError):
        run_spec({'columns':{'x':[0],'lo':[0],'hi':[1]},**extra},'r')


def test_preview_reports_cell_truncation():
    preview=run_spec({'columns':{'x':['x'*90]}},'python','inspect')['preview']
    assert preview['admitted_preview'][0]['x']=='x'*90 or preview['truncated'] is True


def test_positive_ordinary_integer_missing_and_overwrite_guard(tmp_path):
    spec={'columns':{'x':['9007199254740993',None]},'column_kinds':{'x':'integer'}}
    saved=run_spec(spec,'python','save',workspace=tmp_path,filename='ledger.json')
    opened=run_spec({},'python','open',workspace=tmp_path,filename='ledger.json')
    assert opened['preview']['admitted_preview']==[{'x':9007199254740993},{'x':None}]
    assert saved['inspect']['values_digest']==opened['inspect']['values_digest']
    with pytest.raises(TableError,match='FILE_EXISTS'):
        run_spec(spec,'python','save',workspace=tmp_path,filename='ledger.json')

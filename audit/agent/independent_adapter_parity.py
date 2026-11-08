"""Exercise the same adapter inputs through the actual stdio MCP server in R/Python."""
from __future__ import annotations
import asyncio
import json
import os
from pathlib import Path
import sys
import tableengine as te
from mcp import Client
from mcp.client.stdio import StdioServerParameters

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
OUT.mkdir(exist_ok=True)

def obj(result):
    if result.structured_content: return result.structured_content
    text = result.content[0].text
    try:
        return json.loads(text[text.find('{'):])
    except (ValueError, TypeError):
        return {'unstructured_error':text}

async def main():
    cases = []
    for kind in ('integer','number','logical','character'):
        for values in ([None,None],[]):
            cases.append((f'null-type-{kind}-{len(values)}', {'columns':{'x':values}, 'column_kinds':{'x':kind}}))
    for value in ('abc','NA','NaN','Inf','1.25','1e9999'):
        cases.append(('number-text-'+value,{'columns':{'x':[value]},'column_kinds':{'x':'number'}}))
    for value in ('9007199254740993','9223372036854775807','9223372036854775808','-9223372036854775808','-9223372036854775809','99999999999999999999999999999999'):
        cases.append(('integer-text-'+value, {'columns':{'x':[value]},'column_kinds':{'x':'integer'}}))
    cases += [
        ('nested-column-unknown',{'columns':{'x':[1]},'column_style':[{'column':'x','digits':2,'typo':123}]}),
        ('nested-hierarchy-unknown',{'columns':{'x':[0]},'hierarchy':{'column':'x','typo':123}}),
        ('nested-uncertainty-unknown',{'columns':{'x':[1],'lo':[0],'hi':[2]},'uncertainty':{'estimate':'x','lower':'lo','upper':'hi','typo':123}}),
        ('nested-header-path-unknown',{'columns':{'x':[1]},'header_path':[{'column':'x','level':'Group','typo':123}]}),
        ('falsy-conditional',{'columns':{'x':[1]},'conditional':False}),
        ('falsy-cell-style',{'columns':{'x':[1]},'cell_style':0}),
        ('missing-conditional-fields',{'columns':{'x':[1]},'conditional':{}}),
        ('preview-long-text',{'columns':{'x':['x'*90]}}),
    ]
    results = {'audited_commit':'3352daf21e4acda725705d6ca8faa0309c43c044','transport':'official MCP Client over stdio subprocess','calls':[]}
    env = os.environ.copy()
    server = StdioServerParameters(command=sys.executable,args=['-m','tableengine.mcp_server'],env=env,cwd=str(OUT))
    async with Client(server) as client:
        for name,spec in cases:
            for language in ('python','r'):
                result = await client.call_tool('inspect_table', {'spec':spec,'language':language})
                results['calls'].append({'id':name,'spec':spec,'language':language,'is_error':result.is_error,'result':obj(result)})
        workspace=OUT/'artifacts'
        bad={'columns':{'x':['abc']},'column_kinds':{'x':'number'}}
        saved=await client.call_tool('save_table',{'spec':bad,'language':'r','workspace':str(workspace),'filename':'r-malformed-number.json','overwrite':True})
        results['malformed_number_save']={'is_error':saved.is_error,'result':obj(saved)}
        if not saved.is_error:
            read=te.Open(workspace/'r-malformed-number.json')
            results['malformed_number_saved_value']=read['columns']['x'][0]
            results['malformed_number_saved_type']=read['types']['x']
        good={'columns':{'x':[1.25,None],'label':['A','B']},'column_kinds':{'x':'number','label':'character'},'theme':'journal'}
        for tool,filename in [('save_table','r-positive.json'),('render_table','r-positive.html'),('embed_table','r-fragment.html')]:
            result=await client.call_tool(tool,{'spec':good,'language':'r','workspace':str(workspace),'filename':filename,'overwrite':True})
            results.setdefault('r_lifecycle',[]).append({'tool':tool,'is_error':result.is_error,'result':obj(result)})
        result=await client.call_tool('open_table',{'language':'r','workspace':str(workspace),'filename':'r-positive.json'})
        results['r_lifecycle'].append({'tool':'open_table','is_error':result.is_error,'result':obj(result)})
    (OUT/'adapter-parity.json').write_text(json.dumps(results,indent=2,ensure_ascii=False,default=str)+'\n')
    print(json.dumps({'cases':len(cases),'calls':len(results['calls']),'malformed_number_saved_value':results.get('malformed_number_saved_value'),'r_lifecycle_errors':[x for x in results['r_lifecycle'] if x['is_error']]}))

if __name__=='__main__':asyncio.run(main())

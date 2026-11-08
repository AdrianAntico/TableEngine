"""Installed-package browser checks. --output must be a fresh external path."""
import argparse
import csv
import io
import json
from pathlib import Path
import polars as pl
import tableengine as te
from playwright.sync_api import sync_playwright
from browser_runtime import browser_executable


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--r-pages",type=Path)
    args=parser.parse_args()
    out=args.output;out.mkdir(parents=True,exist_ok=False)
    checks=[]
    def check(name,actual,expected):
        checks.append({"name":name,"actual":actual,"expected":expected,"pass":actual==expected})
        (out/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
        if actual!=expected: raise AssertionError(name)
    def rows(page):
        return page.locator('.ag-row [col-id="label"]').all_text_contents()
    def csv_rows(page,name,scope="filtered"):
        page.locator('.te-export').click()
        with page.expect_download() as download:
            page.locator('.te-export-'+scope).click()
        target=out/(name+'.csv');download.value.save_as(target)
        return list(csv.reader(io.StringIO(target.read_text(encoding="utf-8-sig"))))
    t=te.Table(pl.DataFrame({"label":["Alpha","Beta","Gamma"],"value":pl.Series([9007199254740993,0,-2],dtype=pl.Int64)}),title="Exact supplied rows",theme="nocturne",InteractionParams=te.InteractionParams(pagination=True,pageSize=5))
    te.Save(t,out/'supplied.json');t=te.Open(out/'supplied.json');te.Export(t,out/'supplied.html')
    models={
        "OR":{"label":{"filterType":"text","operator":"OR","conditions":[{"filterType":"text","type":"equals","filter":"Alpha"},{"filterType":"text","type":"equals","filter":"Beta"}]}},
        "AND":{"label":{"filterType":"text","operator":"AND","conditions":[{"filterType":"text","type":"contains","filter":"a"},{"filterType":"text","type":"notEqual","filter":"Gamma"}]}}
    }
    errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=str(browser_executable()),headless=True)
        page=browser.new_page(accept_downloads=True,viewport={"width":1200,"height":850})
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((out/'supplied.html').resolve().as_uri());page.locator('[data-te-ready="1"]').wait_for()
        check('pagination admits all rows',page.evaluate("()=>TableEngineGrid.api('te-grid').getDisplayedRowCount()"),3)
        for name,model in models.items():
            page.evaluate("m=>TableEngineGrid.api('te-grid').setFilterModel(m)",model)
            page.wait_for_function("()=>TableEngineGrid.api('te-grid').getDisplayedRowCount()===2")
            check(name+' filtered native cells',rows(page),['Alpha','Beta'])
            check(name+' actual filtered CSV download',csv_rows(page,name),[['label','value'],['Alpha','9007199254740993'],['Beta','0']])
        page.locator('.ag-row [col-id="label"]').filter(has_text='Beta').click()
        selected=page.evaluate("()=>TableEngineGrid.api('te-grid').getSelectedRows().map(r=>r.id)")
        check('actual selected CSV',csv_rows(page,'selected','selected'),[['label','value'],['Beta','0']])
        page.evaluate("()=>window.originalTableEngineApi=TableEngineGrid.api('te-grid')")
        updated=te.Update(t,theme='journal',ColumnStyleParams=te.ColumnStyleParams('value',digits=0,grouping=True))
        payload=json.loads(te.Render(updated).split('id="te-grid-payload">')[1].split('</script>')[0])
        page.evaluate("p=>TableEngineGrid.update('te-grid',p)",payload)
        check('live update preserves instance',page.evaluate("()=>window.originalTableEngineApi===TableEngineGrid.api('te-grid')"),True)
        check('live update preserves selection',page.evaluate("()=>TableEngineGrid.api('te-grid').getSelectedRows().map(r=>r.id)"),selected)
        check('live update preserves actual filter',rows(page),['Alpha','Beta'])
        check('live update preserves exact CSV',csv_rows(page,'live'),[['label','value'],['Alpha','9007199254740993'],['Beta','0']])
        for width in [1200,768,390]:
            page.set_viewport_size({"width":width,"height":850})
            page.screenshot(path=str(out/('python-'+str(width)+'.png')),full_page=True)
            check('Python '+str(width)+' no outer overflow',page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1'),True)
        tree=te.Table(pl.DataFrame({"label":["Total","Alpha","Beta","Gamma"],"depth":[0,1,1,1],"value":[9,4,3,2]}),HierarchyStyleParams=te.HierarchyStyleParams('depth'))
        te.Export(tree,out/'tree.html');page.goto((out/'tree.html').resolve().as_uri());page.locator('[data-te-ready="1"]').wait_for()
        page.evaluate("m=>TableEngineGrid.api('te-grid').setFilterModel(m)",models['OR'])
        page.wait_for_function("()=>TableEngineGrid.api('te-grid').getDisplayedRowCount()===3")
        check('hierarchy filtered CSV retains supplied ancestor',csv_rows(page,'hierarchy'),[['label','depth','value'],['Total','0','9'],['Alpha','1','4'],['Beta','1','3']])
        if args.r_pages:
            for theme in ['nocturne','studio']:
                page.goto((args.r_pages/(theme+'.html')).resolve().as_uri());page.locator('[data-te-ready="1"]').wait_for()
                check('R '+theme+' uncertainty and currency actual text',page.locator('.ag-row [col-id="estimate"]').all_text_contents(),['$1.25 ($1.10, $1.40)',''])
                check('R '+theme+' missing estimate is labeled',page.locator('.ag-row [col-id="estimate"] [data-missing="true"]').get_attribute('aria-label'),'missing')
                for width in [1200,768,390]:
                    page.set_viewport_size({"width":width,"height":850})
                    page.screenshot(path=str(out/('r-'+theme+'-'+str(width)+'.png')),full_page=True)
                    check('R '+theme+' '+str(width)+' no outer overflow',page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1'),True)
        check('no uncaught browser errors',errors,[])
        version=browser.version;browser.close()
    (out/'RESULTS.json').write_text(json.dumps({"installed_package":te.__file__,"browser":str(browser_executable()),"version":version,"checks":checks},indent=2),encoding='utf-8')
    print(json.dumps({"checks":len(checks),"passed":sum(x['pass'] for x in checks)}))

if __name__=='__main__':main()

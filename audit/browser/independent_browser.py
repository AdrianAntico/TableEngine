"""Independent browser audit. Run with an installed TableEngine on PYTHONPATH.
Not a copy of the package's browser qualification. All test data are synthetic.
python audit/browser/independent_browser.py --browser /usr/bin/chromium
"""
import argparse, csv, io, json, platform, time, traceback
from pathlib import Path
import polars as pl
import tableengine as te
from playwright.sync_api import sync_playwright

OUT=Path(__file__).resolve().parent
PAGES=OUT/'generated'; SHOTS=OUT/'screenshots'
RESULTS=[]
def check(name, actual, expected=True):
    RESULTS.append({'name':name,'status':'PASS' if actual==expected else 'FAIL','actual':actual,'expected':expected})
def section(name, fn):
    try: fn()
    except Exception as e: RESULTS.append({'name':name,'status':'ERROR','error':str(e),'trace':traceback.format_exc()})
def cell_text(page, col):
    return page.locator(f'.ag-center-cols-container .ag-row [col-id="{col}"]').all_text_contents()
def open_table(page,name,table,width=1200):
    page.set_viewport_size({'width':width,'height':850})
    path=PAGES/(name+'.html'); path.write_text(te.Render(table),encoding='utf8')
    page.goto(path.as_uri()); page.locator('[data-te-ready="1"]').wait_for();page.wait_for_timeout(150)
def shot(page,name): page.screenshot(path=str(SHOTS/(name+'.png')),full_page=True)
def header(page,col): return page.locator(f'[role="columnheader"][col-id="{col}"] .te-header-label')
def rows(page,col):
    return page.evaluate('(col)=>[...document.querySelectorAll(".ag-center-cols-container .ag-row")].sort((a,b)=>Number(a.getAttribute("row-index"))-Number(b.getAttribute("row-index"))).map(r=>r.querySelector(`[col-id="${col}"]`).textContent)',col)
def basic(page):
    t=te.Table(pl.DataFrame({'label':['Zebra','Alpha','Beta','Alpha','Ωmega','猫'],'value':[30,2,-1,40,0,None],'group':['B','A','B','B','A','A']}),theme='nocturne',title='Sort, filter, search, selection')
    open_table(page,'basic',t)
    check('six admitted rows visibly rendered',len(rows(page,'label')),6)
    header(page,'value').click();page.wait_for_timeout(150)
    check('numeric sort retains missing, negative, zero',rows(page,'value'),['-1','0','2','30','40',''])
    page.locator('.te-search').fill('Alpha');page.wait_for_timeout(250)
    check('search after sorting selects both matches',rows(page,'value'),['2','40'])
    header(page,'value').click();page.wait_for_timeout(150)
    check('sort after search descending',rows(page,'value'),['40','2'])
    page.locator('.te-reset').click();page.wait_for_timeout(200)
    check('reset clears search',page.locator('.te-search').input_value(),'')
    check('reset restores supplied order',rows(page,'label'),['Zebra','Alpha','Beta','Alpha','Ωmega','猫'])
    header(page,'group').click();header(page,'value').click(modifiers=['Shift']);page.wait_for_timeout(200)
    check('multi-sort actual configuration',page.evaluate('()=>TableEngineGrid.api("te-grid").getColumnState().filter(c=>c.sort).map(c=>[c.colId,c.sort,c.sortIndex])'),[['value','asc',1],['group','asc',0]])
    page.locator('.ag-row [col-id="label"]').filter(has_text='Beta').click()
    check('row selection actual value',page.evaluate('()=>TableEngineGrid.api("te-grid").getSelectedRows().map(r=>r.c0.t)'),['Beta'])
    page.locator('.te-columns').click();page.get_by_label('Show group',exact=True).uncheck()
    check('column hide removes visible header',header(page,'group').count(),0)
    page.get_by_role('button',name='Show all',exact=True).click();page.locator('.te-columns').click()
    check('show all restores header',header(page,'group').count(),1)
    # User keyboard column reorder, then filtering in the moved column.
    h=page.locator('[role="columnheader"][col-id="group"]');h.focus();h.press('Shift+ArrowLeft');page.wait_for_timeout(200)
    order=page.evaluate('()=>TableEngineGrid.api("te-grid").getColumnState().map(c=>c.colId)')
    check('keyboard reorder shifts group left',order,['label','group','value'])
    page.locator('.ag-floating-filter[col-id="group"] input').fill('B');page.wait_for_timeout(700)
    check('filter after reorder',sorted(rows(page,'label')),['Alpha','Beta','Zebra'])
    shot(page,'basic-filtered')

def paging(page):
    t=te.Table(pl.DataFrame({'n':list(range(31,0,-1))}),InteractionParams=te.InteractionParams(pagination=True,pageSize=5))
    open_table(page,'paging',t)
    header(page,'n').click();page.wait_for_timeout(200)
    check('paging sort is global',rows(page,'n'),['1','2','3','4','5'])
    page.locator('.ag-floating-filter input').fill('2');page.locator('.ag-floating-filter input').press('Enter');page.wait_for_timeout(700)
    check('text filter globally before paging',rows(page,'n'),['2','12','20','21','22'])
    check('paging filtered status','12 rows' in page.locator('.te-page-status').inner_text())
    page.locator('.te-reset').click();page.locator('.te-page-size').select_option('25');page.wait_for_timeout(200)
    check('page size selector',len(rows(page,'n')),25)
    shot(page,'paging')

def hierarchy(page):
    t=te.Table(pl.DataFrame({'label':['Total','North','A','B','South','C'],'depth':[0,1,2,2,1,2],'value':[100,40,10,30,60,60]}),HierarchyStyleParams=te.HierarchyStyleParams('depth'),theme='clinical')
    open_table(page,'hierarchy',t)
    page.locator('.te-expand').first.click();check('collapse leaves root',rows(page,'label'),['Total'])
    page.locator('.te-expand').first.click();page.locator('.te-search').fill('B');page.wait_for_timeout(250)
    check('hierarchy search retains ancestors',rows(page,'label'),['Total','North','B'])
    page.locator('.te-reset').click();header(page,'value').click();page.wait_for_timeout(150)
    check('hierarchy sorting respects parent relationships',rows(page,'label'),['Total','North','A','B','South','C'])
    page.locator('.ag-row[row-index="0"] [col-id="label"]').click();page.keyboard.press('ArrowLeft');page.wait_for_timeout(150)
    check('keyboard collapse',rows(page,'label'),['Total']);page.keyboard.press('ArrowRight');page.wait_for_timeout(150)
    check('keyboard expand',len(rows(page,'label')),6)
    shot(page,'hierarchy')

def groups(page):
    t=te.Table(pl.DataFrame({'account':['Cash','Fees'],'jan':[10,4],'feb':[20,5],'q1':[30,9]}),HeaderPathParams=te.HeaderPathParams(['jan','feb','q1'],[['Q1']]*3),ColumnStyleParams=te.ColumnStyleParams('q1',groupShow='closed'))
    open_table(page,'groups',t)
    check('summary hidden while details open',header(page,'q1').count(),0)
    page.locator('.ag-header-group-cell').filter(has_text='Q1').locator('.ag-header-expand-icon:not(.ag-hidden)').click()
    check('summary visible when group collapsed',header(page,'q1').count(),1)
    check('details hidden on collapse',header(page,'jan').count(),0)
    page.locator('.ag-header-group-cell').filter(has_text='Q1').focus();page.keyboard.press('Space')
    check('keyboard group reopens details',header(page,'jan').count(),1)
    shot(page,'groups')

def wide(page):
    t=te.Table(pl.DataFrame({'id':[f'row{i}' for i in range(100)],**{f'v{i}':list(range(i,i+100)) for i in range(15)}}),theme='nocturne')
    open_table(page,'wide',t,width=768)
    check('first column automatically pinned',page.locator('.ag-pinned-left-cols-container [col-id="id"]').count()>0)
    check('virtualization does not render entire dataset',page.locator('.ag-center-cols-container .ag-row').count()<100)
    page.locator('.te-jump').fill('v14');page.locator('.te-jump').press('Enter');page.wait_for_timeout(150)
    check('column jump reveals final column',header(page,'v14').is_visible())
    check('pinned identifier survives horizontal navigation',page.locator('.ag-pinned-left-cols-container [col-id="id"]').first.is_visible())
    page.locator('.te-visible-rows').select_option('10');page.wait_for_timeout(150)
    check('visible window does not discard data',page.evaluate('()=>TableEngineGrid.api("te-grid").getDisplayedRowCount()'),100)
    page.locator('.te-columns').click();page.get_by_label('Pin v1',exact=True).select_option('right');page.locator('.te-columns').click();page.wait_for_timeout(150)
    check('right pin visible',page.locator('.ag-pinned-right-cols-container [col-id="v1"]').count()>0)
    shot(page,'wide-tablet')

def exports(page):
    t=te.Table(pl.DataFrame({'label':['=1+2','Ωmega','with,comma','line\nbreak'],'value':[9007199254740993,-2,0,None]}))
    open_table(page,'csv',t)
    page.locator('.te-search').fill('Ωmega');page.wait_for_timeout(150)
    page.locator('.te-export').click()
    with page.expect_download() as d: page.locator('.te-export-filtered').click()
    path=OUT/'filtered.csv';d.value.save_as(path)
    check('filtered CSV bytes',list(csv.reader(path.open())),[['label','value'],['Ωmega','-2']])
    page.locator('.te-export').click()
    with page.expect_download() as d: page.locator('.te-export-all').click()
    path=OUT/'all.csv';d.value.save_as(path)
    check('all rows CSV exact large integer Unicode newline quoting',list(csv.reader(path.open())),[['label','value'],["'=1+2",'9007199254740993'],['Ωmega','-2'],['with,comma','0'],['line\nbreak','']])

def visual(page):
    for theme in ['nocturne','studio','editorial','journal']:
      for width in [1200,768,390]:
        t=te.Table(pl.DataFrame({'Name':['Long department name αβγ and more','短い名前','missing'],'Count':[120000,-5,None],'Rate':[0.1234,0.9876,None]}),theme=theme,title='Independent visual audit',subtitle='Prepared values, no inference',ColumnStyleParams=te.ColumnStyleParams(['Count','Rate'],digits={'Count':0,'Rate':1},percent={'Rate':True}),ConditionalStyleParams=te.ConditionalStyleParams('Rate','gt',0.5,fill='#ffeecc'),FootnoteStyleParams=te.FootnoteStyleParams(['Supplied values. Missing is not zero.']),AnnotationStyleParams=te.AnnotationStyleParams('Annotation for long text and responsive layout.'))
        open_table(page,f'visual-{theme}-{width}',t,width)
        check(f'{theme}-{width}: table mounted',page.locator('[data-te-ready="1"]').count(),1)
        check(f'{theme}-{width}: no outer horizontal overflow',page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1'))
        shot(page,f'{theme}-{width}')

def embeds(page):
    a=te.Table(pl.DataFrame({'label':['One','Two'],'value':[1,2]}),theme='journal')
    b=te.Table(pl.DataFrame({'label':['Three','Four'],'value':[3,4]}),theme='nocturne')
    assets=te.grid_assets()
    html='<html><head><meta charset="utf-8"><link rel="stylesheet" href="'+Path(assets['style']).as_uri()+'"><script src="'+Path(assets['script']).as_uri()+'"></script><script src="'+Path(assets['boot']).as_uri()+'"></script></head><body>'+te.Render(a,embed=True,id='left')+te.Render(b,embed=True,id='right')+'</body></html>'
    target=PAGES/'embeds.html';target.write_text(html,encoding='utf8');page.goto(target.as_uri())
    page.locator('#left-host[data-te-ready="1"]').wait_for();page.locator('#right-host[data-te-ready="1"]').wait_for()
    page.locator('#left-host .te-search').fill('Two');page.wait_for_timeout(150)
    check('embedded search changes only targeted table',page.locator('#left .ag-row [col-id="label"]').all_text_contents(),['Two'])
    check('second embed remains unfiltered',page.locator('#right .ag-row [col-id="label"]').all_text_contents(),['Three','Four'])
    page.locator('#right .ag-row [col-id="label"]').first.click()
    check('embed selection isolated',page.evaluate('()=>[TableEngineGrid.api("left").getSelectedRows().length,TableEngineGrid.api("right").getSelectedRows().length]'),[0,1])
    shot(page,'independent-embeds')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--browser',default='/usr/bin/chromium');args=parser.parse_args()
    PAGES.mkdir(exist_ok=True);SHOTS.mkdir(exist_ok=True)
    meta={'source_commit':'3352daf21e4acda725705d6ca8faa0309c43c044','platform':platform.platform(),'tableengine_file':te.__file__,'browser_path':args.browser,'results':RESULTS}
    try:
      with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.browser,headless=True,args=['--no-sandbox'])
        meta['browser_version']=browser.version
        page=browser.new_page(viewport={'width':1200,'height':850},accept_downloads=True)
        page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        for name,fn in [('basic',basic),('paging',paging),('hierarchy',hierarchy),('groups',groups),('wide',wide),('exports',exports),('embeds',embeds),('visual',visual)]:section(name,lambda f=fn:f(page))
        check('no uncaught JavaScript errors',errors,[]);browser.close()
    except Exception as e:meta['launch_blocker']={'exception':type(e).__name__,'message':str(e)}
    (OUT/'browser-results.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    print(json.dumps({'checks':len(RESULTS),'failed':sum(r['status']!='PASS' for r in RESULTS),'launch_blocked':'launch_blocker' in meta}))
if __name__=='__main__':main()

async page => {
 const out=[];
 const base=new URL(page.url()).origin;
 for(const file of ['r.html','r-reopened.html','reopened.html']){
  const response=await page.request.get(base+'/'+file);
  if(!response.ok()){if(file.startsWith('r'))continue;throw Error('MISSING_FIXTURE');}
  await page.goto(base+'/'+file);await page.waitForSelector('[data-te-ready]');
  for(const width of [1200,768,390]){
   await page.setViewportSize({width,height:800});
   const f=page.locator('.ag-floating-filter input').first();await f.fill('North');await page.waitForFunction(()=>TableEngineGrid.api().getDisplayedRowCount()===1);
   if(!await f.evaluate(x=>x===document.activeElement))throw Error('FOCUS');await f.fill('');await page.waitForFunction(()=>TableEngineGrid.api().getDisplayedRowCount()===6);
   await page.evaluate(()=>{let a=TableEngineGrid.api();a.applyColumnState({state:[{colId:'Value',sort:'desc'}],defaultState:{sort:null}})});
   await page.mouse.move(1,1);await page.screenshot({path:file+'-'+width+'.png',fullPage:true});
   out.push(await page.evaluate(()=>{let a=TableEngineGrid.api(),rows=[];a.forEachNodeAfterFilterAndSort(n=>rows.push(n.data));return {width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rows,state:TableEngineGrid.inspect()}}));
  }
 }
 await page.goto(base+'/host.html');await page.waitForSelector('#one-host[data-te-ready]');
 const host=await page.evaluate(()=>{window.first=TableEngineGrid.api('one');window.second=TableEngineGrid.api('two');window.hostEvents=[];document.body.addEventListener('tableengine:change',e=>hostEvents.push(e.detail));return {hostBackground:getComputedStyle(document.querySelector('body > .ag-header')).backgroundColor,hostButton:getComputedStyle(document.querySelector('#host-button')).borderRadius}});
 await page.locator('#one .ag-row').first().click();
 const f=page.locator('#one-host .ag-floating-filter input').first();await f.fill('North');await page.waitForFunction(()=>TableEngineGrid.api('one').getDisplayedRowCount()===1);
 const lifecycle=await page.evaluate(()=>{let state=TableEngineGrid.inspect('one');state.filters.fake=true;if(TableEngineGrid.inspect('one').filters.fake)throw Error('ALIAS');let h=TableEngineGrid.api('one'),payload=JSON.parse(document.getElementById('one-payload').textContent);TableEngineGrid.update('one',payload);if(TableEngineGrid.api('one')!==h)throw Error('REBUILD');let one=TableEngineGrid.inspect('one');TableEngineGrid.destroy('one');if(!h.isDestroyed()||TableEngineGrid.api('two')!==second||second.isDestroyed())throw Error('DESTROY');return {one,events:hostEvents,instances:TableEngineGrid.instances(),second:TableEngineGrid.inspect('two')}});
 await page.goto(base+'/large.html');await page.waitForSelector('[data-te-ready]');await page.setViewportSize({width:390,height:650});
 const large=await page.evaluate(()=>{let a=TableEngineGrid.api();window.largeApi=a;a.ensureIndexVisible(19999);a.moveColumns(['Measure 12'],0);a.setColumnWidths([{key:'Measure 12',newWidth:180}]);return {rows:a.getDisplayedRowCount(),rendered:a.getRenderedNodes().length}});
 await page.locator('.te-search').fill('19999');await page.waitForFunction(()=>TableEngineGrid.api().getDisplayedRowCount()>0&&TableEngineGrid.api().getDisplayedRowCount()<100);
 const largeFinal=await page.evaluate(()=>({state:TableEngineGrid.inspect(),same:largeApi===TableEngineGrid.api(),overflow:document.documentElement.scrollWidth>innerWidth}));
 await page.mouse.move(1,1);await page.screenshot({path:'large-phone.png',fullPage:true});
 return {out,host,lifecycle,large,largeFinal};
}

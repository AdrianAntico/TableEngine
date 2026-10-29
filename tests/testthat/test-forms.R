library(tableintelligence)
demo=function(name="analytical")ti_load(file.path(dirname(Sys.getenv("TI_CORPUS")),"demos",paste0(name,".json")))
testthat::test_that("rich forms preserve hierarchy and field semantics", {
  p=ti_preview(demo());testthat::expect_equal(vapply(p$hierarchy,function(n)n$level,numeric(1)),c(0,1,2,2,1))
  testthat::expect_equal(p$header_paths$baseline,list("Allocation","Supplied scenarios"))
  testthat::expect_equal(p$branches[[1]]$grain,list("record"))
  science=demo("scientific");p=ti_preview(science);testthat::expect_equal(p$attributes[[2]]$field$unit,"fraction")
  testthat::expect_error(ti_command(science,1,"property",list(mode="property")),"PROPERTY_ONE_ENTITY")
  one=ti_command(science,1,"one",list(mode="property",filters=list(list(field="entity",value=ti_cell("scenario_b")))))
  testthat::expect_length(ti_preview(one)$attributes[[1]]$cells,1)
  sections=ti_command(science,1,"section",list(mode="sectioned",rows=list("period")));testthat::expect_length(ti_preview(sections)$sections,1)
  d=demo();d$sources[[1]]$rows[[1]]$values$parent=ti_cell("north_a");testthat::expect_error(ti_validate(d),"HIERARCHY_CYCLE")
  d=demo();d$sources[[1]]$rows[[2]]$values$parent=ti_cell("unknown");testthat::expect_error(ti_validate(d),"ORPHAN_PARENT")
})
testthat::test_that("data edit intents remain separate from layout state", {
  d=demo();create=function()ti_edit_session(d,"allocation",ti_cell("north"),"annotation","annotate","r1","note")
  e=create();intent=e$propose(ti_cell("Checked"));testthat::expect_equal(intent$previous,ti_cell("Owner supplied"))
  e$cancel();calls=0L
  owner=function(intent){calls<<-calls+1L;list(status="committed",operation_id=intent$operation_id,source_revision="r2")}
  testthat::expect_error(e$commit(owner),"EDIT_STATE");testthat::expect_equal(calls,0L)
  e=create();e$propose(ti_cell("Checked"));testthat::expect_equal(e$commit(owner),e$commit(owner));testthat::expect_equal(calls,1L)
  e=create();e$propose(ti_cell("Checked"));testthat::expect_error(e$commit(function(i)stop("unknown outcome")),"unknown outcome")
  testthat::expect_equal(e$state(),"uncertain");testthat::expect_error(e$commit(owner),"EDIT_STATE")
})

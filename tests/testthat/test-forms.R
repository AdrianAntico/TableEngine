library(TableEngine)
demo=function(name="analytical")load_document(file.path(dirname(Sys.getenv("TI_CORPUS")),"demos",paste0(name,".json")))
testthat::test_that("rich forms preserve hierarchy and field semantics", {
  p=preview(demo());testthat::expect_equal(vapply(p$hierarchy,function(n)n$level,numeric(1)),c(0,1,2,2,1))
  testthat::expect_equal(p$header_paths$baseline,list("Allocation","Supplied scenarios"))
  testthat::expect_equal(p$branches[[1]]$grain,list("record"))
  science=demo("scientific");p=preview(science);testthat::expect_equal(p$attributes[[2]]$field$unit,"fraction")
  testthat::expect_error(command(science,1,"property",list(mode="property")),"PROPERTY_ONE_ENTITY")
  one=command(science,1,"one",list(mode="property",filters=list(list(field="entity",value=cell("scenario_b")))))
  testthat::expect_length(preview(one)$attributes[[1]]$cells,1)
  sections=command(science,1,"section",list(mode="sectioned",rows=list("period")));testthat::expect_length(preview(sections)$sections,1)
  d=demo();d$sources[[1]]$rows[[1]]$values$parent=cell("north_a");testthat::expect_error(validate(d),"HIERARCHY_CYCLE")
  d=demo();d$sources[[1]]$rows[[2]]$values$parent=cell("unknown");testthat::expect_error(validate(d),"ORPHAN_PARENT")
})
testthat::test_that("data edit intents remain separate from layout state", {
  d=demo();create=function()edit_session(d,"allocation",cell("north"),"annotation","annotate","r1","note")
  e=create();intent=e$propose(cell("Checked"));testthat::expect_equal(intent$previous,cell("Owner supplied"))
  e$cancel();calls=0L
  owner=function(intent){calls<<-calls+1L;list(status="committed",operation_id=intent$operation_id,source_revision="r2")}
  testthat::expect_error(e$commit(owner),"EDIT_STATE");testthat::expect_equal(calls,0L)
  e=create();e$propose(cell("Checked"));testthat::expect_equal(e$commit(owner),e$commit(owner));testthat::expect_equal(calls,1L)
  e=create();e$propose(cell("Checked"));testthat::expect_error(e$commit(function(i)stop("unknown outcome")),"unknown outcome")
  testthat::expect_equal(e$state(),"uncertain");testthat::expect_error(e$commit(owner),"EDIT_STATE")
})

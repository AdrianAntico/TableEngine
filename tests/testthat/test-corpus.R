library(tableintelligence)
testthat::test_that("shared command corpus preserves supplied values", {
  root=Sys.getenv("TI_CORPUS")
  testthat::skip_if(root=="", "Set TI_CORPUS to the shared fixtures directory")
  d=ti_load(file.path(root,"records.json"))
  commands=jsonlite::fromJSON(file.path(root,"commands.json"),simplifyVector=FALSE)
  for(i in seq_along(commands)) {
    d=do.call(ti_command,c(list(d=d),commands[[i]]))
    testthat::expect_equal(d,ti_load(file.path(root,paste0("step-",i,".json"))))
  }
  testthat::expect_equal(ti_preview(d)$branches[[1]]$grain,list("detail_id"))
})

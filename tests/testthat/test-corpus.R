library(TableEngine)
testthat::test_that("shared command corpus preserves supplied values", {
  root=Sys.getenv("TI_CORPUS")
  testthat::skip_if(root=="", "Set TI_CORPUS to the shared fixtures directory")
  d=load_document(file.path(root,"records.json"))
  commands=jsonlite::fromJSON(file.path(root,"commands.json"),simplifyVector=FALSE)
  for(i in seq_along(commands)) {
    d=do.call(command,c(list(d=d),commands[[i]]))
    testthat::expect_equal(d,load_document(file.path(root,paste0("step-",i,".json"))))
  }
  testthat::expect_equal(preview(d)$branches[[1]]$grain,list("detail_id"))
})

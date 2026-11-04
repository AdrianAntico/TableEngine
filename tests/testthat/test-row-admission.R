test_that("dataset refuses duplicate and factor keys before a document exists", {
  dup <- data.table::data.table(id=c("a", "a"), amount=1:2)
  expect_error(dataset(dup, id="observations", key="id", grain="id", lineage="probe", qualifications="q"), "ROW_IDENTITY")
  keyed <- data.table::data.table(id=factor(c("a", "b")), amount=1:2)
  expect_error(dataset(keyed, id="observations", key="id", grain="id", lineage="probe", qualifications="q"), "UNSUPPORTED_SCALAR_CLASS")
})

test_that("a dataset-registered source still rejects a later illegal integer", {
  n <- 4001L
  amount <- as.integer(seq_len(n))
  amount[c(1, 17)] <- c(0L, NA_integer_)
  flag <- rep(TRUE, n)
  flag[2] <- NA
  flag[3] <- FALSE
  dt <- data.table::data.table(id=sprintf("r%04d", seq_len(n)), amount=amount, flag=flag)
  src <- dataset(dt, id="observations", key="id", grain="id", lineage="probe", qualifications="q")
  doc <- document(list(src), id="admit")
  expect_identical(doc$sources[[1]]$rows[[1]]$values$amount, list(raw="0", type="integer"))
  expect_identical(doc$sources[[1]]$rows[[17]]$values$amount, list(raw=NULL, type="missing"))
  expect_identical(doc$sources[[1]]$rows[[2]]$values$flag, list(raw=NULL, type="missing"))
  expect_identical(doc$sources[[1]]$rows[[3]]$values$flag, list(raw="false", type="boolean"))
  doc$sources[[1]]$rows[[10]]$values$amount <- list(type="integer", raw="1.5")
  expect_error(validate(doc), "INTEGER_RAW")
})

test_that("columnar admission keeps a suppressed cell beside an integer zero", {
  src <- dataset(data.table::data.table(id=c("a", "b"), amount=c(0L, 1L), flag=c(TRUE, NA)), id="observations", key="id", grain="id", lineage="probe", qualifications="q")
  src$rows[[2]]$values$amount <- list(type="suppressed", raw=NULL, reason="privacy")
  doc <- document(list(src), id="suppressed-zero")
  expect_identical(doc$sources[[1]]$rows[[1]]$values$amount, list(raw="0", type="integer"))
  held <- doc$sources[[1]]$rows[[2]]$values$amount
  expect_identical(held$type, "suppressed")
  expect_identical(held$raw, NULL)
  expect_identical(held$reason, "privacy")
  expect_identical(doc$sources[[1]]$rows[[2]]$values$flag$type, "missing")
  src$rows[[2]]$values$amount$reason <- ""
  expect_error(validate(document(list(src), id="empty-reason")), "SUPPRESSION_CONTRACT")
})

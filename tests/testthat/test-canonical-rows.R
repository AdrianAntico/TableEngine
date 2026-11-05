test_that("large canonical rows match jsonlite and a changed row is not served from the cache", {
  n <- 4001L
  period <- rep(c("Q1", "Q2"), length.out=n)
  period[2] <- "say \"hi\"\nnext"
  period[3] <- "a\\b"
  period[4] <- "caf\u00e9"
  period[5] <- "\u0001"
  amount <- as.integer(seq_len(n))
  amount[c(1, 17)] <- c(0L, NA_integer_)
  rate <- rep(0.1, n)
  rate[2] <- NA_real_
  rate[3] <- 1/3
  rate[4] <- -0
  rate[5] <- 1e-20
  flag <- rep(TRUE, n)
  flag[2] <- NA
  flag[3] <- FALSE
  dt <- data.table::data.table(period=period, id=sprintf("r%04d", seq_len(n)), amount=amount, rate=rate, flag=flag)
  src <- dataset(dt, id="observations", key="id", grain="id", lineage="probe", qualifications="q")
  notes <- dataset(data.table::data.table(parent_id="r0001", text="a\\b\"c"), id="notes", key="parent_id", grain="parent_id", lineage="probe", qualifications="n")
  doc <- document(list(src, notes), id="wide")
  direct <- TableEngine:::.ti_json_large(doc)
  expect_false(is.null(direct))
  expect_identical(TableEngine:::ti_json(doc), direct)
  slow_doc <- doc
  slow_doc$sources <- lapply(doc$sources, function(s) s)
  slow_doc$sources[[1]]$rows <- TableEngine:::.ti_bare_rows(doc$sources[[1]]$rows)
  expect_false(is.null(attr(doc$sources[[1]]$rows, "te_rows_json", exact=TRUE)))
  expect_identical(direct, TableEngine:::ti_json(slow_doc))
  path <- tempfile(fileext=".json")
  save_document(doc, path)
  reopened <- load_document(path)
  unlink(path)
  expect_identical(reopened$sources[[1]]$rows[[1]]$values$amount, list(raw="0", type="integer"))
  expect_identical(reopened$sources[[1]]$rows[[17]]$values$amount, list(raw=NULL, type="missing"))
  expect_identical(reopened$sources[[1]]$rows[[2]]$values$period$raw, "say \"hi\"\nnext")
  expect_identical(reopened$sources[[2]]$rows[[1]]$values$text$raw, "a\\b\"c")
  expect_identical(reopened$sources[[1]]$rows[[3]]$values$period$raw, "a\\b")
  expect_identical(reopened$sources[[1]]$rows[[4]]$values$period$raw, "caf\u00e9")
  expect_identical(reopened$sources[[1]]$rows[[5]]$values$period$raw, "\u0001")
  expect_identical(reopened$sources[[1]]$rows[[3]]$values$rate, doc$sources[[1]]$rows[[3]]$values$rate)
  expect_identical(reopened$sources[[1]]$rows[[4]]$values$rate, doc$sources[[1]]$rows[[4]]$values$rate)
  expect_identical(reopened$sources[[1]]$rows[[5]]$values$rate, doc$sources[[1]]$rows[[5]]$values$rate)
  expect_identical(reopened$sources[[1]]$rows[[2]]$values$flag, doc$sources[[1]]$rows[[2]]$values$flag)
  expect_identical(reopened$sources[[1]]$rows[[3]]$values$flag, doc$sources[[1]]$rows[[3]]$values$flag)
  expect_true(TableEngine:::.ti_is_columnar(reopened$sources[[1]]$rows))
  expect_false(TableEngine:::.ti_is_columnar(reopened$sources[[2]]$rows))
  doc$sources[[1]]$rows[[1]]$values$amount$raw <- "mutated-value"
  expect_null(TableEngine:::.ti_json_large(doc))
  expect_true(grepl("\"raw\":\"mutated-value\"", TableEngine:::ti_json(doc), fixed=TRUE))
})

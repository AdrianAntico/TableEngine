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

test_that("a columnar proposal commits against the validation key and rejects a real edit", {
  n <- 4001L
  dt <- data.table::data.table(
    id=sprintf("r%04d", seq_len(n)),
    region=rep(c("North", "South"), length.out=n),
    amount=as.integer(seq_len(n))
  )
  doc <- document(list(dataset(dt, id="observations", key="id", grain="id", lineage="probe", qualifications="q")), id="wide")
  expect_false(is.null(TableEngine:::.ti_live_address(doc)))
  proposal <- propose(doc, expected_revision=0L, operation_id="group", changes=list(mode="grouped", rows=list("region")))
  expect_false(is.null(TableEngine:::.ti_live_address(doc)))
  expect_identical(TableEngine:::.ti_proposal_digest(doc), proposal$binding$base_fingerprint)
  committed <- commit_proposal(doc, proposal)
  expect_identical(committed$layout$mode, "grouped")
  expect_identical(committed$revision, 1L)
  expect_identical(doc$revision, 0L)
  expect_true(TableEngine:::.ti_is_columnar(committed$sources[[1]]$rows))
  expect_identical(doc$sources[[1]]$rows[[2]]$values$amount, list(raw="2", type="integer"))
  committed$sources[[1]]$rows[[2]]$values$amount <- list(raw="7", type="integer")
  expect_identical(doc$sources[[1]]$rows[[2]]$values$amount, list(raw="2", type="integer"))
  doc$sources[[1]]$rows[[1]]$values$amount <- list(raw="9", type="integer")
  expect_error(commit_proposal(doc, proposal), "PROPOSAL_BASE_CHANGED")
})

test_that("a columnar pivot groups on the stored columns", {
  n <- 4001L
  amount <- as.integer(seq_len(n))
  amount[17] <- NA_integer_
  dt <- data.table::data.table(
    id=sprintf("r%04d", seq_len(n)),
    region=rep(c("North", "South"), length.out=n),
    period=rep(c("2024", "2025", "2026"), length.out=n),
    amount=amount
  )
  doc <- document(list(dataset(dt, id="observations", key="id", grain="id", lineage="probe", qualifications="q")), id="wide")
  reduction <- pivot_measure("amount", "sum", authority="Owner", missing="exclude")
  proposal <- propose_pivot(doc, rows="region", columns="period", pivot_measure=list(reduction), expected_revision=0L, operation_id="pivot", rows_are_disjoint=TRUE, totals=list(list(rows_depth=0, columns_depth=0)))
  pivoted <- commit_proposal(doc, proposal)
  detail <- Filter(function(row) row$kind=="detail", preview(pivoted)$pivot)
  oracle <- dt[!is.na(amount), .(total=sum(as.numeric(amount))), by=.(region, period)]
  expect_length(detail, nrow(oracle))
  for (i in seq_len(nrow(oracle))) {
    hit <- Filter(function(row) identical(row$coordinates$region$raw, oracle$region[[i]]) && identical(row$coordinates$period$raw, oracle$period[[i]]), detail)
    expect_length(hit, 1L)
    expect_equal(as.numeric(hit[[1]]$values$amount$raw), oracle$total[[i]])
  }
  grand <- Filter(function(row) row$kind=="total", preview(pivoted)$pivot)
  expect_length(grand, 1L)
  expect_equal(as.numeric(grand[[1]]$values$amount$raw), sum(as.numeric(amount), na.rm=TRUE))
})

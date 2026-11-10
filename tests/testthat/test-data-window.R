library(TableEngine)
library(data.table)

window_frame <- function() {
  data.table(
    label = c("North", "South", "West", "East"),
    amount = c(1.5, -0, NA_real_, 4),
    n = c(2, 3, 4, 5)
  )
}

test_that("a payload window keeps exact values and does not drop admitted rows", {
  table <- Table(window_frame(), DataWindowParams = DataWindowParams(offset = 1L, limit = 2L))
  plain <- Table(window_frame())
  expect_identical(Inspect(table)$nrow, 4L)
  expect_identical(values_digest(table), values_digest(plain))
  payload <- grid_payload(table)
  full <- grid_payload(table, DataWindowParams = NULL)
  expect_identical(payload$count, 2L)
  expect_identical(payload$fullCount, 4L)
  expect_identical(full$count, 4L)
  expect_identical(full$window$materialization, "full")
  expect_identical(full$virtualization$paint, "document")
  expect_identical(payload$window$materialization, "window")
  expect_identical(payload$window$sort, "host")
  expect_identical(payload$window$export, "host")
  expect_identical(as.character(payload$ids), c("r2", "r3"))
  expect_identical(as.character(payload$text$label), c("South", "West"))
  expect_identical(as.character(payload$text$amount), as.character(full$text$amount)[2:3])
  expect_identical(as.character(payload$sort$amount), as.character(full$sort$amount)[2:3])
  html <- Render(table, embed = TRUE, id = "clinic")
  expect_true(grepl("Previous window", html, fixed = TRUE))
  expect_true(grepl("data-materialization=\"window\"", html, fixed = TRUE))
  expect_true(grepl("data-rows=\"2\"", html, fixed = TRUE))
  expect_true(grepl("data-full-count=\"4\"", html, fixed = TRUE))
  expect_false(grepl("North", paste(payload$text$label, collapse = " "), fixed = TRUE))
})

test_that("a host window declares the full count without inventing rows", {
  page <- data.table(label = c("South", "West"), amount = c(-0, NA_real_), n = c(3, 4))
  table <- Table(page, DataWindowParams = DataWindowParams(offset = 1L, fullCount = 100000L))
  payload <- grid_payload(table)
  expect_identical(Inspect(table)$nrow, 2L)
  expect_identical(payload$count, 2L)
  expect_identical(payload$fullCount, 100000L)
  expect_identical(as.character(payload$ids), c("r2", "r3"))
  expect_identical(length(payload$text$label), 2L)
  expect_true(startsWith(as.character(payload$text$amount)[[1]], "-0"))
})

test_that("window bounds refuse a hidden frame and a sliced hierarchy", {
  expect_error(DataWindowParams(limit = 0L), "WINDOW_BOUND")
  expect_error(DataWindowParams(limit = 10001L), "WINDOW_BOUND")
  hidden <- Table(window_frame(), DataWindowParams = DataWindowParams(fullCount = 2L))
  expect_error(grid_payload(hidden), "WINDOW_COUNT")
  hierarchical <- Table(
    window_frame(),
    HierarchyStyleParams = HierarchyStyleParams("label"),
    DataWindowParams = DataWindowParams(limit = 2L)
  )
  expect_error(Render(hierarchical), "WINDOW_HIERARCHY")
  hosted <- Table(
    data.table(label = c("South", "West"), amount = c(2, 3), n = c(2L, 3L)),
    HierarchyStyleParams = HierarchyStyleParams("label"),
    DataWindowParams = DataWindowParams(offset = 1L, fullCount = 4L)
  )
  payload <- grid_payload(hosted)
  expect_identical(payload$count, 2L)
  expect_identical(payload$fullCount, 4L)
  expect_identical(payload$tree$mode, "depth")
})

test_that("a window remaps marks, round-trips, and file csv keeps every admitted row", {
  rows <- data.table(
    label = c("North", "South", "West", "East"),
    amount = c(0, 20, 5, 30),
    n = 1:4
  )
  table <- Table(
    rows,
    DataWindowParams = DataWindowParams(offset = 1L, limit = 2L),
    ConditionalStyleParams = ConditionalStyleParams("amount", "gt", 10, fill = "#FF6E76"),
    CellStyleParams = CellStyleParams(row = 2L, column = "amount", note = "supplied")
  )
  payload <- grid_payload(table)
  expect_identical(vapply(payload$marks, function(mark) mark$row, integer(1)), 1L)
  expect_identical(payload$cells[[1]]$row, 1L)
  expect_identical(payload$cells[[1]]$note, "supplied")
  cleared <- Update(table, DataWindowParams = NULL)
  expect_null(cleared$presentation$DataWindowParams)
  expect_identical(values_digest(cleared), values_digest(table))
  expect_identical(grid_payload(cleared)$count, 4L)
  csv <- tempfile(fileext = ".csv")
  Export(table, csv, format = "csv")
  expect_length(readLines(csv), 5L)
  path <- tempfile(fileext = ".json")
  Save(table, path)
  opened <- Open(path)
  expect_equal(opened$presentation$DataWindowParams$offset, 1)
  expect_equal(opened$presentation$DataWindowParams$limit, 2)
  expect_identical(as.character(grid_payload(opened)$ids), c("r2", "r3"))
  boot <- readChar(grid_assets()$boot, file.info(grid_assets()$boot)$size)
  expect_true(grepl("setEditable: setEditable", boot, fixed = TRUE))
  expect_true(grepl("applyWindow: applyWindow", boot, fixed = TRUE))
  expect_true(grepl("requestWindow: requestWindow", boot, fixed = TRUE))
})

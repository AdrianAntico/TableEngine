library(TableEngine)

clinic_frame <- function() {
  data.table::data.table(
    region=c("North", "North", "South", "South", "West"),
    service=c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
    visits=c(18420L, 3260L, 15110L, NA_integer_, 9080L),
    rate=c(0.184, 0.121, 0.207, 0.098, 0.156),
    revenue=c(240150, 81240.5, 198440, 22110, NA_real_))
}

test_that("a default page uses AG Grid and keeps editing off", {
  page <- Render(Table(clinic_frame()))
  expect_true(grepl('data-renderer="ag-grid-community"', page, fixed=TRUE))
  expect_true(grepl('data-ag-grid="36.3.0"', page, fixed=TRUE))
  expect_true(grepl('data-layout="autoHeight"', page, fixed=TRUE))
  expect_true(grepl('<input class="te-search"', page, fixed=TRUE))
  expect_true(grepl("te-columns", page, fixed=TRUE))
  expect_true(grepl("te-copy", page, fixed=TRUE))
  expect_true(grepl('"editable":false', page, fixed=TRUE))
})

test_that("layout follows row count and pagination", {
  short_page <- Render(Table(data.table::data.table(n=0:3)))
  longer_page <- Render(Table(data.table::data.table(n=0:39)))
  paged <- Table(clinic_frame(), InteractionParams=InteractionParams(pagination=TRUE, pageSize=5L))
  expect_true(grepl('data-layout="autoHeight"', short_page, fixed=TRUE))
  expect_true(grepl('data-layout="normal"', longer_page, fixed=TRUE))
  expect_true(grepl('data-layout="normal"', Render(paged), fixed=TRUE))
})

test_that("currency and percent on one property are refused", {
  expect_error(
    Table(data.table::data.table(amount=1), ColumnStyleParams=ColumnStyleParams("amount", currency="USD", percent=TRUE)),
    "FORMAT_CONFLICT: column amount cannot use currency and percent together", fixed=TRUE)
})

test_that("interaction overrides are written into the page", {
  quiet_page <- Render(Table(
    clinic_frame(),
    InteractionParams=InteractionParams(filtering=FALSE, search=FALSE, selection="none", reordering=FALSE)))
  expect_false(grepl('<input class="te-search"', quiet_page, fixed=TRUE))
  expect_true(grepl('"filtering":false', quiet_page, fixed=TRUE))
  expect_true(grepl('"selection":"none"', quiet_page, fixed=TRUE))
  multiple_page <- Render(Table(
    clinic_frame(),
    InteractionParams=InteractionParams(selection="multiple", editable=TRUE)))
  expect_true(grepl('"selection":"multiple"', multiple_page, fixed=TRUE))
  expect_true(grepl('"editable":true', multiple_page, fixed=TRUE))
})

test_that("an integer above 2^53 stays an exact decimal when bit64 is installed", {
  skip_if_not(requireNamespace("bit64", quietly=TRUE), "bit64 is not installed")
  exact <- Table(data.table::data.table(n=bit64::as.integer64(c("9007199254740993", "0"))))
  expect_true(grepl("9007199254740993", Render(exact), fixed=TRUE))
  expect_identical(exact$columns$n[[1]], "9007199254740993")
})

test_that("embed fragment, assets, and frame replacement match the guide", {
  plain <- Table(clinic_frame())
  kept <- values_digest(plain)
  restyled <- Update(plain, theme="journal", density="compact")
  path <- tempfile(fileext=".json")
  Save(restyled, path)
  reopened <- Open(path)
  expect_identical(values_digest(reopened), kept)
  expect_identical(Inspect(reopened)$theme, "journal")
  fragment <- Render(reopened, embed=TRUE, id="clinic")
  assets <- grid_assets()
  expect_false(grepl("<!DOCTYPE html>", fragment, fixed=TRUE))
  expect_false(grepl("ag-grid-community.min.js", fragment, fixed=TRUE))
  expect_true(grepl('TableEngineGrid.mount("clinic")', fragment, fixed=TRUE))
  expect_identical(assets$version, "36.3.0")
  expect_identical(assets$enterprise, FALSE)
  expect_identical(assets$license, "MIT")
  expect_true(file.exists(assets$script))
  replaced <- Update(plain, data=data.table::copy(clinic_frame())[, visits := visits + 1L])
  expect_false(identical(values_digest(replaced), values_digest(plain)))
})

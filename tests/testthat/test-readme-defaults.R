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

test_that("a short default page exports without a row window or a jump box", {
  page <- Render(Table(clinic_frame()))
  expect_true(grepl('class="te-export"', page, fixed=TRUE))
  expect_true(grepl('class="te-reset"', page, fixed=TRUE))
  expect_false(grepl('class="te-visible-rows"', page, fixed=TRUE))
  expect_false(grepl('class="te-jump"', page, fixed=TRUE))
  expect_true(grepl('"export":true', page, fixed=TRUE))
  expect_true(grepl('"visibleRows":"auto"', page, fixed=TRUE))
})

test_that("visible rows, pagination, and jump are separate controls", {
  wide <- Render(Table(data.table::data.table(c0=1, c1=1, c2=1, c3=1, c4=1, c5=1, c6=1, c7=1)))
  expect_true(grepl('class="te-jump"', wide, fixed=TRUE))
  long_page <- Render(Table(data.table::data.table(n=0:29)))
  expect_true(grepl('class="te-visible-rows"', long_page, fixed=TRUE))
  window <- Render(Table(
    data.table::data.table(n=0:29),
    InteractionParams=InteractionParams(visibleRows=10L)))
  expect_true(grepl('data-layout="normal"', window, fixed=TRUE))
  expect_true(grepl('data-rows="30"', window, fixed=TRUE))
  expect_true(grepl('<option value="10" selected>10</option>', window, fixed=TRUE))
  paged <- Render(Table(clinic_frame(), InteractionParams=InteractionParams(pagination=TRUE, pageSize=5L)))
  expect_true(grepl('class="te-page-size"', paged, fixed=TRUE))
  expect_true(grepl('<option value="5" selected>5</option>', paged, fixed=TRUE))
  expect_false(grepl('class="te-visible-rows"', paged, fixed=TRUE))
})

test_that("a quiet long table scrolls without the row widget", {
  page <- Render(Table(
    data.table::data.table(n=0:29),
    InteractionParams=InteractionParams(
      search=FALSE, filtering=FALSE, columnVisibility=FALSE, pinning=FALSE, copy=FALSE, export=FALSE)))
  expect_false(grepl('class="te-visible-rows"', page, fixed=TRUE))
  expect_false(grepl('<div class="te-toolbar">', page, fixed=TRUE))
  expect_true(grepl('data-layout="normal"', page, fixed=TRUE))
})

test_that("turning toolbar controls off removes the toolbar", {
  page <- Render(Table(
    data.table::data.table(a=1, b=2, c=3, d=4),
    InteractionParams=InteractionParams(export=FALSE, search=FALSE, copy=FALSE, columnVisibility=FALSE, pinning=FALSE)))
  expect_false(grepl('<div class="te-toolbar">', page, fixed=TRUE))
})

test_that("group show is explicit and unknown values are refused", {
  page <- Render(Table(
    data.table::data.table(jan=1, feb=2),
    HeaderPathParams=HeaderPathParams(c("jan", "feb"), c("2024", "Q1")),
    ColumnStyleParams=ColumnStyleParams(c("jan", "feb"), groupShow=c(jan="closed", feb="open"))))
  expect_true(grepl('"groupShow":"closed"', page, fixed=TRUE))
  expect_true(grepl('"groupShow":"open"', page, fixed=TRUE))
  expect_error(ColumnStyleParams("jan", groupShow="sideways"), "GROUP_SHOW", fixed=TRUE)
  expect_error(InteractionParams(visibleRows=12), "VISIBLE_ROWS", fixed=TRUE)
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

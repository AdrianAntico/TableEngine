ledger <- function() {
  ThemeParams(
    "ledger", extends="journal",
    TitleStyleParams=TitleStyleParams(text="From the theme", fontSize=30L, fontFamily="Georgia, serif"),
    ColumnStyleParams=ColumnStyleParams(column="*", digits=2L, color="#111111"),
    HeaderStyleParams=HeaderStyleParams(fill="#F7F1E5")
  )
}
frame <- function() data.table::data.table(account=c("Cash", "Fees"), amount=c(19.5, NA_real_))

grid_payload <- function(html) {
  marker <- 'id="te-grid-payload">'
  start <- regexpr(marker, html, fixed=TRUE)
  rest <- substring(html, start + nchar(marker), nchar(html))
  end <- regexpr("</script>", rest, fixed=TRUE)
  substring(rest, 1L, end - 1L)
}

test_that("theme defaults apply and a table property replaces one field", {
  table <- Table(frame(), ThemeParams=ledger())
  html <- Render(table)
  expect_true(grepl("From the theme", html, fixed=TRUE))
  expect_true(grepl("--te-title-size: 30px", html, fixed=TRUE))
  expect_true(grepl('"amount":["19.50",null]', grid_payload(html), fixed=TRUE))
  expect_true(grepl("background:#F7F1E5", html, fixed=TRUE))
  expect_true(grepl("color:#111111", html, fixed=TRUE))
  expect_true(grepl("font-family:Georgia, serif", html, fixed=TRUE))
  expect_identical(theme_tokens(ledger())$font_family, theme_tokens("journal")$font_family)
  expect_identical(theme_tokens(ledger())$title_family, "Georgia, serif")
  named <- Update(table, title="From the table", ColumnStyleParams=ColumnStyleParams("amount", digits=0L))
  named_html <- Render(named)
  expect_true(grepl("From the table", named_html, fixed=TRUE))
  expect_false(grepl("From the theme", named_html, fixed=TRUE))
  named_payload <- grid_payload(named_html)
  expect_true(grepl('"amount":["20",null]', named_payload, fixed=TRUE))
  expect_false(grepl("19.50", named_payload, fixed=TRUE))
  expect_identical(values_digest(named), values_digest(table))
})

test_that("NULL resets a theme default and a cell color overrides the column", {
  table <- Table(frame(), ThemeParams=ledger(), title="Ledger")
  cleared <- Update(table, ColumnStyleParams=ColumnStyleParams("amount", digits=NULL), title=NULL)
  html <- Render(cleared)
  expect_true(grepl('"amount":["19.50",null]', grid_payload(html), fixed=TRUE))
  expect_true(grepl("From the theme", html, fixed=TRUE))
  expect_null(cleared$presentation$ColumnStyleParams$amount$digits)
  expect_true("digits" %in% names(cleared$presentation$ColumnStyleParams$amount))
  painted <- Update(table, CellStyleParams=CellStyleParams(1L, "amount", color="#9A3412"))
  body <- Render(painted)
  expect_true(regexpr("color:#111111", body, fixed=TRUE) < regexpr("color:#9A3412", body, fixed=TRUE))
  expect_true(grepl('"amount":["19.50",null]', grid_payload(body), fixed=TRUE))
  expect_true(grepl('setAttribute("data-missing", "true")', body, fixed=TRUE))
  expect_false(grepl(">0<", grid_payload(body), fixed=TRUE))
})

test_that("a star targets every column and an unknown theme column is refused", {
  starred <- Table(frame(), ColumnStyleParams=ColumnStyleParams("*", digits=2L))
  expect_identical(starred$presentation$ColumnStyleParams$account$digits, 2L)
  expect_identical(starred$presentation$ColumnStyleParams$amount$digits, 2L)
  expect_false("*" %in% names(starred$presentation$ColumnStyleParams))
  expect_error(Table(frame(), ThemeParams=ThemeParams("missing", extends="journal", ColumnStyleParams=ColumnStyleParams("absent", digits=1L))), "COLUMN_UNKNOWN")
  expect_error(Table(frame(), title="One", TitleStyleParams=TitleStyleParams(text="Other")), "TITLE_CONFLICT")
})

test_that("a column annotation is drawn and save keeps the theme", {
  table <- Table(
    frame(), ThemeParams=ledger(), title="Ledger",
    AnnotationStyleParams=AnnotationStyleParams(c("Table note.", "Amount note."), column=c(NA, "amount"))
  )
  html <- Render(table)
  expect_true(grepl("<p class=\"te-annotation\">Table note.</p>", html, fixed=TRUE))
  expect_true(grepl("id=\"an-1\"><sup>1</sup> Amount note.</p>", html, fixed=TRUE))
  expect_true(grepl('"id":"amount","marks":["1"]', grid_payload(html), fixed=TRUE))
  path <- tempfile(fileext=".json")
  Save(table, path)
  opened <- Open(path)
  expect_identical(Render(opened), html)
  expect_identical(values_digest(opened), values_digest(table))
})

test_that("a table header replaces the theme header", {
  table <- Table(frame(), ThemeParams=ledger(), HeaderStyleParams=HeaderStyleParams(fill="#112233"))
  html <- Render(table)
  expect_true(grepl("background:#112233", html, fixed=TRUE))
  expect_false(grepl("background:#F7F1E5", html, fixed=TRUE))
})

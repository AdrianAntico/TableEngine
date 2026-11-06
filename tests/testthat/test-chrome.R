library(TableEngine)

frame <- function() data.table::data.table(account="Cash", amount=19.5)

testthat::test_that("a theme name and a ThemeParams object stay distinct", {
  named <- Table(frame(), theme="journal", title="Named")
  room <- ThemeParams("room", extends="journal", TitleStyleParams=TitleStyleParams(fontSize=30L))
  built <- Table(frame(), ThemeParams=room, title="Derived")
  testthat::expect_identical(named$presentation$theme$name, "journal")
  testthat::expect_identical(built$presentation$theme$name, "room")
  testthat::expect_true(grepl("--te-title-size: 30px", Render(built), fixed=TRUE))
  testthat::expect_error(Table(frame(), theme="editorial", ThemeParams=room), "THEME_CONFLICT")
  testthat::expect_false("Theme" %in% getNamespaceExports("TableEngine"))
  testthat::expect_false("ColumnStyle" %in% getNamespaceExports("TableEngine"))
})

testthat::test_that("chrome is painted and a clear survives a theme change", {
  table <- Table(frame(), theme="journal", ChromeParams=ChromeParams(
    background="#102030", surface="#F7F1E5", gridStyle="dashed", radius=12L, padding=20L,
    palette=c("#AA1122", "#2244AA", "#228844")))
  html <- Render(table)
  testthat::expect_true(grepl("--te-background: #102030", html, fixed=TRUE))
  testthat::expect_true(grepl("--te-surface: #F7F1E5", html, fixed=TRUE))
  testthat::expect_true(grepl("--te-radius: 12px", html, fixed=TRUE))
  testthat::expect_true(grepl("--te-pad-x: 20px", html, fixed=TRUE))
  testthat::expect_true(grepl("1px dashed", html, fixed=TRUE))
  testthat::expect_true(grepl("te-palette", html, fixed=TRUE))
  testthat::expect_true(grepl("#AA1122,#2244AA,#228844", html, fixed=TRUE))
  cleared <- Update(table, ChromeParams=ChromeParams(background=NULL))
  changed <- Update(cleared, theme="ember")
  rendered <- Render(changed)
  testthat::expect_true(grepl("--te-background: transparent", rendered, fixed=TRUE))
  testthat::expect_identical(values_digest(changed), values_digest(table))
  path <- file.path(tempdir(), "te-chrome-r.json")
  Save(changed, path)
  testthat::expect_identical(Render(Open(path)), rendered)
})

testthat::test_that("chrome conflicts are refused", {
  testthat::expect_error(ChromeParams(emphasis="#111111", palette="#222222"), "CHROME_CONFLICT")
  testthat::expect_error(Table(frame(), TextStyleParams=TextStyleParams(color="#111111"), ChromeParams=ChromeParams(foreground="#222222")), "CHROME_CONFLICT")
  testthat::expect_error(ChromeParams(palette=character()), "PALETTE_VALUE")
  testthat::expect_error(ChromeParams(gridStyle="double"), "GRID_STYLE")
})

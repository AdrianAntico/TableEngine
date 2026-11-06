# Mixed-session contract. PlotEngine is not a TableEngine dependency.
# Qualified calls are the supported way to use both packages in one process.
local({
  args <- commandArgs(trailingOnly=TRUE)
  if (length(args) < 2L) stop("usage: coexistence.R <tableengine-lib> <plotengine-lib> <receipt.json>")
  lib_te <- args[[1]]
  lib_pe <- args[[2]]
  receipt_path <- args[[3]]
  assign(".lib.loc", unique(c(lib_te, lib_pe, .libPaths())), envir=environment(.libPaths))
  .libPaths(unique(c(lib_te, lib_pe, .libPaths())))
  suppressPackageStartupMessages({
    library(TableEngine, lib.loc=lib_te)
    library(PlotEngine, lib.loc=lib_pe)
  })
  shared <- sort(intersect(getNamespaceExports("TableEngine"), getNamespaceExports("PlotEngine")))
  required <- c("Export", "Open", "Render", "Save", "Update")
  if (!all(required %in% shared)) stop("missing shared names")
  if (!all(c("ThemeParams", "TitleStyleParams", "TextStyleParams", "ChromeParams", "ColumnStyleParams") %in% getNamespaceExports("TableEngine"))) stop("missing TableEngine params")
  if (any(c("Theme", "TitleStyle", "TextStyle", "ColumnStyle") %in% getNamespaceExports("TableEngine"))) stop("obsolete TableEngine alias")
  for (name in required) {
    if (identical(getExportedValue("TableEngine", name), getExportedValue("PlotEngine", name))) stop(paste("same function", name))
  }
  if (!identical(Update, getExportedValue("PlotEngine", "Update"))) stop("attachment order did not mask Update")
  if (identical(Update, getExportedValue("TableEngine", "Update"))) stop("TableEngine Update was masked into PlotEngine")
  detach("package:PlotEngine", unload=FALSE)
  detach("package:TableEngine", unload=FALSE)
  suppressPackageStartupMessages({
    library(PlotEngine, lib.loc=lib_pe)
    library(TableEngine, lib.loc=lib_te)
  })
  if (!identical(Update, getExportedValue("TableEngine", "Update"))) stop("reverse attachment did not mask Update")
  frame <- data.table::data.table(model=c("ridge", "forest"), rmse=c(0.184, 0.121))
  table <- TableEngine::Table(frame, theme="nocturne", TitleStyleParams=TableEngine::TitleStyleParams(text="Model Performance", fontSize=22L), ColumnStyleParams=TableEngine::ColumnStyleParams("rmse", digits=3L))
  table <- TableEngine::Update(table, ColumnStyleParams=TableEngine::ColumnStyleParams("rmse", digits=4L))
  chart <- PlotEngine::Bars(data=frame, x="model", y="rmse", theme="studio", TitleStyle=PlotEngine::TitleStyle(text="Model Performance"))
  chart <- PlotEngine::Update(chart, TitleStyle=PlotEngine::TitleStyle(text="Model Performance"))
  dir <- tempfile("te-coexist-")
  dir.create(dir)
  table_path <- file.path(dir, "table.json")
  chart_path <- file.path(dir, "chart.rds")
  TableEngine::Save(table, table_path)
  PlotEngine::Save(chart, chart_path)
  reopened_table <- TableEngine::Open(table_path)
  reopened_chart <- PlotEngine::Open(chart_path)
  if (!identical(TableEngine::values_digest(reopened_table), TableEngine::values_digest(table))) stop("table reopen changed values")
  if (!grepl("0.1840", TableEngine::Render(reopened_table), fixed=TRUE)) stop("table render lost digits")
  if (!inherits(reopened_chart, "vi_visualization") && !inherits(reopened_chart, "vi_chart")) stop("chart reopen class")
  option <- PlotEngine::PlotOption(reopened_chart)
  title <- option$title$text
  if (is.null(title) || !grepl("Model Performance", paste(unlist(title), collapse=" "), fixed=TRUE)) stop("chart title was not kept")
  receipt <- list(
    shared=as.list(shared),
    required=as.list(required),
    table_theme=TableEngine::Inspect(reopened_table)$theme,
    chart_class=class(reopened_chart)[[1]],
    qualified=TRUE
  )
  jsonlite::write_json(receipt, receipt_path, auto_unbox=TRUE, pretty=TRUE)
  cat(paste(shared, collapse=","), "\n")
})

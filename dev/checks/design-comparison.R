# Export the same supplied scores from installed PlotEngine and TableEngine.
# Usage: Rscript dev/checks/design-comparison.R PLOTENGINE_LIB TABLEENGINE_LIB OUTPUT
args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 3L) stop("PLOTENGINE_LIB TABLEENGINE_LIB OUTPUT required")
plot_lib <- normalizePath(args[[1]], winslash="/")
table_lib <- normalizePath(args[[2]], winslash="/")
output <- args[[3]]
if (dir.exists(output) || file.exists(output)) stop("File exists")
.libPaths(c(plot_lib, table_lib, .libPaths()))
suppressPackageStartupMessages(library(PlotEngine, lib.loc=plot_lib))
suppressPackageStartupMessages(library(TableEngine, lib.loc=table_lib))
stopifnot(
  startsWith(normalizePath(find.package("PlotEngine"), winslash="/"), plot_lib),
  startsWith(normalizePath(find.package("TableEngine"), winslash="/"), table_lib),
  !identical(PlotEngine::Update, TableEngine::Update),
  !identical(PlotEngine::Export, TableEngine::Export),
  !identical(PlotEngine::Theme, TableEngine::ThemeParams),
  identical(formals(PlotEngine::Lines)$theme, "nocturne"),
  is.null(formals(TableEngine::Table)$theme)
)
dir.create(output)
frame <- data.table::data.table(model=c("ridge", "forest", "boosted"), rmse=c(0.184, 0.121, 0.098))
names <- c("nocturne", "studio", "editorial", "journal", "clinical")
for (name in names) {
  chart <- PlotEngine::Lines(
    frame, x="model", y="rmse", theme=name,
    TitleStyle=PlotEngine::TitleStyle(text="Model performance")
  )
  table <- TableEngine::Table(
    frame, theme=name, title="Model performance",
    subtitle="Supplied scores. Lower error is not a declared preference.",
    ColumnStyleParams=TableEngine::ColumnStyleParams("rmse", digits=3L, header="RMSE")
  )
  stopifnot(identical(TableEngine::values_digest(table), TableEngine::values_digest(TableEngine::Update(table, theme="studio"))))
  PlotEngine::Export(chart, file.path(output, paste0("plot-", name, ".html")))
  TableEngine::Export(table, file.path(output, paste0("table-", name, ".html")))
}
jsonlite::write_json(list(
  plotengine=as.character(packageVersion("PlotEngine")),
  plotengine_lib=plot_lib,
  tableengine=as.character(packageVersion("TableEngine")),
  themes=names,
  coexistence="PlotEngine:: and TableEngine:: were both called. The shared names are distinct functions."
), file.path(output, "comparison.json"), auto_unbox=TRUE, pretty=TRUE)
cat("comparison", length(names), "\n")

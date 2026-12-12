# R witness for slides/1. This runs the Python writer and records executor python.
# Usage: Rscript dev/checks/slides-witness.R <output.pptx> [library]
args <- commandArgs(trailingOnly=TRUE)
output <- args[[1]]
if (length(args) >= 2L) .libPaths(c(normalizePath(args[[2]], winslash="/"), .libPaths()))
library(TableEngine)
frame <- data.table::data.table(endpoint=c("A", "B"), value=c(1.25, NA_real_), n=c(4L, 9L))
table <- Table(
  frame,
  title="Witness",
  caption="R witness",
  footnotes="Supplied.",
  ColumnStyleParams=ColumnStyleParams(c("value", "n"), minWidth=c(value=96L, n=120L), maxWidth=c(value=280L, n=320L), digits=c(value=2L))
)
manifest <- Export(
  table, output, format="pptx",
  SlideExportParams=SlideExportParams(values="exact", title=TRUE, caption=TRUE)
)
stopifnot(identical(manifest$contract, "slides/1"))
stopifnot(identical(manifest$executor, "python"))
stopifnot(identical(manifest$engine, "TableEngine"))
stopifnot(identical(manifest$editability, "native"))
cat(jsonlite::toJSON(manifest, auto_unbox=TRUE, null="null"))

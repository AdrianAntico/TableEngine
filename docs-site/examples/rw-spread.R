library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

rows <- read_rows("treasury.csv")
frame <- data.table(
  date = rows$date,
  dgs2 = as.numeric(rows$dgs2),
  dgs10 = as.numeric(rows$dgs10),
  spread = as.numeric(rows$spread)
)
table <- Table(
  frame,
  theme = "journal",
  title = "Treasury spread",
  subtitle = "The same 21 dates. The latest spread, on 2026-12-10, is 0.15.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("date", "dgs2", "dgs10", "spread"),
    header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
    digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L),
    width = c(date = 170L, dgs2 = 220L, dgs10 = 220L, spread = 220L)
  ),
  ConditionalStyleParams = ConditionalStyleParams(column = "spread", comparison = "lt", value = 0, fill = "#7a3040", color = "#fff6f7"),
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)

Export(table, "rw-spread.html")

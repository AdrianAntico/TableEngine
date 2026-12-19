library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

rows <- read_rows("unemployment.csv")
frame <- data.table(date = rows$date, rate = as.numeric(rows$rate))
table <- Table(
  frame,
  theme = "journal",
  title = "Unemployment rate",
  subtitle = "Published percent. The latest print is 2026-11-01: 4.0.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("date", "rate"),
    header = c(date = "Date", rate = "Rate"),
    digits = c(rate = 1L)
  ),
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)

Export(table, "rw-unemployment.html")

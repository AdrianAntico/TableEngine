library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
rows <- read_rows("co2_annual.csv")
frame <- data.table(year = as.integer(rows$year), mean = as.numeric(rows$mean), unc = as.numeric(rows$unc))
table <- Table(
  frame,
  theme = "journal",
  title = "Global annual mean CO2",
  subtitle = "Mean and supplied uncertainty, ppm. Not a confidence interval.",
  ColumnStyleParams = ColumnStyleParams(
    c("year", "mean", "unc"),
    header = c(year = "Year", mean = "Mean", unc = "Uncertainty"),
    digits = c(mean = 2L, unc = 2L)
  ),
  footnotes = "Supplied uncertainty is the published figure, in ppm. Not a confidence interval.",
  InteractionParams = quiet
)

Export(table, "rw-co2.html")

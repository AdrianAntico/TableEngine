library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

rows <- read_rows("gdp.csv")
frame <- data.table(country = rows$country, gdp = as.numeric(rows$gdp))
table <- Table(
  frame,
  theme = "editorial",
  title = "Gross domestic product, 2024",
  subtitle = "United States, 2024: 29298013000000 current US dollars.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("country", "gdp"),
    header = c(country = "Country", gdp = "GDP"),
    currency = c(gdp = "USD"),
    digits = c(gdp = 2L),
    grouping = c(gdp = TRUE)
  ),
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)

Export(table, "rw-gdp.html")

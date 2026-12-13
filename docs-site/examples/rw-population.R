library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
rows <- read_rows("population.csv")
frame <- data.table(
  region = rows$region,
  name = rows$name,
  depth = as.integer(rows$depth),
  population = rows$population
)
table <- Table(
  frame,
  theme = "journal",
  title = "Population, 2024",
  subtitle = "Region rows leave population empty. These figures are not a rollup.",
  HierarchyStyleParams = HierarchyStyleParams("depth"),
  ColumnStyleParams = ColumnStyleParams(
    c("region", "name", "depth", "population"),
    header = c(region = "Region", name = "Name", depth = "Depth", population = "Population")
  ),
  InteractionParams = quiet
)

Export(table, "rw-population.html")

library(TableEngine)
library(data.table)

quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
for (name in theme_names()) {
  Export(Table(clinic, theme = name, title = name, InteractionParams = quiet), sprintf("theme-%s.html", name))
}

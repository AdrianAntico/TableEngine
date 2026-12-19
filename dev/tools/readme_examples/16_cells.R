library(TableEngine)
library(data.table)

noted <- Table(
  data.table(
    region = c("North", "South", "West"),
    visits = c(18420L, 15110L, 9080L)
  ),
  theme = "slate",
  title = "Visits, with one note",
  ColumnStyleParams = ColumnStyleParams(
    column = "visits", header = "Visits", grouping = TRUE, digits = 0L
  ),
  CellStyleParams = CellStyleParams(
    row = 1L,
    column = "visits",
    fill = "#4992FF",
    note = "Includes the urgent-care site."
  ),
  ConditionalStyleParams = ConditionalStyleParams(
    column = "visits", comparison = "gt", value = 16000, fill = "#FF6E76"
  )
)
Export(noted, "noted.html")

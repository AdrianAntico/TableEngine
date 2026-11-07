library(TableEngine)
library(data.table)

window <- Table(
  data.table(
    region = rep(c("North", "South", "West", "North"), 10),
    service = rep(c("Primary", "Urgent"), 20),
    visits = 0:39
  ),
  InteractionParams = InteractionParams(visibleRows = 25L, pagination = FALSE)
)
Export(window, "window-table.html")

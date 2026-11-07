library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "North", "South", "South", "West"),
  service = c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
  visits = c(18420L, 3260L, 15110L, NA_integer_, 9080L),
  rate = c(0.184, 0.121, 0.207, 0.098, 0.156),
  revenue = c(240150, 81240.5, 198440, 22110, NA_real_)
)
multiple <- Table(
  clinic,
  InteractionParams = InteractionParams(selection = "multiple")
)
quiet <- Table(
  clinic,
  InteractionParams = InteractionParams(
    filtering = FALSE,
    search = FALSE,
    selection = "none",
    reordering = FALSE
  )
)
Export(multiple, "clinic-multiple.html")
Export(quiet, "clinic-quiet.html")

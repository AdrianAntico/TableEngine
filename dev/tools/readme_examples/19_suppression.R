library(TableEngine)
library(data.table)

small <- Table(
  data.table(id = c("north-1", "north-2"), amount = c(5L, 0L)),
  theme = "clinical",
  title = "A supplied zero, and a suppressed amount",
  subtitle = "The zero remains a value. The owner suppressed the second amount.",
  Authoring = Authoring(
    "observations", "id", "id", "Clinic owner", "Supplied counts."
  ),
  ColumnStyleParams = ColumnStyleParams(
    column = c("id", "amount"),
    header = c("Clinic", "Visits"),
    digits = c(amount = 0L)
  )
)
source <- annotate_source(
  authoring_document(small)$sources[[1]],
  suppressions = list(list(
    field = "amount",
    row_id = cell("north-2"),
    reason = "small cell"
  ))
)
document <- authoring_document(small)
document$sources[[1]] <- source
shown <- project_authoring(replace_authoring(small, document))
invisible(Render(shown))

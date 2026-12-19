library(TableEngine)
library(bit64)
library(data.table)

frame <- data.table(label = "Witness", value = as.integer64("9007199254740993"))
table <- Table(
  frame,
  theme = "studio",
  title = "Integer past 2^53",
  subtitle = "9007199254740993.",
  ColumnStyleParams = ColumnStyleParams(column = c("label", "value"), header = c(label = "Label", value = "Value"), digits = c(value = 0L)),
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)
Export(table, "witness.html")

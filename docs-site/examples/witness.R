library(TableEngine)
library(bit64)
library(data.table)

quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
frame <- data.table(label = "Witness", value = as.integer64("9007199254740993"))
table <- Table(
  frame,
  theme = "studio",
  title = "Integer past 2^53",
  subtitle = "The value was supplied. It is not a measurement.",
  ColumnStyleParams = ColumnStyleParams(c("label", "value"), header = c(label = "Label", value = "Value"), digits = c(value = 0L)),
  InteractionParams = quiet
)
Export(table, "witness.html")

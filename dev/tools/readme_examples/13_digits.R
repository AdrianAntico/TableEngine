library(TableEngine)
library(data.table)

ledger <- ThemeParams(
  name = "ledger",
  extends = "journal",
  ColumnStyleParams = ColumnStyleParams(column = "*", digits = 2L),
  HeaderStyleParams = HeaderStyleParams(fill = "#F7F1E5")
)
themed <- Table(
  data.table(account = "Cash", amount = 19.5),
  ThemeParams = ledger,
  title = "Theme default digits"
)
column_override <- Update(
  themed,
  title = "Column override",
  ColumnStyleParams = ColumnStyleParams(column = "amount", digits = 0L, color = "#9A3412")
)
cell_override <- Update(
  column_override,
  title = "Cell override",
  CellStyleParams = CellStyleParams(
    row = 1L, column = "amount", color = "#1D4ED8", fill = "#FEF3C7"
  )
)
cleared <- Update(
  themed,
  title = "Cleared digits",
  ColumnStyleParams = ColumnStyleParams(column = "amount", digits = NULL)
)
cleared <- Update(cleared, theme = "ember")
Export(themed, "theme-digits.html")
Export(column_override, "column-override.html")
Export(cell_override, "cell-override.html")
Export(cleared, "cleared-digits.html")

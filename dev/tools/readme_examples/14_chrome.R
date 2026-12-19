library(TableEngine)
library(data.table)

painted <- Table(
  data.table(account = "Cash", amount = 19.5),
  theme = "journal",
  title = "Painted chrome",
  subtitle = "Background, grid, radius, padding, and palette were supplied.",
  TitleStyleParams = TitleStyleParams(color = "#F4EFE4", fontSize = 28L),
  TextStyleParams = TextStyleParams(color = "#F4EFE4"),
  ChromeParams = ChromeParams(
    background = "#102030",
    surface = "#1C3148",
    foreground = "#F4EFE4",
    muted = "#D5CBB8",
    label = "#F4EFE4",
    border = "#E7C27A",
    grid = "#E7C27A",
    gridStyle = "dashed",
    radius = 16L,
    padding = 22L,
    palette = c("#E7C27A", "#7EB6FF", "#7DCEA0")
  ),
  ColumnStyleParams = ColumnStyleParams(column = "amount", digits = 2L, header = "Amount")
)
Export(painted, "painted-chrome.html")

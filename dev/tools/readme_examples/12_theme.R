library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "South", "West"),
  visits = c(18420L, 15110L, 9080L),
  rate = c(0.184, 0.207, 0.156)
)
derived <- Table(
  clinic,
  ThemeParams = ThemeParams(
    name = "room",
    extends = "nocturne",
    TitleStyleParams = TitleStyleParams(fontSize = 34, color = "#E7C27A"),
    TextStyleParams = TextStyleParams(fontSize = 16)
  ),
  title = "Nocturne, with a derived title",
  subtitle = "The background stays nocturne. The title and body sizes were supplied.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("visits", "rate"),
    grouping = c(visits = TRUE),
    digits = c(visits = 0L, rate = 1L),
    percent = c(rate = TRUE)
  )
)
theme_tokens("nocturne")$font_size
room <- derived$presentation$theme
theme_tokens(room)$font_size
theme_tokens(room)$title_size
Export(derived, "derived-theme.html")

library(TableEngine)
library(data.table)

clinic <- data.table(region = "North", visits = 18420L)
plain <- Table(clinic, title = "Regional clinic activity")
kept <- values_digest(plain)
restyled <- Update(plain, theme = "journal", density = "compact")
Save(restyled, "clinic-restyled.json")
reopened <- Open("clinic-restyled.json")
Export(reopened, "clinic-restyled.html")
Export(reopened, "clinic-restyled.csv", format = "csv")
identical(values_digest(reopened), kept)
Inspect(reopened)$theme
fragment <- Render(reopened, embed = TRUE, id = "clinic")
cat(fragment, file = "clinic-embed.html")
assets <- grid_assets()
assets[c("version", "license", "enterprise")]
replaced <- Update(plain, data = copy(clinic)[, visits := visits + 1L])
Export(replaced, "clinic-replaced.html")

library(TableEngine)
library(data.table)

clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
table <- Table(clinic, title = "Clinic visits")
Export(table, "exports.html")
Export(table, "exports.csv", format = "csv")

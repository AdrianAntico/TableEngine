library(TableEngine)
tbl <- Table(data.table::data.table(value=c(-0.0, 0.12345678901234567), label=c("a\nb", intToUtf8(233))))
path <- tempfile()
for (obj in list(tbl, ThemeParams(name="journal"))) {
  Save(obj, path)
  bytes <- readBin(path, "raw", file.size(path))
  stopifnot(identical(ArchiveBytes(obj), bytes), identical(ArchiveBytes(Open(path)), bytes))
}

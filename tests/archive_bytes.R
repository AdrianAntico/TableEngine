library(TableEngine)
tbl <- Table(data.table::data.table(value=c(-0.0, 0.12345678901234567), label=c("a\nb", intToUtf8(233))))
path <- tempfile()
for (obj in list(tbl, ThemeParams(name="journal"))) {
  Save(obj, path)
  bytes <- readBin(path, "raw", file.size(path))
  stopifnot(identical(ArchiveBytes(OpenBytes(bytes)), bytes))
  stopifnot(identical(ArchiveBytes(obj), bytes), identical(ArchiveBytes(Open(path)), bytes))
}

reject <- function(expr) tryCatch({force(expr); stop("accepted")}, error=conditionMessage)
for (wire in list(as.raw(255), charToRaw("{}"), charToRaw('{"x":1,"x":2}'),
                  charToRaw('{"x":NaN}'), charToRaw(path), c(bytes, as.raw(0)))) {
  writeBin(wire, path)
  error <- reject(OpenBytes(wire))
  stopifnot(error != "accepted", identical(error, reject(Open(path))))
}
unlink(path)

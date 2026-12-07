library(TableEngine)
ns <- asNamespace("TableEngine")
reference <- function(x) {
  json <- gsub("\\/", "/", ns$.te_json(x),fixed=TRUE)
  paste(strsplit(json, "<", fixed=TRUE)[[1]], collapse="\\u003c")
}
check <- function(x, fast=FALSE) {
  wire <- .Call(ns$te_grid_wire,x)
  if (fast) stopifnot(!is.null(wire))
  stopifnot(identical(ns$.te_grid_json(x),reference(x)))
}
for (x in list(NULL, 1L, 9999, FALSE, '"<tag>/',
               I(1L), I(2.0), I("A"), I(FALSE), I(character()),
               list(), structure(list(),names=character()),
               list(z=I(c("p","q")),A=42L,abc=list(NULL,TRUE),a="q\"uote")))
  check(x,TRUE)
for (x in list(list(n=-0.0),list(n=0.1234567890123456), list(n=NaN),
               list(n=NA_integer_), list(n=NA_character_), list(n=1e20),
               list(note="back\\slash"), list(note="a\nb"), list(note=intToUtf8(9731)),
               list(day=as.Date("2025-08-03")), list(n=factor("A")), list(n=matrix(1:4,2)),
               setNames(list(1,2),c("same","same")))) check(x)
for (rows in c(0L,1L,12L)) {
  tbl <- Table(data.table::data.table(item=rep('a<"b',rows),count=seq_len(rows)))
  check(grid_payload(tbl,NULL),TRUE)
}
cat("Grid wire matches the installed canonical encoder\n")

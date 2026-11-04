# Fresh-process identity retention.
# Receipt object.size is the retention measurement. gc() here is one final
# collection for that measurement, not a benchmark trial. Ncells and the OS
# working set are not required to fall.
args <- commandArgs(trailingOnly=TRUE)
.libPaths(c(args[[1]], .libPaths()))
library(TableEngine)
payload <- paste(rep("x", 200000L), collapse="")
document <- document(list(dataset(data.table::data.table(id="a1", note=payload), id="s", key="id", grain="id", lineage="owner", qualifications="supplied")))
validate(document)
held_receipts <- as.numeric(object.size(as.list(TableEngine:::.ti_bound)) + object.size(as.list(TableEngine:::.ti_source_fps)) + object.size(as.list(TableEngine:::.ti_receipt_gen)))
held_info <- runtime_cache_info()
rm(document, payload)
collected <- gc(full=TRUE)
released_receipts <- as.numeric(object.size(as.list(TableEngine:::.ti_bound)) + object.size(as.list(TableEngine:::.ti_source_fps)) + object.size(as.list(TableEngine:::.ti_receipt_gen)))
released_info <- runtime_cache_info()
cat(sprintf("held_receipt_bytes %s\n", held_receipts))
cat(sprintf("released_receipt_bytes %s\n", released_receipts))
cat(sprintf("identity_entries %s\n", released_info[["identity_entries"]]))
cat(sprintf("identity_bytes %s\n", released_info[["identity_bytes"]]))
cat(sprintf("gc_ncells_used %s\n", collected[1, "used"]))
cat(sprintf("gc_vcells_used %s\n", collected[2, "used"]))
if (released_receipts >= 200000 || released_info[["identity_bytes"]] >= 200000) stop("identity receipt retained the payload")

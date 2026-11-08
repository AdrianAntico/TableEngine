local({
  args <- commandArgs(trailingOnly = TRUE)
  if (length(args) < 4L) stop("SPEC_FIELD: arguments", call. = FALSE)
  lib <- args[[1]]
  spec_path <- args[[2]]
  out_path <- args[[3]]
  mode <- args[[4]]
  output <- if (length(args) >= 5L && nzchar(args[[5]])) args[[5]] else NULL
  format <- if (length(args) >= 6L && nzchar(args[[6]])) args[[6]] else "html"
  element_id <- if (length(args) >= 7L && nzchar(args[[7]])) args[[7]] else ""
  if (!mode %in% c("validate", "inspect", "render", "save", "open", "embed")) stop("SPEC_FIELD: mode", call. = FALSE)
  .libPaths(c(lib, .libPaths()))
  library(TableEngine)
  spec <- jsonlite::fromJSON(spec_path, simplifyVector = FALSE, bigint_as_char = TRUE)
  result <- TableEngine:::agent_apply(spec, mode = mode, output = output, format = format, element_id = element_id)
  jsonlite::write_json(result, out_path, auto_unbox = TRUE, null = "null", digits = NA, pretty = FALSE)
})

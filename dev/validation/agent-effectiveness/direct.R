local({
  args <- commandArgs(trailingOnly = TRUE)
  if (length(args) < 3L) stop("SPEC_FIELD: arguments", call. = FALSE)
  lib <- args[[1]]
  request_path <- args[[2]]
  out_path <- args[[3]]
  .libPaths(c(lib, .libPaths()))
  library(TableEngine)
  library(data.table)
  request <- jsonlite::fromJSON(request_path, simplifyVector = FALSE)
  task <- request$task
  workspace <- request$workspace
  run <- function() {
    if (identical(task, "discover")) {
      questions <- unlist(request$questions, use.names = FALSE)
      ids <- vapply(questions, function(question) {
        found <- table_discover(question, limit = 1L)
        if (!length(found$matches)) NA_character_ else found$matches[[1]]$id
      }, "")
      return(list(ok = TRUE, ids = I(unname(ids))))
    }
    if (identical(task, "update")) {
      plain <- Table(data.table(account = "Cash", amount = 12.5))
      restyled <- Update(plain, theme = "journal")
      return(list(ok = TRUE, theme = Inspect(restyled)$theme, digest_unchanged = identical(values_digest(restyled), values_digest(plain))))
    }
    if (identical(task, "save_open")) {
      plain <- Table(data.table(account = "Cash", amount = 12.5))
      restyled <- Update(plain, theme = "journal", density = "compact")
      path <- file.path(workspace, "saved.json")
      Save(restyled, path)
      opened <- Open(path)
      return(list(
        ok = TRUE,
        theme = Inspect(opened)$theme,
        density = Inspect(opened)$density,
        digest_unchanged = identical(values_digest(opened), values_digest(plain)),
        bytes = unname(file.info(path)$size)
      ))
    }
    if (identical(task, "embed")) {
      plain <- Table(data.table(account = "Cash", amount = 12.5))
      fragment <- Render(plain, embed = TRUE, id = "ledger")
      assets <- grid_assets()
      return(list(
        ok = TRUE,
        doctype = startsWith(fragment, "<!DOCTYPE"),
        enterprise = isTRUE(assets$enterprise),
        version = assets$version,
        bytes = nchar(fragment)
      ))
    }
    if (identical(task, "governed")) {
      source <- dataset(
        data.table(id = "a1", amount = 1),
        id = "observations", key = "id", grain = "id", lineage = "Owner", qualifications = "Supplied."
      )
      doc <- document(list(source), id = "clinic")
      proposal <- propose(doc, expected_revision = 0, operation_id = "keep", mode = "records")
      committed <- commit_proposal(doc, proposal)
      stale <- tryCatch(
        propose(committed, expected_revision = 0, operation_id = "again", mode = "records"),
        error = function(error) conditionMessage(error)
      )
      return(list(
        ok = TRUE,
        revision = unname(committed$revision),
        stale = grepl("STALE_REVISION", stale, fixed = TRUE)
      ))
    }
    if (identical(task, "suppressed")) {
      plain <- Table(
        data.table(id = c("a1", "a2"), amount = c(5, 0)),
        Authoring = Authoring("observations", "id", "id", "Owner", "Supplied.")
      )
      authored <- authoring_document(plain)
      source <- annotate_source(
        authored$sources[[1]],
        suppressions = list(list(field = "amount", row_id = cell("a2"), reason = "small cell"))
      )
      authored$sources[[1]] <- source
      projected <- project_authoring(replace_authoring(plain, authored))
      html <- Render(projected)
      csv_path <- file.path(workspace, "suppressed.csv")
      Export(projected, csv_path, format = "csv")
      lines <- readLines(csv_path, warn = FALSE)
      second <- projected$columns$amount[[2]]
      return(list(
        ok = TRUE,
        first = projected$columns$amount[[1]],
        second_missing = is.null(second) || (length(second) == 1L && is.na(second)),
        suppressed_row = as.integer(unlist(projected$suppressed$amount, use.names = FALSE)[[1]]),
        digest_changed = !identical(values_digest(projected), values_digest(plain)),
        html_marks_suppressed = grepl("data-suppressed", html, fixed = TRUE) && grepl("suppressed", html, fixed = TRUE),
        csv_keeps_zero_out = identical(lines[[3]], "a2,")
      ))
    }
    if (identical(task, "pivot_authority")) {
      measure <- pivot_measure("amount", "sum", authority = "Owner authorized an additive sum", missing = "exclude")
      refused <- tryCatch(
        pivot_measure("amount", "sum", authority = " ", missing = "exclude"),
        error = function(error) conditionMessage(error)
      )
      return(list(
        ok = TRUE,
        authority = measure$authority,
        missing = measure$missing,
        blank_refused = grepl("PIVOT_AUTHORITY_REQUIRED", refused, fixed = TRUE)
      ))
    }
    stop("SPEC_FIELD: task", call. = FALSE)
  }
  result <- tryCatch(run(), error = function(error) list(ok = FALSE, message = conditionMessage(error)))
  jsonlite::write_json(result, out_path, auto_unbox = TRUE, null = "null", digits = NA)
})

# Executable TableEngine workflow. Source this file and call run_workflows(NEW_DIRECTORY).
library(TableEngine)
run_workflows <- function(output) {
  if (dir.exists(output) || file.exists(output)) stop('OUTPUT_EXISTS')
  dir.create(output, recursive=TRUE)
  observations <- dataset(data.table::data.table(
    id=c('a1','a2','b1'), region=c('North','North','South'), period=c('2024','2025','2024'),
    amount=c(10L, NA_integer_, 0L), parent=c(NA_character_, 'a1', NA_character_)
  ), id='observations', key='id', grain='id', lineage='Clinic owner r1',
     qualifications='Supplied observations. Missing amount is not zero.',
     field_metadata=list(amount=list(unit='visits', definition='Supplied visit count. No silent zero fill.')))
  notes <- dataset(data.table::data.table(note_id='n1', parent_id='a1', text='Follow-up scheduled', extra='internal'),
    id='notes', key='note_id', grain='note_id', lineage='Clinic notes r1', qualifications='Supporting records at their own grain.')
  table <- document(list(observations, notes), id='clinic')
  stopifnot('pivot' %in% unlist(layout_options()$mode), 'unit' %in% names(source_field_options()$properties))
  recommend(table, 'compare', rows='region', columns='period', measures='amount')
  discover(table, compare=TRUE, hierarchical=TRUE, rows=list('region'), columns=list('period'), values=list('amount'))
  designed <- commit_proposal(table, propose(
    table, 0L, 'design',
    column_state=list(order=list('region','period','amount','id','parent'), widths=list(amount=160L)),
    headers=list(list(id='where', label='Where', fields=list('region','period')), list(id='measure', label='Amount', fields=list('amount'))),
    branches=list(list(id='notes', source='notes', parent_field='id', member=cell('a1'), child_field='parent_id', fields=list('text','extra')))
  ))
  narrowed <- commit_proposal(designed, propose_branch(designed, 'notes', expected_revision=designed$revision, operation_id='narrow-notes', fields=list('text')))
  stopifnot(identical(narrowed$layout$headers, designed$layout$headers))
  measure <- pivot_measure('amount', 'sum', authority='Clinic owner authorized an additive visit sum', missing='exclude')
  pivoted <- commit_proposal(narrowed, propose_pivot(
    narrowed, rows=list('region'), columns=list('period'), measures=list(measure),
    expected_revision=narrowed$revision, operation_id='pivot', rows_are_disjoint=TRUE,
    totals=list(list(rows_depth=0L, columns_depth=0L))
  ))
  styled <- style_table(pivoted, pivoted$revision, 'style', theme='dark', density='compact', units='header', title='Clinic visits')
  revised <- style_table(styled, styled$revision, 'subtitle', subtitle='Missing visits stay missing')
  stopifnot(revised$layout$presentation$theme=='dark', revised$layout$presentation$title=='Clinic visits')
  hierarchy <- commit_proposal(table, propose(table, 0L, 'hierarchy', mode='hierarchy', parent_field='parent'))
  plan <- preview(revised)
  south <- Filter(function(row) row$kind=='detail' && identical(row$coordinates$region$raw,'South'), plan$pivot)[[1]]
  total <- Filter(function(row) row$kind=='total', plan$pivot)[[1]]
  amounts <- setNames(lapply(revised$sources[[1]]$rows, function(row) row$values$amount), vapply(revised$sources[[1]]$rows, function(row) row$id$raw, ''))
  stopifnot(amounts$a2$type=='missing', amounts$b1$type=='integer', identical(amounts$b1$raw, '0'))
  stopifnot(amounts$a1$type=='integer', south$values$amount$type=='number', identical(total$values$amount$raw, '10'))
  stopifnot(plan$branches[[1]]$rows[[1]]$values$text$raw=='Follow-up scheduled')
  stopifnot(is.null(plan$branches[[1]]$rows[[1]]$values$extra))
  stopifnot(length(preview(hierarchy)$hierarchy) > 0L)
  save(revised, file.path(output, 'clinic.json'))
  save(hierarchy, file.path(output, 'hierarchy.json'))
  reopened <- load(file.path(output, 'clinic.json'))
  stopifnot(isTRUE(all.equal(reopened, revised, check.attributes=FALSE)))
  adapter <- function(document, save_path) list(owner='caller-supplied', revision=document$revision, path=save_path)
  handle <- studio(reopened, adapter, file.path(output, 'studio-request.json'))
  stopifnot(handle$revision==reopened$revision, studio_capabilities()$owner=='ShinyCapabilities')
  invisible(list(revision=reopened$revision, total_raw=total$values$amount$raw, browser_rendered=FALSE))
}

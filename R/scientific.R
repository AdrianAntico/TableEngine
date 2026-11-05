suppressed <- function(reason){c=list(type='suppressed',raw=NULL,reason=reason);ti_validate_cell(c);c}
annotate_source <- function(source,suppressions=list(),subtotal=NULL) {
  s=ti_clone(source)
  for(item in suppressions){
    if(item$field==s$key)stop('IDENTITY_SUPPRESSION')
    indices=which(vapply(s$rows,function(r)ti_equal(r$id,item$row_id),logical(1)))
    if(length(indices)!=1L||!item$field%in%names(s$rows[[indices]]$values))stop('SUPPRESSION_TARGET')
    s$rows[[indices]]$values[[item$field]]=suppressed(item$reason)
  }
  if(!is.null(subtotal))s$subtotals=.te_as_subtotals(ti_clone(subtotal))
  ti_validate_annotations(s);s
}
ti_validate_annotations <- function(s){
  ids=vapply(s$subtotals,function(x)x$id,'');if(anyDuplicated(ids))stop('SUBTOTAL_CONTRACT')
  fields=vapply(s$fields,function(f)f$id,'')
  for(total in s$subtotals){if(!length(total$values)||!all(names(total$values)%in%fields))stop('SUBTOTAL_CONTRACT');for(c in total$values)ti_validate_cell(c)}
}
ti_validate_pins <- function(s,l){
  pins=l$pinned_rows
  if(length(pins)&&(!is.null(s$remote)||!l$mode%in%c('records','grouped','sectioned')))stop('PINNED_ROWS_RESIDENT_RECORDS_REQUIRED')
  for(pin in pins){ti_validate_cell(pin);if(!any(vapply(s$rows,function(r)ti_equal(r$id,pin),logical(1))))stop('UNKNOWN_PINNED_ROW')}
}

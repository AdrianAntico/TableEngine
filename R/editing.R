ti_edit_session <- function(document,source_id,row_id,field,action_id,expected_source_revision,operation_id) {
  ti_validate(document)
  sources=Filter(function(s)s$id==source_id,document$sources)
  if(length(sources)!=1L||is.null(sources[[1]]$revision)||sources[[1]]$revision!=expected_source_revision)stop("STALE_SOURCE")
  source=sources[[1]];rows=Filter(function(r)ti_equal(r$id,row_id),source$rows)
  actions=Filter(function(a)a$id==action_id,document$actions)
  descriptors=Filter(function(f)f$id==field,source$fields)
  if(length(rows)!=1L||length(actions)!=1L||actions[[1]]$kind!="edit"||actions[[1]]$field!=field||length(descriptors)!=1L||!ti_equal(descriptors[[1]]$cell,list(kind="editor",action=action_id)))stop("EDIT_BINDING")
  if(!is.character(operation_id)||length(operation_id)!=1L||!nzchar(operation_id))stop("OPERATION_ID")
  action=ti_clone(actions[[1]]);intent=list(source_id=source_id,source_revision=expected_source_revision,row_id=ti_clone(row_id),field=field,action_id=action_id,operation_id=operation_id,previous=ti_clone(rows[[1]]$values[[field]]))
  state="empty";value=NULL;receipt=NULL
  propose=function(candidate) {
    if(!state%in%c("empty","draft"))stop("EDIT_STATE")
    if(!setequal(names(candidate),c("type","raw")))stop("EDIT_VALUE")
    ti_validate_cell(candidate)
    if(candidate$type=="missing") {if(!action$nullable)stop("EDIT_NULL")}
    else {
      if(candidate$type!=action$value_type)stop("EDIT_TYPE")
      if(!is.null(action$choices)&&!candidate$raw%in%unlist(action$choices))stop("EDIT_CHOICE")
      # Numeric ranges are double-domain in this adapter; exact decimal range rules need an owner validator.
      if(!is.null(action$minimum)&&as.numeric(candidate$raw)<action$minimum)stop("EDIT_RANGE")
      if(!is.null(action$maximum)&&as.numeric(candidate$raw)>action$maximum)stop("EDIT_RANGE")
    }
    value<<-ti_clone(candidate);state<<-"draft";ti_clone(c(intent,list(value=value)))
  }
  cancel=function() {if(!state%in%c("empty","draft","cancelled"))stop("EDIT_STATE");state<<-"cancelled";value<<-NULL;invisible(NULL)}
  commit=function(handler) {
    if(state=="committed")return(ti_clone(receipt))
    if(state!="draft")stop("EDIT_STATE")
    state<<-"committing"
    tryCatch({
      result=handler(ti_clone(c(intent,list(value=value))))
      if(!is.list(result)||!identical(result$operation_id,operation_id)||!result$status%in%c("committed","conflict","rejected"))stop("OWNER_RECEIPT")
      if(result$status=="committed"&&(!is.character(result$source_revision)||length(result$source_revision)!=1L||!nzchar(result$source_revision)))stop("OWNER_REVISION")
      receipt<<-ti_clone(result);state<<-result$status;ti_clone(result)
    },error=function(e){state<<-"uncertain";stop(e)})
  }
  list(propose=propose,cancel=cancel,commit=commit,state=function()state)
}

ti_header_paths <- function(headers,order) {
  paths=list();ids=character()
  walk=function(h,path) {
    if(h$id%in%ids)stop("HEADER_ID");ids<<-c(ids,h$id)
    if(("fields"%in%names(h))==("children"%in%names(h)))stop("HEADER_SHAPE")
    if("children"%in%names(h)) {
      fields=unlist(lapply(h$children,function(ch)walk(ch,c(path,h$label))),use.names=FALSE)
    } else {
      fields=unlist(h$fields,use.names=FALSE)
      for(f in fields) {
        if(!f%in%order||f%in%names(paths))stop("HEADER_FIELD")
        paths[[f]]<<-as.list(c(path,h$label))
      }
    }
    positions=match(fields,order)
    if(!identical(as.integer(positions),seq.int(min(positions),max(positions))))stop("HEADER_CONTIGUITY")
    fields
  }
  for(h in headers)walk(h,character())
  paths
}
ti_hierarchy_index <- function(s,parent_field) {
  if(is.null(parent_field)||!parent_field%in%vapply(s$fields,function(f)f$id,character(1)))stop("PARENT_FIELD")
  keys=vapply(s$rows,function(r)as.character(ti_json(r$id)),character(1))
  parents=vapply(s$rows,function(r)if(r$values[[parent_field]]$type=="missing")"" else as.character(ti_json(r$values[[parent_field]])),character(1))
  if(any(parents!=""&!parents%in%keys))stop("ORPHAN_PARENT")
  levels=rep(NA_integer_,length(keys));names(levels)=keys
  for(key in keys) {
    chain=character();cursor=key
    while(cursor!=""&&is.na(levels[[cursor]])) {
      if(cursor%in%chain)stop("HIERARCHY_CYCLE")
      chain=c(chain,cursor);cursor=parents[[match(cursor,keys)]]
    }
    level=if(cursor=="")-1L else levels[[cursor]]
    for(node in rev(chain)){level=level+1L;levels[[node]]=level}
  }
  list(keys=keys,parents=parents,levels=levels)
}
ti_validate_forms <- function(d,s,l) {
  fields=vapply(s$fields,function(f)f$id,character(1));state=l$column_state
  order=if(is.null(state$order))fields else unlist(state$order)
  if(!setequal(order,fields)||length(order)!=length(fields))stop("COLUMN_ORDER")
  for(k in c("pinned","widths","formats")) {
    used=if(k=="pinned")unlist(state[[k]]) else names(state[[k]])
    if(!all(used%in%fields))stop("COLUMN_STATE_FIELD")
  }
  actions=d$actions;ids=vapply(actions,function(a)a$id,character(1))
  if(anyDuplicated(ids))stop("ACTION_ID")
  for(a in actions) {
    if(a$kind=="edit"&&!all(c("field","value_type","nullable")%in%names(a)))stop("EDIT_CONTRACT")
    if(!is.null(a$minimum)&&!is.null(a$maximum)&&a$minimum>a$maximum)stop("EDIT_RANGE")
    if(any(c("minimum","maximum")%in%names(a))&&(is.null(a$value_type)||a$value_type!="number"))stop("BOUND_TYPE")
  }
  for(f in s$fields) {
    contract=f$cell;if(is.null(contract))next
    kind=contract$kind
    if(kind%in%c("action","editor")) {
      pos=match(contract$action,ids)
      if(is.na(pos)||actions[[pos]]$kind!=(if(kind=="editor")"edit" else "read"))stop("UNREGISTERED_ACTION")
      if(kind=="editor"&&(actions[[pos]]$field!=f$id||is.null(s$revision)||!nzchar(s$revision)))stop("EDIT_BINDING")
    }
    if(kind=="link") {
      if(is.null(contract$href_field)||!contract$href_field%in%fields)stop("LINK_FIELD")
      for(r in s$rows) {
        href=r$values[[contract$href_field]]
        if(href$type!="missing"&&(href$type!="string"||!grepl("^https?://",href$raw)))stop("LINK_SCHEME")
      }
    }
  }
  ti_header_paths(l$headers,order)
  if(l$mode=="hierarchy")ti_hierarchy_index(s,l$parent_field)
  if(l$mode=="sectioned"&&!length(l$rows))stop("SECTION_FIELD_REQUIRED")
  if(l$mode%in%c("property","comparison")&&!length(l$values))stop("ATTRIBUTE_FIELDS_REQUIRED")
}
ti_enrich_plan <- function(d,s,l,out,selected,limit) {
  fields=setNames(s$fields,vapply(s$fields,function(f)f$id,character(1)))
  order=if(is.null(l$column_state$order))names(fields) else unlist(l$column_state$order)
  out$fields=s$fields;out$scope=if(is.null(s$scope))list() else s$scope;out$column_state=if(is.null(l$column_state))list() else l$column_state
  out$header_paths=ti_header_paths(l$headers,order);out$hierarchy=list();out$attributes=list();out$sections=list()
  if(l$mode=="hierarchy") {
    h=ti_hierarchy_index(s,l$parent_field);selected_keys=vapply(selected,function(r)as.character(ti_json(r$id)),character(1))
    stack=h$keys[h$parents==""];ordered=list()
    while(length(stack)) {
      key=stack[[1]];stack=tail(stack,-1L)
      if(key%in%selected_keys)ordered=append(ordered,list(s$rows[[match(key,h$keys)]]))
      stack=c(h$keys[h$parents==key],stack)
    }
    out$rows=head(ordered,limit);shown=vapply(out$rows,function(r)as.character(ti_json(r$id)),character(1))
    out$hierarchy=lapply(out$rows,function(r) {
      key=as.character(ti_json(r$id));parent=h$parents[[match(key,h$keys)]]
      list(row=r,level=unname(h$levels[[key]]),parent_id=if(parent=="")NULL else s$rows[[match(parent,h$keys)]]$id,parent_visible=parent==""||parent%in%shown)
    })
  }
  if(l$mode%in%c("property","comparison")) {
    if(l$mode=="property"&&length(selected)>1L)stop("PROPERTY_ONE_ENTITY")
    out$attributes=lapply(unlist(l$values),function(f)list(field=fields[[f]],cells=lapply(out$rows,function(r)list(entity_id=r$id,value=r$values[[f]]))))
  }
  if(l$mode=="sectioned") {
    keys=vapply(out$rows,function(r)as.character(ti_json(r$values[unlist(l$rows)])),character(1))
    out$sections=lapply(unique(keys),function(k){rr=out$rows[keys==k];list(members=rr[[1]]$values[unlist(l$rows)],rows=rr)})
  }
  ti_clone(out)
}

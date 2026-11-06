.ti_proposal_digest <- function(value) {
 if(is.list(value)&&!is.null(value$sources)&&!is.null(value$layout)&&!is.null(value$version)) {
  key_addr=.ti_live_address(value);key=if(is.null(key_addr)) NULL else .ti_bound[[key_addr]]
  if(!is.null(key)) return(key)
  # Canonical JSON is a different digest. A missing receipt still uses the validation key.
  fingerprints=lapply(value$sources,.ti_source_fingerprint)
  return(digest::digest(.ti_validation_body(value, fingerprints),algo="sha256",serialize=TRUE))
 }
 digest::digest(as.character(ti_json(value)),algo='sha256',serialize=FALSE)
}
propose <- function(document,expected_revision,operation_id,changes=NULL,action='set',source,mode,rows,columns,values,filter_spec,detail,controls,branch,parent_field,headers,column_state,window_spec,pinned_rows,table_style,pivot_contract,pivot_view,views,header) {
 validate(document);if(expected_revision!=document$revision)stop('STALE_REVISION')
 built=.ti_supplied(c('source','mode','rows','columns','values','filter_spec','detail','controls','branch','parent_field','headers','column_state','window_spec','pinned_rows','table_style','pivot_contract','pivot_view','views','header'))
 if(length(built)&&!missing(changes))stop('CHANGES_OR_FORMALS')
 if(length(built))changes=built
 request=list(expected_revision=expected_revision,operation_id=operation_id,changes=changes,action=action)
 fps_addr=.ti_live_address(document);fps=if(is.null(fps_addr)) NULL else .ti_source_fps[[fps_addr]]
 if(!is.null(fps)).ti_trust_arm(document,fps)
 candidate=do.call(command,c(list(d=document),request))
 binding=list(document_id=document$id,base_revision=document$revision,base_fingerprint=.ti_proposal_digest(document),fingerprint_scope='language',command=request)
 keys=sort(union(names(document$layout),names(candidate$layout)))
 diff=lapply(Filter(function(k)!ti_equal(document$layout[[k]],candidate$layout[[k]]),keys),function(k)list(field=k,before=document$layout[[k]],after=candidate$layout[[k]]))
 candidate_addr=.ti_live_address(candidate);candidate_fps=if(is.null(candidate_addr)) NULL else .ti_source_fps[[candidate_addr]]
 if(!is.null(candidate_fps)).ti_trust_arm(candidate,candidate_fps)
 ti_clone(list(version='1',binding=binding,checksum=.ti_proposal_digest(binding),diff=diff,plan=preview(candidate)))
}
commit_proposal <- function(document,proposal) {
 validate(document)
 if(!is.list(proposal)||!setequal(names(proposal),c('version','binding','checksum','diff','plan'))||!identical(proposal$version,'1'))stop('PROPOSAL_FORMAT')
 b=proposal$binding
 if(!is.list(b)||!setequal(names(b),c('document_id','base_revision','base_fingerprint','fingerprint_scope','command'))||!identical(b$fingerprint_scope,'language')||!identical(.ti_proposal_digest(b),proposal$checksum))stop('PROPOSAL_CHANGED')
 if(!identical(b$document_id,document$id))stop('PROPOSAL_DOCUMENT')
 request=b$command
 if(!is.list(request)||!setequal(names(request),c('expected_revision','operation_id','changes','action'))||!identical(request$expected_revision,b$base_revision))stop('PROPOSAL_FORMAT')
 if(!is.null(document$operations[[request$operation_id]])) {
  fps_addr=.ti_live_address(document);fps=if(is.null(fps_addr)) NULL else .ti_source_fps[[fps_addr]];if(!is.null(fps)).ti_trust_arm(document,fps)
  return(do.call(command,c(list(d=document),request)))
 }
 if(b$base_revision!=document$revision)stop('STALE_REVISION')
 if(!identical(b$base_fingerprint,.ti_proposal_digest(document)))stop('PROPOSAL_BASE_CHANGED')
 fps_addr=.ti_live_address(document);fps=if(is.null(fps_addr)) NULL else .ti_source_fps[[fps_addr]];if(!is.null(fps)).ti_trust_arm(document,fps)
 do.call(command,c(list(d=document),request))
}
propose_branch <- function(document,branch_id,changes=NULL,expected_revision,operation_id,source,parent_field,member,child_field,fields,column_state) {
 validate(document)
 built=.ti_supplied(c('source','parent_field','member','child_field','fields','column_state'))
 if(length(built)&&!missing(changes))stop('CHANGES_OR_FORMALS')
 if(length(built))changes=built
 if(!is.list(changes)||!length(changes)||is.null(names(changes))||!all(names(changes)%in%c('source','parent_field','member','child_field','fields','column_state')))stop('BRANCH_CHANGES')
 branches=ti_clone(document$layout$branches);indexes=which(vapply(branches,function(b)identical(b$id,branch_id),logical(1)))
 if(length(indexes)!=1L)stop('BRANCH_ID')
 for(k in names(changes))branches[[indexes]][k]=changes[k]
 propose(document,expected_revision,operation_id,list(branches=branches))
}

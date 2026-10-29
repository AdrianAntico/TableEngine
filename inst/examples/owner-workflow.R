# Installed executable documentation, not a durable production owner.
# Rscript <system.file('examples/owner-workflow.R',package='tableintelligence')>
#         <explicit SC adapter root> <fresh output directory> <installed R library>
args=commandArgs(TRUE);root=args[[1]];output=args[[2]]
if(length(args)>2L).libPaths(c(args[[3]],.libPaths()))
library(tableintelligence);stopifnot(!dir.exists(output));dir.create(output,recursive=TRUE)
clone=function(x)unserialize(serialize(x,NULL))
# JSON object key order is not semantic; array/row order remains significant.
normalize=function(x){if(is.list(x)){if(!is.null(names(x)))x=x[order(names(x),method='radix')];x=lapply(x,normalize)};x}
equal=function(a,b)isTRUE(all.equal(normalize(a),normalize(b),check.attributes=FALSE))
source=ti_dataset(data.table::data.table(id=c('001','1'),reading=c('0.125000000000000001','0')),id='measurements',key='id',grain='id',lineage='example-owner-v1',qualifications='Supplied observations; no inferred calculation',revision='v1',field_metadata=list(reading=list(cell=list(kind='editor',action='edit_reading'))))
for(i in seq_along(source$rows))source$rows[[i]]$values$reading=list(type='decimal',raw=source$rows[[i]]$values$reading$raw)
document=ti_document(list(source),actions=list(list(id='edit_reading',kind='edit',field='reading',value_type='decimal',nullable=TRUE)))
document=ti_command(document,0L,'human-order',changes=list(column_state=list(order=list('reading','id'))))
owner=clone(source);ledger=list();calls=character()
owner_handler=function(intent){
 request=clone(intent);op=request$operation_id;calls<<-c(calls,op)
 if(!is.null(ledger[[op]])){if(!equal(ledger[[op]]$request,request))stop('OWNER_IDEMPOTENCY_CONFLICT');return(clone(ledger[[op]]$receipt))}
 if(request$source_id!=owner$id||request$action_id!='edit_reading'||request$field!='reading')return(list(operation_id=op,status='rejected',reason='Unregistered owner binding'))
 if(!request$value$type%in%c('decimal','missing'))return(list(operation_id=op,status='rejected',reason='Owner requires decimal or missing'))
 index=which(vapply(owner$rows,function(r)equal(r$id,request$row_id),logical(1)))
 if(length(index)!=1L||request$source_revision!=owner$revision||!equal(owner$rows[[index]]$values$reading,request$previous))return(list(operation_id=op,status='conflict',reason='Owner source changed'))
 candidate=clone(owner);candidate$rows[[index]]$values$reading=clone(request$value)
 ti_document(list(candidate),actions=document$actions)
 candidate$revision=paste0('v',as.integer(sub('v','',owner$revision))+1L);owner<<-candidate
 receipt=list(operation_id=op,status='committed',source_revision=owner$revision)
 ledger[[op]]<<-list(request=request,receipt=clone(receipt));receipt
}
refresh_handler=function(request)c(clone(request),list(sources=list(clone(owner))))
edit=function(d,op)ti_edit_session(d,'measurements',ti_cell('001'),'reading','edit_reading',d$sources[[1]]$revision,op)
refuse=function(expr,pattern){message=tryCatch({force(expr);NULL},error=function(e)conditionMessage(e));stopifnot(!is.null(message),grepl(pattern,message,fixed=TRUE))}
cancelled=edit(document,'cancel');cancelled$propose(list(type='decimal',raw='0.2'));cancelled$cancel();stopifnot(!length(calls))
invalid=edit(document,'invalid');refuse(invalid$propose(ti_cell('not a decimal')),'EDIT_TYPE')
committed=edit(document,'commit');intent=committed$propose(list(type='decimal',raw='0.333333333333333333'));receipt=committed$commit(owner_handler)
stopifnot(equal(receipt,list(operation_id='commit',status='committed',source_revision='v2')),equal(committed$commit(owner_handler),receipt),identical(calls,'commit'))
receipt$source_revision='caller mutation';stopifnot(committed$commit(owner_handler)$source_revision=='v2',document$sources[[1]]$rows[[1]]$values$reading$raw=='0.125000000000000001')
adapter=new.env(parent=globalenv());sys.source(file.path(root,'sc-owned-studio/refresh.R'),adapter);gate=adapter$sc_refresh_gate();request=gate$begin(document);updated=gate$accept(document,refresh_handler(request))
stopifnot(equal(updated$layout,document$layout),equal(updated$sources[[1]]$rows[[2]],document$sources[[1]]$rows[[2]]))
conflict=edit(document,'conflict');conflict$propose(list(type='decimal',raw='0.4'));stopifnot(conflict$commit(owner_handler)$status=='conflict')
rejected=edit(updated,'rejected');rejected$propose(list(type='decimal',raw='0.4'));stopifnot(rejected$commit(function(i)list(operation_id=i$operation_id,status='rejected',reason='Owner policy'))$status=='rejected')
uncertain=edit(updated,'lost-ack');uncertain$propose(list(type='decimal',raw='0.5'))
lost_ack=function(i){owner_handler(i);stop('Simulated acknowledgement loss after owner commit')}
refuse(uncertain$commit(lost_ack),'Simulated acknowledgement loss');stopifnot(uncertain$state()=='uncertain')
before=length(calls);refuse(uncertain$commit(owner_handler),'EDIT_STATE');stopifnot(length(calls)==before,ledger[['lost-ack']]$receipt$source_revision=='v3')
request=gate$begin(updated);recovered=gate$accept(updated,refresh_handler(request));ti_save(recovered,file.path(output,'continued.json'));stopifnot(equal(ti_load(file.path(output,'continued.json')),recovered))
result=list(cancel_without_owner_call=TRUE,invalid_type_refused=TRUE,exact_commit_receipt=ledger$commit$receipt,committed_retry_no_owner_call=TRUE,conflict_propagated=TRUE,rejection_propagated=TRUE,uncertain_without_blind_retry=TRUE,owner_receipt_lookup=ledger[['lost-ack']]$receipt,authoritative_refresh_preserves_layout=TRUE,other_typed_identity_unchanged=TRUE,save_reopen=TRUE,refresh_adapter_sha256=digest::digest(file=file.path(root,'sc-owned-studio/refresh.R'),algo='sha256',serialize=FALSE))
jsonlite::write_json(result,file.path(output,'checks.json'),auto_unbox=TRUE,pretty=TRUE);cat('PASS installed R controlled owner workflow\n')

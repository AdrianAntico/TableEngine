library(TableEngine);library(data.table);library(jsonlite)
args=commandArgs(TRUE);nr=as.integer(args[1]);nc=as.integer(args[2]);len=as.integer(args[3]);out=args[4]
data=data.table(id=seq_len(nr)-1L)
for(i in seq_len(nc-2))set(data,j=paste0('v',i-1),value=((seq_len(nr)-1L)%%1000)/7)
set(data,j='text',value=paste0('λ',strrep('x',len),seq_len(nr)-1L))
times=list(); measured=function(name,expr){s=proc.time()[['elapsed']]; value=force(expr);times[[name]]<<-(proc.time()[['elapsed']]-s)*1000;value}
d=tempfile();dir.create(d)
t=measured('Table',Table(data));u=measured('Update_style',Update(t,theme='nocturne'));invisible(measured('Inspect',Inspect(u)));h=measured('Render',Render(u));invisible(measured('Save',Save(u,file.path(d,'table.json'))));v=measured('Open',Open(file.path(d,'table.json')));invisible(measured('Export_CSV',Export(v,file.path(d,'table.csv'),format='csv')))
write_json(list(rows=nr,columns=nc,text_length=len,times_ms=times,json_bytes=file.info(file.path(d,'table.json'))$size,html_bytes=nchar(h,type='bytes'),csv_bytes=file.info(file.path(d,'table.csv'))$size,digest_preserved=identical(values_digest(t),values_digest(v)),peak_rss_kib=as.numeric(strsplit(trimws(sub("VmHWM:","",grep("^VmHWM:",readLines("/proc/self/status"),value=TRUE)))," +")[[1]][1]),runtime=R.version.string),out,auto_unbox=TRUE,pretty=TRUE)

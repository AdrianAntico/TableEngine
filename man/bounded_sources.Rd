\name{window_document}
\alias{window_document}
\alias{window_fetch}
\alias{window_studio}
\alias{annotate_source}
\alias{suppressed}
\title{Portable bounded sources and supplied scientific annotations}
\description{Bind a native data.table window provider to a portable TableSpec without embedding its rows. Scientific annotations preserve supplied authority and scope without calculating totals.}
\usage{
window_document(provider, resolver_id, lineage, field=list(), id="table")
window_fetch(d, resolvers, request_id, offset=0L, cancelled=function() FALSE)
window_studio(document, adapter, save_path, resolvers,
    owner_handler = NULL, refresh_handler = NULL)
annotate_source(source, suppressions=list(), subtotal=NULL)
suppressed(reason)
}
\arguments{
\item{provider}{A provider returned by window_source.}
\item{resolver_id}{Opaque registry key, never executable code.}
\item{lineage}{Authoritative source lineage strings.}
\item{field}{Named field semantic metadata; identity cannot be overridden.}
\item{id}{Table document identity.}
\item{d,document}{A validated shared TableSpec.}
\item{resolvers}{Named list mapping saved resolver IDs to current providers.}
\item{request_id}{Caller request identity.}
\item{offset}{Zero-based row offset.}
\item{cancelled}{Callback checked at window boundaries; native sorting is not interruptible.}
\item{adapter}{Explicit SC-owned function accepting document, save_path and resolvers.}
\item{save_path}{Local archive destination, interpreted by the adapter.}
\item{owner_handler}{Optional owner callback. Passed through when supplied.}
\item{refresh_handler}{Optional refresh callback. Passed through when supplied.}
\item{source}{Supplied source returned by dataset.}
\item{suppressions}{List of row_id, field and reason records. Identity suppression refuses.}
\item{subtotal}{Supplied records with id, label, authority, scope, qualifications and typed values.}
\item{reason}{Nonempty explanation for a suppressed value.}
}
\details{Remote records support saved projection, exact typed filters and deterministic sort plus identity tie-break. Missing or stale resolver bindings refuse. Resident pinned_rows are typed identities and apply only to visible matching observations. Supplied subtotals remain separate from observations and are not recomputed when filtering. Source provider memory and query work are not bounded by page transfer. See docs/guides/BOUNDED.md for native Shiny and Python Studio examples and declared limitations.}
\value{A TableSpec, bounded response, adapter handle, copied annotated source, or typed suppressed scalar respectively.}

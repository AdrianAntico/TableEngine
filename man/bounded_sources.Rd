\name{ti_window_document}
\alias{ti_window_document}
\alias{ti_window_fetch}
\alias{ti_window_studio}
\alias{ti_annotate_source}
\alias{ti_suppressed}
\title{Portable bounded sources and supplied scientific annotations}
\description{Bind a native data.table window provider to a portable TableSpec without embedding its rows. Scientific annotations preserve supplied authority and scope without calculating totals.}
\usage{
ti_window_document(provider, resolver_id, lineage, field_metadata=list(), id="table")
ti_window_fetch(d, resolvers, request_id, offset=0L, cancelled=function() FALSE)
ti_window_studio(document, adapter, save_path, resolvers, ...)
ti_annotate_source(source, suppressions=list(), subtotals=NULL)
ti_suppressed(reason)
}
\arguments{
\item{provider}{A provider returned by ti_window_source.}
\item{resolver_id}{Opaque registry key, never executable code.}
\item{lineage}{Authoritative source lineage strings.}
\item{field_metadata}{Named field semantic metadata; identity cannot be overridden.}
\item{id}{Table document identity.}
\item{d,document}{A validated shared TableSpec.}
\item{resolvers}{Named list mapping saved resolver IDs to current providers.}
\item{request_id}{Caller request identity.}
\item{offset}{Zero-based row offset.}
\item{cancelled}{Callback checked at window boundaries; native sorting is not interruptible.}
\item{adapter}{Explicit SC-owned function accepting document, save_path and resolvers.}
\item{save_path}{Local archive destination, interpreted by the adapter.}
\item{...}{Explicit adapter options.}
\item{source}{Supplied source returned by ti_dataset.}
\item{suppressions}{List of row_id, field and reason records. Identity suppression refuses.}
\item{subtotals}{Supplied records with id, label, authority, scope, qualifications and typed values.}
\item{reason}{Nonempty explanation for a suppressed value.}
}
\details{Remote records support saved projection, exact typed filters and deterministic sort plus identity tie-break. Missing or stale resolver bindings refuse. Resident pinned_rows are typed identities and apply only to visible matching observations. Supplied subtotals remain separate from observations and are not recomputed when filtering. Source provider memory and query work are not bounded by page transfer. See BOUNDED.md for native Shiny and Python Studio examples and declared limitations.}
\value{A TableSpec, bounded response, adapter handle, copied annotated source, or typed suppressed scalar respectively.}

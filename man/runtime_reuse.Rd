\name{runtime_reuse}
\alias{ti_clear_runtime_cache}
\alias{ti_runtime_cache_info}
\title{Inspect or clear content-bound process-local reuse}
\description{Bounded owned runtime snapshots reuse successful validation and computation only for matching input content. No runtime cache is persisted in TableSpec.}
\usage{ti_clear_runtime_cache()
ti_runtime_cache_info()}
\value{Clear returns invisibly. Info returns counts and serialized-memory limits.}
\details{Revision and idempotency guards remain active. Data or analytical-contract changes invalidate reuse even with unchanged visible IDs. See installed doc/REUSE.md.}

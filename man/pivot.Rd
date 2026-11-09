\name{propose_pivot}
\alias{propose_pivot}
\alias{pivot_measure}
\alias{pivot_contract}
\alias{pivot_discover}
\alias{propose_pivot_view}
\title{Explicitly authorized computational pivot contracts}
\description{Construct measure contracts and propose arrangements through the existing guarded TableSpec lifecycle. Calculated reductions use data.table. Original source values and authoring state are preserved.}
\details{Methods: sum, ratio of numerator/denominator sums, weighted_mean, count, distinct_count, supplied. Each measure requires authority and a propagate or exclude missing policy. Disjoint observation grain is declared by the caller. Calculations are binary64; exact decimals require supplied aggregates. Consult installed docs/guides/PIVOT.md for scope, precision and integration limits.}

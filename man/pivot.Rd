\name{ti_propose_pivot}
\alias{ti_propose_pivot}
\alias{ti_pivot_measure}
\alias{ti_pivot_contract}
\alias{ti_pivot_discover}
\alias{ti_propose_pivot_view}
\title{Explicitly authorized computational pivot contracts}
\description{Construct measure contracts and propose arrangements through the existing guarded TableSpec lifecycle. Calculated reductions use data.table. Original source values and authoring state are preserved.}
\details{Methods: sum, ratio of numerator/denominator sums, weighted_mean, count, distinct_count, supplied. Each measure requires authority and a propagate or exclude missing policy. Disjoint observation grain is declared by the caller. Calculations are binary64; exact decimals require supplied aggregates. Consult installed PIVOT.md for scope, precision and integration limits.}

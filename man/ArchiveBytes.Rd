\name{ArchiveBytes}
\alias{ArchiveBytes}
\title{Read the canonical table archive as bytes}
\usage{ArchiveBytes(table)}
\arguments{\item{table}{A table or theme accepted by \code{Save}.}}
\value{A raw vector containing UTF-8 JSON and its final newline.}
\description{Return the exact file contents produced by \code{Save} for hashing or embedding without an intermediate file.}
\seealso{\code{\link{Save}}}

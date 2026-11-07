\name{table_discover}
\alias{table_discover}
\title{Search the interactive table API}
\usage{
table_discover(query, limit = 5L)
}
\arguments{
\item{query}{A task sentence.}
\item{limit}{Maximum matches, from 1 to 20.}
}
\value{
A list with \code{matches}, \code{ambiguous}, and the top \code{example}.
\code{ambiguous} is true when the first two scores differ by 2 or less.
}
\description{
Token overlap, contiguous phrases, and shared contrast rules against the
generated capability manifest. There is no model call. \code{discover()}
still advises a governed representation.
}
\seealso{
\code{\link{agent_manifest}}, \code{\link{discover}}
}

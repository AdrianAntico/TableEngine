\name{explain_agent_error}
\alias{explain_agent_error}
\title{Explain a TableEngine error code}
\usage{
explain_agent_error(message)
}
\arguments{
\item{message}{A package error message or a bare code.}
}
\value{
Guidance. Unknown codes stay unknown.
}
\description{
Known codes return maintained guidance. The package message remains
authoritative.
}
\seealso{
\code{\link{table_discover}}
}

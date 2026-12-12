\name{PptxFrameParams}
\alias{PptxFrameParams}
\title{Component box in English Metric Units}
\description{
\code{width} and \code{height} are greater than zero. \code{left} and \code{top} are zero or
greater. Floats, logicals, and \code{NULL} raise \code{SLIDES_FRAME}.
}
\usage{
PptxFrameParams(left, top, width, height)
}
\arguments{
\item{left, top, width, height}{Integer EMU.}
}
\value{
A frame object.
}
\seealso{
\code{\link[=SlideExportParams]{SlideExportParams()}}, \code{\link[=AddToSlide]{AddToSlide()}}
}

\name{AddToSlide}
\alias{AddToSlide}
\title{Add one native table to an existing slide}
\description{
R checks the arguments, writes the table with \code{\link[=Save]{Save()}}, and runs
\code{python -m tableengine.slides add}. The returned manifest has
\code{executor} \code{"python"}.
}
\usage{
AddToSlide(component, slide, PptxFrameParams, SlideExportParams = NULL)
}
\arguments{
\item{component}{A table from \code{\link[=Table]{Table()}}.}
\item{slide}{A \code{\link[=SlideTargetParams]{SlideTargetParams()}} object.}
\item{PptxFrameParams}{A \code{\link[=PptxFrameParams]{PptxFrameParams()}} object.}
\item{SlideExportParams}{A \code{\link[=SlideExportParams]{SlideExportParams()}} object, or \code{NULL} for the defaults.}
}
\value{
The slide manifest.
}
\seealso{
\code{\link[=Export]{Export()}}, \code{\link[=PptxFrameParams]{PptxFrameParams()}}
}

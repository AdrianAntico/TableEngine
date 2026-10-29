# Reproduce the gallery from installed packages

The images are actual browser screenshots of the separate, authorized SC native R adapter. The core outputs are portable specifications and supplied-value plans. Neither a screenshot nor a core preview is advertised as an embedded interactive application.

## Install and generate

Use an authenticated private checkout or verified source archive. Follow [TESTING.md](../TESTING.md) for isolated R/Python installation; no UI dependencies are needed for generation. Do not run from a source directory that accidentally shadows the installed Python package. Choose fresh output directories.

```sh
python -m tableintelligence.gallery_examples --output gallery-python
python -m tableintelligence.api_examples --output api-python
```

In R, prepend the target library while retaining normal dependency libraries. Set the process environment variable `TI_R_LIBRARY` to your existing isolated library directory, or let this example use the currently discoverable installation. Do not replace `R_LIBS_USER` with the isolated TI directory; that can hide already installed dependencies.

```r
ti_library = Sys.getenv('TI_R_LIBRARY')
if (!nzchar(ti_library)) ti_library = dirname(find.package('tableintelligence'))
ti_library = normalizePath(ti_library, mustWork=TRUE)
dependency_libraries = .libPaths()
.libPaths(c(ti_library, dependency_libraries))
stopifnot(all(dependency_libraries %in% .libPaths()))
library(tableintelligence)
stopifnot(normalizePath(dirname(find.package('tableintelligence'))) == ti_library)
```

This changes the current R process's search path only. It does not install dependencies or modify global configuration. Then run:


```r
library(tableintelligence)
source(system.file('examples', 'gallery.R', package='tableintelligence'))
run_gallery('gallery-r')
source(system.file('examples', 'api-layers.R', package='tableintelligence'))
run_api_layers('api-r')
```

Check the installed binding with `tableintelligence.__file__` in Python and `find.package('tableintelligence')` in R. The resource bytes, core source identity, SC asset identity, document hashes and image hashes used for this gallery are recorded in [asset-manifest.json](data/asset-manifest.json). Runtime behavior is unchanged by the documentation increment.

## Compare the shared artifacts

```sh
python checks/gallery-parity.py . gallery-python gallery-r
python checks/documentation-examples.py . NEW_SNIPPET_OUTPUT --rscript RSCRIPT_EXECUTABLE
```

The first command checks thirteen whole documents, twelve plans, recommendation/proposal/refusal receipts, exact supplied decimals, separate subtotal scope, source preservation, unrelated branches, undo/redo, local links and image hashes. The second executes nine R and eight Python blocks, including the library-prepend guidance, using your installed packages. The R generator already reopens every R artifact; reopen Python output explicitly with:

```r
d = ti_load('gallery-python/agent-saved.json')
stopifnot(d$revision == 3L)
ti_save(d, 'r-reopened-python.json')
```

Python's parity check loads every R artifact through the public loader. [The runnable code](../python/tableintelligence/gallery_examples.py) is also installed; its R counterpart is [gallery.R](../inst/examples/gallery.R). All generation uses public APIs.

## Optional live native Studio

Obtain the **separate authorized SC bundle** from its owner. Its private canonical destination remains pending; this repository does not supply those private components and does not install from the public SC repository. With Shiny available and the intended TI package installed:

```sh
Rscript examples/render-gallery.R AUTHORIZED_SC_ROOT gallery-r/pivot.json saved-pivot.json 8765
```

Open `http://127.0.0.1:8765`. The same renderer accepts a Python-generated document. To inspect nested detail, use `gallery-r/nested-detail.json`; for keyboard authoring use `gallery-r/agent-saved.json`. Focus the evidence column's width slider, press Right, Preview, Apply, then Undo. This changes layout only. Data edits require owner callbacks, documented separately in [OWNER-WORKFLOW.md](../OWNER-WORKFLOW.md).

For exact screenshots, use the optional [capture script](../checks/capture-gallery.py), which requires Python Playwright and an already installed Edge browser. It starts the authorized native adapter, captures `#studio` directly, and records actual browser outcomes. It does not download browsers or change permissions. Run only on a workstation where that route is supported.

```sh
python checks/capture-gallery.py --source . --r-library R_LIBRARY --adapter-root AUTHORIZED_SC_ROOT --documents gallery-r --rscript RSCRIPT_EXECUTABLE --output NEW_CAPTURE_DIRECTORY
```

This reproduces static gallery views. Live keyboard Preview/Apply/Undo evidence is recorded separately in the published manifest. Screen-reader behavior, all devices, and production SC deployment are not inferred from these captures. The corrected full-width captures use a 2200 × 1200 viewport; all table rectangles are checked to fit within their visible containers. These are single screenshots, not composites. The original 1560 × 1060 captures remain in the previous commit and frozen evidence; screenshots crop the actual Studio element without image editing.

## Historical first attempts

The first gallery recipe used an invalid empty layout command; the example now explicitly requests records. The first R fixture comparison was normalized through public save/reopen after serialized sources already matched Python. A browser assertion initially read a slider during redraw; the recovery waits for its reappearance and target value. Original attempts remain in local engineering evidence. None required a core runtime change.

# Current pivot Studio: light and dark

These are real captures from installed R TableIntelligence with the isolated
ShinyCapabilities adapter and AG Grid Community 36.1.0. No Enterprise pivoting,
new grid renderer, generated mockup or user reference image is used.
The images use a wide viewport to include the rightmost generated column.
Open an image at full resolution to inspect controls and values.

## Business exploration

Rows and Columns create grouped headers and a server-owned hierarchy. Four
authorized measures retain distinct semantics: sum, ratio of components,
weighted mean and distinct count. Totals are computed from filtered observations.

![Business pivot in light theme](images/pivot-native-business-light.png)

![Business pivot in dark theme](images/pivot-native-business-dark.png)

## Scientific comparison

Supplied estimates, uncertainty bounds and sample counts remain separate measures.
Their units and source qualifications remain visible; no uncertainty is averaged.

![Scientific pivot in light theme](images/pivot-native-scientific-light.png)

![Scientific pivot in dark theme](images/pivot-native-scientific-dark.png)

## Human-agent continuation

The visual designer and agent proposals operate on the same persisted document.
Source-bound checks cover stale revision refusal, guarded edits and reopening.

![Continuation workspace in light theme](images/pivot-native-collaboration-light.png)

![Continuation workspace in dark theme](images/pivot-native-collaboration-dark.png)

## Reproduce through public APIs

The installed core constructs all three documents without any UI dependency:

```sh
python -m tableintelligence.pivot_examples --output NEW_DIRECTORY
```

```r
library(tableintelligence)
source(system.file("examples/pivot.R", package = "tableintelligence"))
run_pivot("NEW_DIRECTORY")
```

Rendering additionally requires the explicitly supplied private SC adapter.
Its R-only startup command is:

```text
Rscript start-example.R CORE_LIBRARY ADAPTER_ROOT OUTPUT_DIRECTORY business 8733
```

Replace `business` with `scientific` or `collaboration`. This script calls the
installed example and `ti_studio(..., adapter = sc_pivot_studio, ...)`; it does
not start Python. The adapter has no verified private publication destination
yet. Installing core alone does not install this UI. See [the pivot API guide](../PIVOT.md).

## Precisely checked control behavior

The final native R captures and receipts verify explicit enabled control colors,
hover, selected options and focus outlines in both themes. A separate temporary
disabled-state styling probe is recorded as a probe, not as a claim that these
controls were disabled in the original app. The business run additionally checks
actual Enter-key reorder, Enter/Space expansion focus, exact rendered filtered
totals and saved/reopened pinning. Scientific and continuation runs have narrower
control-color coverage; they do not imply every interaction was independently
tested. No screen-reader certification is claimed.

## Historical first-pivot captures

The earlier [field-designer capture](images/pivot-designer.png) and
[filtered capture](images/pivot-designer-filtered.png) are retained unchanged.
They show the first flat-header adapter and do not demonstrate the newer grouped
headers or hierarchy. Their original [provenance](pivot-provenance.json) remains intact.
Current image identities are recorded in [native pivot provenance](pivot-native-provenance.json).

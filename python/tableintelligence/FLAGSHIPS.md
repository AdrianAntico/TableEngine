# Three installed TableIntelligence experiences

Install the R or Python core with its existing dependencies. No checkout, SC adapter, RI package, browser or network is needed to run these examples. All inputs are installed, supplied synthetic data; both languages use identical fixture bytes.

Python:
```text
python -m tableintelligence.flagship_examples --output NEW_DIRECTORY
```
For an isolated `--target` install, use its exact directory in this process-local Python invocation. This does not change global Python configuration:

```python
import sys
sys.path.insert(0, r"PATH_TO_INSTALLED_TARGET")
from tableintelligence.flagship_examples import run
run(r"NEW_DIRECTORY")
```
 Discover the command through `tableintelligence.capabilities()['examples']`. Read this guide with `importlib.resources.files('tableintelligence').joinpath('FLAGSHIPS.md')`.

R, after loading the intended installed library:
```r
library(tableintelligence)
source(system.file('examples/flagships.R', package='tableintelligence'))
run_flagships('NEW_DIRECTORY')
```
`ti_capabilities()$examples` exposes that installed script. The script also accepts one fresh output path when invoked with Rscript. Read the installed guide at `system.file('doc/FLAGSHIPS.md', package='tableintelligence')`.

The output directory must not exist; no prior experience is overwritten. Each experience writes TableSpec JSON plus a supplied-value preview plan. `RESULTS.json` records the completed workflow. These are usable core documents, not an embedded UI: open a saved file with `load` / `ti_load`, inspect `preview` / `ti_preview`, continue through guarded proposals, or provide it to your separately installed SC renderer or RI-owned consumer. No production owner adapter is silently downloaded.

## Analytical exploration

`analytical-hierarchy.json` preserves owner-supplied parent totals and child observations. `analytical-pivot.json` displays the same supplied baseline/scenario amounts using unique prepared entity/scenario coordinates. The input contains that prepared long-form source; the example computes no total, ratio or estimate. `analytical-selected-detail.json` changes only the selected supporting-record branch from north to south using typed member identity. Detail records have their own schema and grain. Their values never become extra aggregate observations. The hierarchy, pivot and selected-detail variants preserve every input source.

## Scientific comparison

`scientific-comparison.json` compares two supplied scenarios across two periods with exact raw estimates, supplied lower/upper bounds, fraction units, observation counts and qualifications. Exact decimal strings remain separate from display formatting. The illustrative uncertainty statement is supplied metadata, not an estimate calculated by TI. Scenario-period identity is distinct from the unique observation key. No causal or statistical qualification is inferred.

## Human-agent continuation

`human-saved.json` contains a human-authored 240-pixel name column. A proposal made before that change refuses with STALE_REVISION. The agent reopens the current revision and changes only south_support field order and its 280-pixel support width, producing `agent-saved.json`. North_support, the human's width and all sources remain unchanged. Undo restores the human layout; redo restores the agent layout. `collaboration-continued.json` is saved and reopened again. These operations use the same public proposal/command APIs in R and Python; there is no separate agent model.

The examples are readable integration recipes, not a benchmark or readiness claim. Core supplies semantics and authoring; SC supplies interactive appearance and transport; RI supplies report composition and exports. See [INTENT-AUTHORING.md](INTENT-AUTHORING.md) for adapting the operations to another schema.

# Presentation without changing meaning

Generate the light/dark flagship documents through installed public APIs:

```sh
python -m tableengine.presentation_examples --output NEW_DIRECTORY
```

```r
source(system.file("examples", "presentation.R", package = "tableengine"))
run_presentation("NEW_DIRECTORY")
```

These produce identical R/Python documents for hierarchy, pivot, scientific comparison and saved human-agent continuation. Render them only through a separately authorized compatible adapter.

Use a reusable named style, or propose individual changes to an existing table. Settings are saved in `layout.presentation`; source values, units, qualifications, supplied totals and identities remain unchanged. `style_options()` / `style_options()` return the portable property schema. No rendering dependency is needed to author or reopen a styled document.

## Python

```python
import tableengine as ti

style = ti.table_style(
    theme="dark",
    variant="scientific",
    density="comfortable",
    font="system",
    font_size=14,
    accent="teal",
    title="Scientific comparison",
    subtitle="Supplied estimates, ranges and qualifications",
)
proposal = ti.propose_style(
    document,
    expected_revision=document["revision"],
    operation_id="presentation-dark",
    table_style=style,
)
# Inspect proposal["diff"] and proposal["plan"] before committing.
styled = ti.commit_proposal(document, proposal)
ti.save_document(styled, "styled-table.json")
reopened = ti.load_document("styled-table.json")
assert reopened == styled
```

## R

```r
library(TableEngine)

style = table_style(
  theme = "dark",
  variant = "scientific",
  density = "comfortable",
  font = "system",
  font_size = 14L,
  accent = "teal",
  title = "Scientific comparison",
  subtitle = "Supplied estimates, ranges and qualifications"
)
proposal = propose_style(
  document = document,
  expected_revision = document$revision,
  operation_id = "presentation-dark",
  table_style = style
)
# Inspect proposal$diff and proposal$plan before committing.
styled = commit_proposal(document, proposal)
save_document(styled, "styled-table.json")
reopened = load_document("styled-table.json")
stopifnot(identical(reopened, styled))
```

`document` is any validated resident TableSpec, including the installed gallery examples. These snippets deliberately accept the existing table rather than reconstructing its data. An omitted named override preserves the existing setting. An explicit empty title clears it. Ordinary `unset` of `presentation` restores defaults; ordinary undo/redo restores prior layouts. An identical completed operation remains idempotent; an uncommitted proposal against an outdated revision refuses.

## Properties and boundaries

Themes: light/dark. Purpose variants: auto/scientific/exploration/ledger. Density: compact/comfortable/spacious. Fonts: system/serif/mono. Font size: 12–22. Accents: teal/blue/violet. Grid: horizontal/both/minimal. Numerical alignment: left/right. Units: header/context. Declared uncertainty: emphasized/plain. Context: expanded/compact. Context compaction never removes qualifications.

Conditional annotations use an explicitly supplied typed equality and a human-readable label, through `cell_style` / `cell_style`. They do not infer thresholds, statistical significance, or aggregation rules. The same exact decimal and identifier encodings remain in the document.

The isolated SC successor consumes these settings in native R Studio, resident Python Studio, and bounded-record R/Python hosts. All use the same presentation renderer and saved TableSpec. Bounded Preview, Apply and Cancel reuse the current bound page without a provider query; Query/Page/Resync keep their existing provider validation. Styling cached rows is not a source refresh. Remote representations remain records only. These SC assets are not distributed in this core package, and a canonical private SC installation is still pending. Other adapters and Office writers must negotiate presentation support separately. Current RI consumer preserves presentation settings in its scientific-context companion; this does not promise equivalent Office appearance or interactive controls. No SC runtime asset is included here.

Old archives without presentation remain readable. Older installed TI versions with a strict schema may refuse this additive field; use a package build that advertises presentation contract 1 rather than deleting unknown scientific or layout fields.

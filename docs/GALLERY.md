# One supplied dataset, eight perspectives

Six synthetic region/scenario/year observations, two distinct child schemas, and one explicitly supplied portfolio summary. Every screenshot below is actual native SC output from the installed public R gallery. Python produces the same saved documents and plans. These are full-width static screenshots of an optional renderer, not embedded interactive widgets or composites. Rightmost columns are included; open an image at native resolution for readable detail.

Run the installed generators shown in the [README](../README.md#reproduce-the-entire-gallery). Both scripts use the same installed `gallery-input.json`, public proposals and `preview` / `ti_preview`. To make one view from that resource:

```python
import json
from importlib.resources import files
import tableintelligence as ti
bundle = json.loads(files('tableintelligence').joinpath('gallery-input.json').read_text())
base = bundle['document']
name = 'pivot'  # Any name in bundle['views'] below
view = ti.commit_proposal(base, ti.propose(base,
    expected_revision=base['revision'], operation_id='view-'+name,
    changes=bundle['views'][name]))
ti.save(view, 'selected-view.json')
```

```r
library(tableintelligence)
bundle = jsonlite::fromJSON(system.file('examples', 'gallery-input.json',
    package='tableintelligence'), simplifyVector=FALSE)
base = bundle$document
name = 'pivot'  # Any name in names(bundle$views) below
view = ti_commit_proposal(base, ti_propose(base, base$revision,
    paste0('view-', name), bundle$views[[name]]))
ti_save(view, 'selected-view.json')
```

The same two snippets execute every listed recipe; the generator tests all eight. They never mutate the source bundle. Exact raw decimal strings are independent of display formatting.

## Long records

Inspect every supplied observation and exact value.

Recipe name: `records`. Shared TableSpec changes:

```json
{
  "mode": "records"
}
```

![Actual long records rendering](images/records.png)

## Grouped summary

Partition records by region and inspect the separately supplied owner summary. Grouping does not calculate subtotals.

Recipe name: `grouped`. Shared TableSpec changes:

```json
{
  "mode": "grouped",
  "rows": [
    "region"
  ]
}
```

![Actual grouped summary rendering](images/grouped.png)

## Hierarchy

Follow typed parent identities from each baseline to its supplied scenario children. Parent rows remain observations; no rollup is inferred.

Recipe name: `hierarchy`. Shared TableSpec changes:

```json
{
  "mode": "hierarchy",
  "parent_field": "parent"
}
```

![Actual hierarchy rendering](images/hierarchy.png)

## Pivot

Compare region by year and scenario using exact supplied coordinate values. Absent coordinates are not zero.

Recipe name: `pivot`. Shared TableSpec changes:

```json
{
  "mode": "pivot",
  "rows": [
    "region"
  ],
  "columns": [
    "period",
    "scenario"
  ],
  "values": [
    "estimate"
  ]
}
```

![Actual pivot rendering](images/pivot.png)

## Selective breakdown

Open supporting evidence only for the selected North baseline. Other members remain untouched.

Recipe name: `selective-breakdown`. Shared TableSpec changes:

```json
{
  "mode": "grouped",
  "rows": [
    "region"
  ],
  "branches": [
    {
      "id": "evidence",
      "source": "notes",
      "parent_field": "id",
      "member": {
        "type": "string",
        "raw": "north"
      },
      "child_field": "member",
      "fields": [
        "evidence",
        "qualification"
      ]
    }
  ]
}
```

![Actual selective breakdown rendering](images/selective-breakdown.png)

## Different-schema nested detail

Inspect evidence and assumptions beneath one member while retaining two separate child schemas and grains.

Recipe name: `nested-detail`. Shared TableSpec changes:

```json
{
  "filters": [
    {
      "field": "id",
      "value": {
        "type": "string",
        "raw": "north"
      }
    }
  ],
  "branches": [
    {
      "id": "evidence",
      "source": "notes",
      "parent_field": "id",
      "member": {
        "type": "string",
        "raw": "north"
      },
      "child_field": "member",
      "fields": [
        "evidence",
        "qualification"
      ]
    },
    {
      "id": "assumptions",
      "source": "assumptions",
      "parent_field": "id",
      "member": {
        "type": "string",
        "raw": "north"
      },
      "child_field": "member",
      "fields": [
        "parameter",
        "setting",
        "unit"
      ]
    }
  ]
}
```

![Actual different-schema nested detail rendering](images/nested-detail.png)

## Transposed comparison

Compare the same six entities as columns and heterogeneous supplied measures as rows. Units remain attached.

Recipe name: `comparison`. Shared TableSpec changes:

```json
{
  "mode": "comparison",
  "values": [
    "estimate",
    "lower",
    "upper",
    "n"
  ]
}
```

![Actual transposed comparison rendering](images/comparison.png)

## Scientific results

Read exact rates, supplied bounds, record counts and qualifications with grouped scientific headers.

Recipe name: `scientific`. Shared TableSpec changes:

```json
{
  "headers": [
    {
      "id": "supplied-interval",
      "label": "Supplied estimate and 95% range",
      "fields": [
        "estimate",
        "lower",
        "upper"
      ]
    }
  ],
  "column_state": {
    "order": [
      "id",
      "parent",
      "region",
      "scenario",
      "period",
      "estimate",
      "lower",
      "upper",
      "n",
      "note"
    ],
    "pinned": [
      "id"
    ],
    "formats": {
      "estimate": "raw",
      "lower": "raw",
      "upper": "raw"
    }
  }
}
```

![Actual scientific results rendering](images/scientific.png)

## Live interaction, captured from the optional adapter

![Hierarchy after collapsing North](images/interactive-collapse.png)

On the focused hierarchy row, Left collapses North from six visible observations to four; expanding restores six. This preserves the source. The corrected local SC adapter also supports native Enter/Space button activation and retains the same logical button focus. A later row-selection transport redraw retains the selected tree row focus. These corrections are isolated in local adapter source `7b0a43af40365a3882abee9d217e7bdbf688c2ad8af900dfe7dca60311e41502`; the original limitation remains recorded with the prior gallery. The adapter is not distributed by TI and still awaits an authorized private destination. This is bounded browser evidence, not complete keyboard or screen-reader certification.

![Selecting South changes its linked evidence](images/interactive-selection.png)

Selecting the South identity shows Service mix and the South assumptions, rather than North's supporting records. The selection is session state; explicit scoped proposals persist a chosen branch member.

![Filtering observations preserves the independently supplied summary](images/interactive-filter.png)

Preview and Apply restrict the record view to North. The supplied whole-portfolio rate remains `0.14`, visibly labeled with its owner and scope; it is not recalculated from the filtered row.

## Explained discovery

```python
choices = ti.recommend(base, 'compare', {
    'region':'row', 'period':'column', 'scenario':'column',
    'estimate':'measure', 'parent':'parent'})
```

```r
choices = ti_recommend(base, 'compare', list(
    region='row', period='column', scenario='column',
    estimate='measure', parent='parent'))
```

The generated `recommendations.json` records the actual alternatives, explanations and executable command proposals. Goals are the supported `inspect`, `compare`, `explore` vocabulary, with explicit permitted field roles; this is not an unbounded natural-language scientific inference engine. Duplicate coordinates refuse a pivot with `AGGREGATE_REQUIRED`, asking for authoritative aggregates. The hierarchy and comparison alternatives preserve the same prepared values.

See [the generated recommendation](data/recommendations.json) and [the actual recipes](../python/tableintelligence/gallery-input.json). Filtering changes displayed observations; it does not silently recalculate the separately supplied whole-portfolio rate of `0.14`.

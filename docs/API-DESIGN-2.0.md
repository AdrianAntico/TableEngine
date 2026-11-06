# API Design 2.0 — TableEngine mapping

This note records the naming contract TableEngine adopts after reading Codex's PlotEngine implementation at `d8b4a0997c25f39b30a87da735d6fda7e9a5bc7c` on `codex/public-api-replacement`. It is a candidate for the shared standard. It is not a freeze, and it does not change PlotEngine.

## The rule that survived implementation

A structured configuration argument and its constructor share one name. Copy the argument and call it.

```r
Table(clinic, ColumnStyle = ColumnStyle(column = "visits", digits = 0L, grouping = TRUE))
```

```python
te.Table(clinic, ColumnStyle=te.ColumnStyle(column="visits", digits=0, grouping=True))
```

Ordinary values stay ordinary: `title`, `subtitle`, `caption`, `density`, and a theme name. Omitted arguments inherit. `NULL` / `None` clears where that slot allows a clear.

PlotEngine's qualified generator uses the same identity rule, with the native field as the name: `lineStyle=lineStyle(...)`, `grid3D=grid3D(viewControl=viewControl(...))`. Its consistency record counts 3,200 typed parameter/callable pairs and zero generation-invariant naming errors. Retired `Style` aliases are not exported. A `Params` suffix is not part of that public surface.

## Why TableEngine does not add `Params`

The milestone listed `ColumnStyleParams()` as a candidate. The mapping below keeps the existing constructor.

| Candidate | TableEngine constructor | Argument |
| --- | --- | --- |
| `ColumnStyleParams()` | `ColumnStyle()` | `ColumnStyle=` |
| `HeaderStyleParams()` | `HeaderStyle()` | `HeaderStyle=` |
| `CellStyleParams()` | `CellStyle()` | `CellStyle=` |
| `ConditionalStyleParams()` | `ConditionalStyle()` | `ConditionalStyle=` |
| `FootnoteStyleParams()` | `FootnoteStyle()` | `FootnoteStyle=` |
| `AnnotationStyleParams()` | `AnnotationStyle()` | `AnnotationStyle=` |
| `UncertaintyStyleParams()` | `UncertaintyStyle()` | `UncertaintyStyle=` |
| `HierarchyStyleParams()` | `HierarchyStyle()` | `HierarchyStyle=` |
| title / body type | `TitleStyle()`, `TextStyle()` | the same names |
| header levels | `HeaderPath()` | `HeaderPath=` |
| theme object | `Theme()` | `Theme=` also accepts a name |
| plain notes | `footnotes=` | character vector, mutually exclusive with `FootnoteStyle` |

Reasons:

- The argument and the constructor already share a name. A second `Params` spelling would be an alias layer. PlotEngine's predecessor checkpoint had 3,822 mismatched or ambiguous typed formals before aliases were removed.
- Saved tables store `"constructor": "ColumnStyle"` and the other current tags. Renaming the tag would change Save/Open bytes for the qualified baseline. The scientific round-trip stays on those tags.
- `Authoring`, `dataset`, `document`, `propose`, `header`, `pivot_measure`, and `subtotal` are domain objects. They are not presentation configuration and are not renamed.
- `footnotes=` is the scalar-list alternative to `FootnoteStyle`. Passing both raises `FOOTNOTE_CONFLICT`.
- `Theme=` accepts a built-in name or a `Theme` object because both answer "which design." The governed `style_table(theme=)` value is a different vocabulary: `light` or `dark`.

## Cardinality and replacement

One constructor call addresses many targets. A list of `ColumnStyle`, `HeaderPath`, `HeaderStyle`, `CellStyle`, `ConditionalStyle`, `FootnoteStyle`, or `AnnotationStyle` objects is refused (`STYLE_OBJECT`).

Inside one call:

- A scalar broadcasts to every targeted column.
- A named vector or dict changes only the columns it names.
- An unnamed vector must contain one value per targeted column, in order. A one-element list is positional, not a broadcast.
- `CellStyle` pairs one row with several columns, several rows with one column, or two equal-length sequences by position.
- `HeaderPath` level as one string or one character vector is one shared path. A list of paths is one path per column.
- `HeaderStyle` with `column` omitted styles every header.

`Update` then:

- Merges column, header, and cell assignments. A column the new call omits keeps its previous style.
- Replaces a conditional rule with the same column, comparison, and value. `clear=TRUE` removes it.
- Replaces footnotes, the uncertainty specification, and the hierarchy column.
- Appends annotations. That append is the tested contract.
- Keeps `values_digest` when the admitted frame is unchanged.
- Refuses `data=` when the table was created with `Authoring`.

`Theme(ColumnStyle=)` and `Theme(HeaderStyle=)` are defaults. `Render` applies them under the table's own styles. A property set on `Table` or `Update` replaces that property. `None` or `NULL` clears it, so the theme value does not return. `CellStyle` color and fill replace the column color and fill on the named cells. `column="*"` means every column: on a table it is stored per column, and on a theme it follows whatever columns the table has. There is no public argument for a new background, palette, grid, radius, or padding. A column annotation is numbered on that column's header.

## Where the accepted values live

R help is `man/TableEngine-table.Rd`. The package does not run roxygen2. The Rd file is the installed help, which is what `?Table` and `?ColumnStyle` open. Python docstrings on the same constructors repeat the accepted values: digits 0–12, width 48–1200, alignments, currency codes, conditional operators, and the two HTML densities.

## What this does not decide for PlotEngine

PlotEngine's native camelCase names fit a generated ECharts schema. TableEngine's PascalCase names fit a small hand-written presentation vocabulary. Both follow "the argument name is the constructor." Forcing one package onto the other's spelling would hide the thing the user is configuring. The shared standard should state the identity rule, and let each package's vocabulary supply the names.

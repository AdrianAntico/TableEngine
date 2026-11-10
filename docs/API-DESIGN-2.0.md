# API Design 2.0 — TableEngine

This note is the naming contract for TableEngine. The earlier draft rejected a `Params` suffix as redundant. That decision is overridden. The suffix is intentional: autocomplete should show what kind of argument is expected. PlotEngine source is not modified here. Codex owns that migration. TableEngine adopts the shared spelling now so the two reference packages can meet on one rule.

## The rule

| Parameter | Meaning |
| --- | --- |
| `something` | An ordinary value |
| `SomethingParams` | The matching configuration constructor |
| `somethingJS` | Executable JavaScript, only where a product actually has that capability |

The structured argument and its constructor share the name exactly.

```r
Table(
  data = DT,
  title = "Revenue Report",
  ColumnStyleParams = ColumnStyleParams(
    column = c("Revenue", "Margin"),
    digits = c(2, 3),
    grouping = TRUE
  ),
  HeaderStyleParams = HeaderStyleParams(column = "Revenue", fontSize = 14)
)
```

```python
te.Table(
    clinic,
    title="Revenue Report",
    ColumnStyleParams=te.ColumnStyleParams(
        column=["Revenue", "Margin"],
        digits=[2, 3],
        grouping=True,
    ),
    HeaderStyleParams=te.HeaderStyleParams(column="Revenue", fontSize=14),
)
```

Ordinary calls stay short. `title`, `subtitle`, `caption`, `density`, and `theme` are values, not constructors.

```r
Table(data = DT, title = "Revenue", subtitle = "Monthly performance", theme = "nocturne", density = "compact")
```

There is no alias, deprecated wrapper, or second public name for the previous constructors. `dataset`, `document`, `Authoring`, `propose`, `header`, `filter_spec`, `branch`, `column_state`, `pivot_measure`, `subtotal`, and the governed `style_table` record are domain objects. They are not renamed.

TableEngine does not accept executable JavaScript. A string is text. It is not inferred as code, and there is no `JS` argument.

## Theme name and theme object

`theme` selects one of the 32 catalog names from `theme_names()`. `ThemeParams` is a reusable theme object.

Both omitted selects nocturne. A table always has a theme. `theme = NULL` or `theme = None` is not a way to remove the theme. On `Update`, that call with no `ThemeParams` raises `THEME_UNKNOWN`.

When both are supplied, `theme` must be the object's `name` or its `extends` parent. Any other name raises `THEME_CONFLICT`. Omitting the name and passing the object uses the object.

`Update(ThemeParams = NULL)` drops derived theme styles and keeps the catalog parent. `Update(theme = "ember")` replaces the theme object. A property that is still set stays. A reset property takes the new theme's value.

`style_table(theme=)` is a different vocabulary: `light` or `dark`. It does not select nocturne or journal.

## What each constructor configures

| Constructor | Argument | Role |
| --- | --- | --- |
| `ThemeParams()` | `ThemeParams=` | Derived theme, including nested constructors |
| `ChromeParams()` | `ChromeParams=` | Background, surface, type colors, border, grid, radius, padding, palette |
| `TitleStyleParams()` | `TitleStyleParams=` | Title and subtitle text, type, and color |
| `TextStyleParams()` | `TextStyleParams=` | Body family, size, and color |
| `ColumnStyleParams()` | `ColumnStyleParams=` | Alignment, width, format, color, one header band, and `groupShow` (`open`, `closed`, or `always`) |
| `HeaderPathParams()` | `HeaderPathParams=` | Header levels, outer group first |
| `HeaderStyleParams()` | `HeaderStyleParams=` | Header fill, color, size, weight, and alignment |
| `CellStyleParams()` | `CellStyleParams=` | One cell's fill, color, and note |
| `ConditionalStyleParams()` | `ConditionalStyleParams=` | An explicit comparison on supplied values |
| `FootnoteStyleParams()` | `FootnoteStyleParams=` | Footnotes. Mutually exclusive with `footnotes=` |
| `AnnotationStyleParams()` | `AnnotationStyleParams=` | A table note, or a numbered note on a column header |
| `UncertaintyStyleParams()` | `UncertaintyStyleParams=` | A supplied estimate and its supplied bounds |
| `HierarchyStyleParams()` | `HierarchyStyleParams=` | A supplied depth column, or a supplied parent and id |
| `InteractionParams()` | `InteractionParams=` | Sort, filter, search, selection, resize, reorder, pin, visibility, pagination, keyboard, wrapping, copy, edit, CSV export, and the visible-row window (`auto`, 10, 25, 50, or 100) |
| `DataWindowParams()` | `DataWindowParams=` | The rows placed in the grid payload: `offset`, `limit`, and declared `fullCount`. This is payload materialization. `visibleRows` and `pagination` only size the painted viewport |

`ThemeParams` accepts `ChromeParams`, `TitleStyleParams`, `TextStyleParams`, `ColumnStyleParams`, and `HeaderStyleParams`. The same name is used at every level.

## Precedence

`Render` paints in this order:

1. Catalog defaults.
2. The selected theme, including a derived theme.
3. Table configuration, including `ChromeParams` and title text.
4. Column configuration.
5. Cell-specific overrides.

A property set on `Table` or `Update` replaces that property from the layer below. `NULL` in R and `None` in Python remove that override. The current theme or built-in default returns. Omitting the argument on `Update` keeps the current value. `NULL` is not a permanent clear, and it does not paint a transparent placeholder.

`TitleStyleParams(show = FALSE)` hides the title element. `Update(title = NULL)` drops the table title so the theme title returns. `Update(InteractionParams = NULL)` restores the interaction defaults.

`column = "*"` means every applicable column. On a table it is stored on the columns present when the table is finished. On a theme it stays symbolic and follows the table's columns. An unknown column is `COLUMN_UNKNOWN`.

`title` and `TitleStyleParams(text=)` must be the same string when both are supplied and `title` is not null. A mismatch is `TITLE_CONFLICT`. `Table(title = NULL)` does not conflict with a theme or title-style string, because that null is the default omission.

`ChromeParams(foreground=)` and `TextStyleParams(color=)` must agree when both are set. `padding` must agree with `paddingX` and `paddingY`. `emphasis` must agree with the first palette color. A disagreement is `CHROME_CONFLICT`.

## Cardinality and replacement

One constructor call addresses many targets. A list of `ColumnStyleParams`, `HeaderPathParams`, `HeaderStyleParams`, `CellStyleParams`, `ConditionalStyleParams`, `FootnoteStyleParams`, or `AnnotationStyleParams` objects is refused (`STYLE_OBJECT`).

Inside one call:

- A scalar broadcasts to every targeted column.
- A named vector or dict changes only the columns it names.
- An unnamed vector must contain one value per targeted column, in order. A one-element list is positional, not a broadcast.
- `CellStyleParams` pairs one row with several columns, several rows with one column, or two equal-length sequences by position.
- `HeaderPathParams` level as one string or one character vector is one shared path. A list of paths is one path per column.
- `HeaderStyleParams` with `column` omitted styles every header.

`Update` then:

- Merges column, header, cell, and chrome assignments. A target the new call omits keeps its previous style.
- Replaces a conditional rule with the same column, comparison, and value. `clear = TRUE` removes it.
- Replaces footnotes, the uncertainty specification, and the hierarchy column.
- Appends annotations. A column annotation is numbered on that column's header.
- Keeps `values_digest` when the admitted frame is unchanged.
- Refuses `data=` when the table was created with `Authoring`.

## Save and Open

The archive stores the constructor tag that the public function uses, including `ThemeParams`, `ChromeParams`, and `ColumnStyleParams`. Old tags are not written and are not required to open. `Save` of a `ThemeParams` object writes a theme record. `Save` of a table writes the table, including a derived theme stored on it.

## Where the accepted values live

Roxygen comments in `R/table.R` generate one help page per constructor. `?ColumnStyleParams` is that page. The namespace file stays hand-written. Python docstrings on the same constructors repeat the accepted values: digits 0–12, width 48–1200, alignments, currency codes `USD`, `EUR`, and `GBP`, font weights 400, 500, 600, and 700, conditional operators, and the two HTML densities `comfortable` and `compact`.

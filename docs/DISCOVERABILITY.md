# Discoverability notes

These are limits of the public surface as it stands. They are not a request to change the qualified renderer.

The naming decision is in [API Design 2.0](API-DESIGN-2.0.md). Presentation arguments already share a name with their constructor. A `Params` suffix was not added. `?Table` and the Python docstrings list the accepted values and the `Update` rules.

The IDE path for a standalone table is `Table`, `Update`, and the style constructors. `?Table` in R and the Python docstrings name those arguments. `theme_names()` and `theme_tokens()` name the designs and the translated colors. `layout_options()`, `source_field_options()`, and `style_options()` return schemas. They are complete and dense. A newcomer still needs the README pictures to see what a mode looks like.

## Theme derivation

`Theme(extends=, TitleStyle=, TextStyle=, ColumnStyle=, HeaderStyle=)` changes the title, the body type, and the column and header defaults that `Render` uses. The parent keeps its background, palette, grid, radius, and padding. There is no public argument for a replacement background.

A property on `Table` replaces the same property from the theme. `None` or `NULL` clears it. `column="*"` means every column.

`Save(theme, path)` writes a theme record. `Save(table, path)` writes the table, including a derived theme stored on it.

## Two theme vocabularies

`Table(Theme=)` uses the 32 PlotEngine names. `style_table(theme=)` uses `light` and `dark`. Those are the governed presentation record. They do not select nocturne or journal.

`Table(density=)` is `comfortable` or `compact`. `style_table(density=)` also accepts `spacious`. Spacious is stored on the document. The standalone HTML renderer does not use it.

## What the HTML shows

`UncertaintyStyle` composes `estimate (lower, upper)` and still shows the lower and upper columns.

`AnnotationStyle(column=)` numbers that note and draws the number on the column header. A note without a column stays under the title.

`ConditionalStyle` accepts `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, and `between`. A comparison named `significant`, `favorable`, or `threshold` is refused. The mark wraps the value.

An apostrophe in a title is escaped in Python HTML and left as itself in R HTML.

## Document modes and pictures

`layout_options()$mode` lists `records`, `grouped`, `pivot`, `hierarchy`, `property`, `comparison`, and `sectioned`. Those modes are plans. The interactive pictures in the README are ShinyCapabilities. `Table` can draw a prepared frame that looks like a cross-tab, a comparison, a property list, or an indented tree. That drawing is not the document mode.

`propose_pivot` performs an authorized reduction. `Table` does not. An empty pivot coordinate stays absent.

`sectioned` has no screenshot in this README.

`header=` is the constructor name on `command` and `propose`. `headers=` is still accepted and is the stored layout key. Supplying both raises `HEADER_ARGUMENT`. A `changes=` list still exists beside the typed arguments. The typed arguments are the path the README teaches.

## Editing, windows, and charts

`EditSession` / `edit_session` commits a registered field through an owner callback. There is no callback-free grid editor.

`window_source` pages records. It does not serve a remote pivot, hierarchy, detail, or suppression query.

`exploration_views()` includes bar and heatmap descriptors. PlotEngine draws those charts. TableEngine selects cells and does not render them.

`studio()` requires an adapter. `studio_capabilities()` describes the hosts. It does not launch one.

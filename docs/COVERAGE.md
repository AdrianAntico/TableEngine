# Showcase coverage

The pictures are screenshots of `Render` unless the surface says Studio. Regenerate the installed-renderer pictures with `python dev/checks/capture-showcase.py`. Studio pictures were captured from ShinyCapabilities and are not produced by that script.

| Capability | What you do | Picture | Call |
| --- | --- | --- | --- |
| Records | Show every supplied row | [records](images/showcase/records.png) | `Table` |
| Grouped headers | One band over several columns | [grouped](images/showcase/grouped.png) | `ColumnStyleParams(group=)` |
| Header paths | A path of labels per column | [headers](images/showcase/headers.png) | `HeaderPathParams` |
| Hierarchy | Indent by a supplied depth | [hierarchy](images/showcase/hierarchy.png) | `HierarchyStyleParams` |
| Prepared cross-tab | Display coordinates you already built | [crosstab](images/showcase/crosstab.png) | `Table` |
| Prepared comparison | Measures by scenario, as display text | [comparison](images/showcase/comparison.png) | `Table` |
| Scientific interval | Show a supplied lower and upper beside the estimate | [scientific](images/showcase/scientific.png) | `UncertaintyStyleParams` |
| Financial format | Currency, grouping, a credit, a blank | [financial](images/showcase/financial.png) | `ColumnStyleParams(currency=, grouping=, digits=)` |
| Property list | Key and value rows you prepared | [property](images/showcase/property.png) | `Table` |
| Suppression | Keep a zero, and mark an owner suppression | [suppressed](images/showcase/suppressed.png) | `annotate_source`, `project_authoring` |
| Wide layout | Many columns, then a narrow window | [wide](images/showcase/wide.png), [narrow](images/showcase/wide-narrow.png) | `Table` |
| Keyboard focus | Arrow keys move the active cell | [focus](images/showcase/wide-focus.png) | standalone HTML |
| Number formats | Before and after percent, grouping, and USD | [before](images/showcase/numbers-before.png), [after](images/showcase/numbers-after.png) | `ColumnStyleParams` |
| Header color | Fill and type color | [before](images/showcase/headers-before.png), [after](images/showcase/headers-after.png) | `HeaderStyleParams` |
| Conditional mark | An explicit comparison | [before](images/showcase/conditional-before.png), [after](images/showcase/conditional-after.png) | `ConditionalStyleParams` |
| Cell note | Fill and note on one cell | [before](images/showcase/cells-before.png), [after](images/showcase/cells-after.png) | `CellStyleParams` |
| Density | Comfortable and compact | [comfortable](images/showcase/density-comfortable.png), [compact](images/showcase/density-compact.png) | `density` |
| Built-in themes | All 32 names, classified | [sheets](images/showcase) | `ThemeParams`, `theme_names` |
| Derived theme | Title size, title color, and body size on a parent | [base](images/showcase/theme-base.png), [extended](images/showcase/theme-extended.png) | `ThemeParams(extends=, TitleStyleParams=, TextStyleParams=)` |
| Theme defaults, then column and cell | Two decimals, a column color, a cell fill, and a cleared format after a theme change | [defaults](images/showcase/theme-defaults.png), [column](images/showcase/column-override.png), [cell](images/showcase/cell-override.png), [cleared](images/showcase/cleared-digits.png) | `ThemeParams`, `ColumnStyleParams`, `CellStyleParams` |
| Chrome | Background, dashed grid, radius, padding, and palette | [chrome](images/showcase/chrome.png) | `ChromeParams` |
| Composed page | Groups, formats, cutoff, notes | [flagship](images/showcase/flagship.png) | `Table` |
| Update and save | Switch theme and density, then reopen | the restyle example in the README | `Update`, `Save`, `Open`, `Export` |
| Governed revision | Headers, an authorized sum, a dark compact record | README governed example | `dataset`, `propose`, `propose_pivot`, `style_table`, `save_document` |
| Studio records, grouped, hierarchy, pivot, breakdown, nested detail, comparison, scientific | Interactive layout of one source | [gallery](GALLERY.md) | document modes, rendered by ShinyCapabilities |
| Studio filter, selection, collapse, width | Browser controls | `docs/images/interactive-*.png` | ShinyCapabilities |
| Studio pivot designer | Grouped Community headers | [business light](images/pivot-native-business-light.png) | ShinyCapabilities |

`sectioned` is a document mode and does not have a picture in this README. Spacious density is a governed style value and is not an HTML density. Bar and heatmap exploration views are descriptors for PlotEngine, not TableEngine drawings.

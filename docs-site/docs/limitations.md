# Limitations

TableEngine draws the table you prepared.

- `Table()` does not aggregate, invent an interval, or infer a currency. An authorized reduction is `pivot_measure`. None of the tables on this site call it.
- Currency and percent on the same column raise `FORMAT_CONFLICT`.
- Percent display multiplies the stored value by 100. A conditional comparison uses the stored value.
- `UncertaintyStyleParams` draws the estimate with the lower and upper columns you name. Those bound columns stay visible. The carbon-dioxide table does not use it, because that file publishes one uncertainty rather than two bounds.
- Hierarchy numbers are not a rollup. A parent cell stays empty when the frame leaves it empty.
- An integer past 2^53 stays decimal text. The witness is 9007199254740993.
- The default theme is nocturne. Ink is a light surface.
- `Export` writes HTML or CSV. A slide needs the `tableengine[slides]` extra.
- The grid on the page is AG Grid Community, bundled with the package.
- R accepts a data.table. Python accepts a polars frame.

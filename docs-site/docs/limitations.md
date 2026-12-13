# Limitations

TableEngine draws the table you prepared.

- `Table()` does not aggregate, invent an interval, or infer a currency. An authorized reduction is `pivot_measure`. None of the tables on this site call it.
- Currency and percent on the same column raise `FORMAT_CONFLICT`.
- Percent display multiplies the stored value by 100. A conditional comparison uses the stored value.
- `UncertaintyStyleParams` draws the estimate with the lower and upper columns you name. Those bound columns stay visible. The carbon-dioxide table does not use it, because that file publishes one uncertainty rather than two bounds.
- An integer past 2^53 stays decimal text. The witness is 9007199254740993.
- The default theme is nocturne. Ink is a light surface.
- `Export` writes HTML or CSV. A slide needs the `tableengine[slides]` extra.
- The grid on the page is AG Grid Community 36.3.0, MIT, bundled with the package. Enterprise features are not included.
- R accepts a data.table. Python accepts a Polars or pandas frame. A pandas frame needs the tableengine[pandas] extra. A pandas NaN is missing and becomes null. Pandas infinity is refused. A Polars NaN or infinity is refused.
- The depth column that sets the indent stays on the population page. Hierarchy numbers are not a rollup, and a parent cell stays empty when the file leaves it empty.
- The carbon-dioxide footnote is the supplied uncertainty from the NOAA file. It is not a confidence interval. The consumer-price column is the index level, 1982-84=100. It is not a rate of change. The unemployment column is already in percent, so that page sets digits and prints the stored rate.
- The witness integer is a supplied value. It is not a measurement from a file.
- The treasury conditional compares each stored spread with zero. In the 21-date window every spread is positive, so that page shows the comparison with no filled cell. The operating review fills kept share: above 95 percent in green, under 90 percent in rose.
- Spread on the treasury page is the ten-year print minus the two-year print, stored while the snapshot was built. It is not a published series. A one-level header path is one band. It is not a second copy of the column title.

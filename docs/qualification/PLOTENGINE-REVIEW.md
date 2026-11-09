# Independent PlotEngine review

Reviewed `codex/public-api-replacement` at `d8b4a0997c25f39b30a87da735d6fda7e9a5bc7c`. The checkout used for the probes is a separate worktree. PlotEngine source was not modified. This is not a Product-Ready score.

Codex's own consistency note reports 910 Python tests, 9,718 R expectations, 33 chart families, 32 themes, and 202 native captures. Those counts were not re-run here. The notes below are from reading the contract and from Python calls against that commit.

## Naming

The shipped rule is: copy the parameter name and call a constructor with that same name.

```python
pe.Lines(data, x="Month", y="Revenue", title=pe.title(text="Revenue"), lineStyle=pe.lineStyle(width=2))
```

`title`, `legend`, `tooltip`, `toolbox`, `dataZoom`, `markLine`, `series`, and `axis` are real exported constructors. `dir(plotengine)` contains no public name ending in `Params`. The predecessor `Style` aliases are not exported. Python `global_` is the documented keyword exception for native `global`.

That is a different convention from a PascalCase `SomethingParams` suffix. It is the convention that survived PlotEngine's generator. TableEngine's mapping is in [API-DESIGN-2.0.md](../API-DESIGN-2.0.md).

## What ordinary calls did

Python 3.12 imported `python/src` from that commit. Polars supplied three rows. No browser was opened.

| Call | Result |
| --- | --- |
| `Lines` with `theme="journal"`, `title`, `legend`, `tooltip`, `toolbox`, `dataZoom(type="slider")`, `markLine`, and `lineStyle` | Returned a chart |
| `Update(..., series=series(target="Forecast", lineStyle=lineStyle(width=4)))` | Returned a chart |
| `Lines` with `y_axis=[0, 1]` and `axis(axis="y", index=1, name="Volume")`, then `Save` / `Open` | Reopened a chart |
| `Update` of `axis(axis="y", index=1)` on a chart that had only one y axis | Refused: `axis index does not exist in supplied chart` |
| `title={"text": "no"}` | Refused: `title requires title(...) or an ordered typed collection` |
| `theme="not-a-theme"` | Refused: `VI_DESIGN: unknown registered name` |

`Save` returned a path and `Open` returned a chart. A wrong object shape and an unknown theme failed before admission.

## Discoverability

The signature is the discovery surface, and it is large. `inspect.signature(Lines)` includes the root components and the line-series fields on one function. `series` alone is about 15,000 characters. `title`, `legend`, `tooltip`, `toolbox`, `dataZoom`, `markLine`, `axis`, `lineStyle`, and `textStyle` expose keyword parameters with literal domains. None of those nine constructors had a docstring.

A reader can see that `title=` expects `title`. They cannot see, from the docstring, which of `title`'s many parameters apply to a line chart. The generated guide `docs/NATIVE-NAME-CONFIGURATION.md` lists native paths. It is a catalog, not a short answer. `docs/PUBLIC-API-WORKFLOWS.md` is where the two-axis call is actually taught. Finding it required the guide. The signature did not say that `axis(index=1)` is valid only after `y_axis` creates that axis.

`animationDelay` on `Lines` is typed `float | JS | None`. The scalar and the JavaScript callback share one parameter. They are not separately named mutually exclusive arguments. `JS` exists. A `JS` suffix on the parameter name does not.

R was loaded with `pkgload::load_all` and was not installed into a library. The name collisions that load produces are in Confirmed gaps.

## Confirmed gaps

These calls were repeated against the same worktree after the first pass. Python reports `__version__` `0.1.0`. `pkgload::load_all` of the same tree reports R package version `0.3.0`. R was not installed into a library.

| Call | Result |
| --- | --- |
| `title(..., subtitle=...)` | Refused. The parameter is `subtext`. Python accepts `subtext="Supplied"` and drops the generated source sentence. |
| The same title in R, `title(text="From R", subtext="kept")` | Refused: `source context: cannot hide the retained source/currentness or analytical qualification.` R keeps `Source: unspecified; currentness: unknown` unless that sentence stays in `subtext`. |
| `dataZoom(type="wheel", start=0, end=10)` on `Lines` | Accepted. The option stores `type: "wheel"`. |
| `Lines(..., grid3D=grid3D(viewControl=viewControl(alpha=32, beta=35, distance=260)))` | Accepted. A 2D line option contains `grid3D.viewControl.alpha` 32. |
| `Theme(name="review-ink", lineStyle=lineStyle(width=4, color="#336699"), title=title(text="Themed"))` passed as `theme=` | The series line width is 4. The chart title stays `Revenue by Month`. The root option also contains `chord`, `graphGL`, `line3D`, `lines3D`, and `linesGL`. |

`Lines` exposes `grid3D`, `geo3D`, `globe`, `xAxis3D`, `yAxis3D`, and `zAxis3D` beside `title` and `lineStyle`. `animationDelay` is `float | JS | None` on one parameter. There is no `animationDelayJS`. After `pkgload::load_all`, `find()` lists `matrix`, `title`, `legend`, and `axis` in PlotEngine ahead of base and graphics. `filter` stays in stats.

`title`, `series`, and `Update` are large unions. `series` is on the order of 270 parameters. A signature that lists `grid3D` on `Lines` does not say that the field will be stored on a 2D chart, and a signature that lists `title=` on `Theme` does not say that the chart title will stay unchanged.

## What this does not support

The callable count is not a 10. The hands-on path for a titled, themed, marked line with a slider, a toolbox, a targeted series update, and Save/Open works in Python. The same surface admits a 3D grid and a `wheel` zoom on a line chart, writes series-type buckets onto the root option from a theme, and treats a subtitle differently in R and Python. GL families, a screen reader, and the published R test suite were not re-executed.

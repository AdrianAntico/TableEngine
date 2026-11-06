# Independent PlotEngine review

Reviewed `codex/public-api-replacement` at `d8b4a0997c25f39b30a87da735d6fda7e9a5bc7c`. The checkout used for the probes is a separate worktree. PlotEngine source was not modified. This is not a Product-Ready score.

Codex's own consistency note reports 910 Python tests, 9,718 R expectations, 33 chart families, 32 themes, and 202 native captures. Those counts were not re-run here. The notes below are from reading the contract and from Python calls against that commit.

## Naming

The shipped rule is: copy the parameter name and call a constructor with that same name.

```python
pe.Lines(data, x="Month", y="Revenue", title=pe.title(text="Revenue"), lineStyle=pe.lineStyle(width=2))
```

`title`, `legend`, `tooltip`, `toolbox`, `dataZoom`, `markLine`, `series`, and `axis` are real exported constructors. `dir(plotengine)` contains no public name ending in `Params`. The predecessor `Style` aliases are not exported. Python `global_` is the documented keyword exception for native `global`.

That is a different convention from a PascalCase `SomethingParams` suffix. It is the convention that survived PlotEngine's generator. TableEngine's mapping is in [API-DESIGN-2.0.md](API-DESIGN-2.0.md).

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

R was not installed from this commit for this review. The R generators follow the same names, and the contract warns that some native constructors collide with base R (`matrix`, and similar). That collision is real API surface. It was not executed here.

## What this does not support

The callable count is not a 10. The hands-on path for a titled, themed, marked line with a slider, a toolbox, a targeted series update, and Save/Open works in Python. The same surface is hard to learn because the signatures are unions of every applicable native field, the constructors have no docstrings, and a second axis is a two-argument recipe rather than a single obvious parameter. GL families, screen-reader behavior, and the published R suite were not re-executed in this review.

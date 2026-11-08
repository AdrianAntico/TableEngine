# TableEngine independent Product-Ready scorecard

**Verdict: NOT_PRODUCT_READY_10. Qualification is PARTIAL because browser execution is blocked.**

Audited commit: `3352daf21e4acda725705d6ca8faa0309c43c044`; tree `7d3a2b290ba17e5423512be214f09424198fffa4`.

Scores are conservative judgments of the supported product in the measured scope, not averages of tests or percentages of capabilities. Anchors: 0 = observed unusability in the tested dimension; absent evidence = UNSCORED, 3 = critical correctness blockers, 5 = substantial working core with material blockers, 7 = useful broad product with remaining gaps, 8–9 = strong evidence with bounded remaining work, 10 = every applicable dimension independently qualified without material blocker. Lack of coverage is not a functional failure. UIV is intentionally unscored rather than assigned a false product score.

| Dimension | Score | Evidence and limitation |
|---|---:|---|
| BRD | 7 | Broad ordinary/governed lifecycle, typed presentation and 29 agent routes exist; supported combinations and discovery routes fail; interactive breadth unverified. |
| UIV | UNSCORED | Blocked: no actual browser screenshots or responsive visual inspection. A numeric visual-quality score would be invented. |
| UXC | 6 | Typed interfaces and actionable ordinary refusals work; broken discovery IDs, inconsistent validation and preview metadata hinder workflows. Browser ergonomics unverified. |
| PKG | 7 | Fresh installed Python/R packages and vendored Community assets work; full R suite passes; two Python browser gates hard-code Windows Edge and cannot run here. Documentation generation checks pass in configured environment. |
| ARC | 8 | Native data.table/Polars, typed exact-name slots, shared renderer and owner boundaries are coherent. Adapter coercion and ordinary Open admission duplicate incomplete validation. |
| SCI | 3 | Four critical value-preservation findings prevent reliance on affected routes despite strong finite-binary64 controls. |
| REL | 4 | Ordinary positive persistence works but malformed Open, projection/coercion losses and combined export failures remain. |
| AGT | 4 | Actual 10-tool server works on positive paths; all 29 advertised example_id chains fail and adapters silently change input in confirmed cases. |
| PERF | 7 | Bounded package measurements completed up to 100k×8, wide/long/styled data. R Save/CSV are substantially slower than Python here; browser responsiveness untested. |

No overall arithmetic mean is reported: it would conceal scientific and reliability blockers. Scores are combined product judgments; runtime evidence and R/Python differences are itemized in the coverage matrix and issue register. UI completion and corrections require a fresh independent rerun before reconsidering 10.

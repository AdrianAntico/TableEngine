# Product-Ready 10 — candidate standard

TableEngine and PlotEngine are the reference pair for this standard. This file is the TableEngine side of that conversation. It does not assign PlotEngine a score. Codex reviews TableEngine after this branch. Neither package is merged from this note.

A 10 means no meaningful remaining gap against the accepted product standard. It does not mean every platform, every screen reader, or every Studio adapter has been certified. Narrowing the product so the score is easy is a disqualifier.

## API contract

1. Ordinary values use ordinary parameter names.
2. A structured configuration argument and its constructor share one name. The caller copies the name and calls it.
3. Nested configuration uses the same rule.
4. A JavaScript callback, where the product has one, is a separate argument with a `JS` suffix, mutually exclusive with the scalar alternative.
5. Domain objects stay domain objects. A dataset, a proposal, an observation, and an authoring record are not renamed because they are structured.
6. Installed R help and Python docstrings state the accepted values. The IDE signature shows the arguments.
7. One configuration must not change a target it does not name. Lists of the same constructor are either defined or refused. Replacement versus merge is stated on `Update`.
8. Alias layers that duplicate a constructor under a second public name are a gap, not a compatibility feature, once the identity rule holds.

TableEngine's mapping is [API-DESIGN-2.0.md](API-DESIGN-2.0.md). PlotEngine's shipped form of rule 2 uses native field names. The `Params` suffix did not survive that implementation.

## Seven categories

**BRD.** The installed package can build the structures it claims, and the README shows each one. A structure that exists only in Studio is labeled Studio. A document mode without a picture is named as a mode.

**UIV.** Screenshots come from the renderer. Themes are the real registry. Missing values, suppression, and supplied intervals are visible as themselves. Keyboard focus and a narrow viewport are shown when the page supports them.

**UXC.** A new reader can select a theme, format a column, mark a cell, save, and reopen without reading implementation files. Update rules are predictable. Examples contain no qualification assertions.

**PKG.** A fresh install with the declared dependencies imports `Table` and the style constructors. Signatures, help, and examples match the installed code. Python and R examples run.

**ARC.** Presentation, the governed document, and Studio are separate. The HTML theme vocabulary and the document `light`/`dark` vocabulary are not mixed. Charts belong to PlotEngine. Reports belong to ReportIntelligence.

**SCI.** Admitted binary64 values, large integers, timestamps, missingness, suppression, supplied bounds, and explicit computational authority survive Save/Open and a presentation change. The renderer does not invent an aggregate, an interval, or a zero.

**REL.** Save/Open, style-only update, and a second process agree on the value digest. Failures are typed refusals. A material renderer or admission change is timed against the previous qualified measurement.

## Disqualifying gaps

- A public example that checks a digest, a hash, or an internal slot in order to teach the product.
- A screenshot that is not a render of the documented call.
- A structured presentation argument with no constructor, and no written reason.
- A style that changes a column, cell, or header the caller did not name.
- A Save/Open path that collapses missing and zero, or that changes a value because the theme changed.
- A claim that Studio behavior is part of `pip install` or `R CMD INSTALL`.
- A score given because a generator emitted many callables.

## Representative checks

1. Build a five-row table, choose a theme, export HTML.
2. Format one numeric column and confirm the other columns keep their text.
3. Mark one comparison and confirm a non-matching cell is unmarked.
4. Save, reopen, change only the theme, and compare `values_digest`.
5. Suppress one cell and confirm a supplied zero in another cell stays zero.
6. Draw a supplied interval and confirm a missing estimate stays blank while its bounds remain.
7. Ask `theme_names()`, `layout_options()`, and `?Table` / the Python docstring for the next constructor.
8. Repeat the value check in a fresh process.

## TableEngine candidate, this branch

The presentation constructors, the renderer, and the value admission path are the implementation. Theme column, header, and title styles are defaults. A property on `Table` or `Update` replaces that property, and `None` or `NULL` clears it. The README gallery on the parent commit shows the structures, the 32 themes, and the before/after customizations. Those pictures predate the theme-default rendering. The argument names match the constructors in the installed help and the Python docstrings.

The PlotEngine hands-on notes are in [PLOTENGINE-REVIEW.md](PLOTENGINE-REVIEW.md). This branch does not declare Product-Ready 10. Remaining limits are in [DISCOVERABILITY.md](DISCOVERABILITY.md): no background, palette, grid, radius, or padding override, `sectioned` without a screenshot, spacious density only on the document, and Studio interaction owned by a separate adapter. R help is hand-written Rd, not a roxygen2 build. Those are meaningful limits. Codex's review decides whether they block the reference standard.

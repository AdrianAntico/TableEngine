# Browser completion

This change follows the qualified 518e521 source, retaining its scientific and
agent contracts. It uses AG Grid Community 36.3.0 without modifying vendored code.

| Finding | Reproduced behavior | Current behavior |
| --- | --- | --- |
| Export counts | An open menu retained six rows after native filtering left one | Native filter, selection and model events refresh counts; clicking computes current scope again |
| Focus loss | Not reproduced: the installed parent already filters while focus remains in the floating input | Native debounce preserved; typing, Enter, Escape and clearing exercised |
| Discovery | Invalid width refused with the bare WIDTH code, although agent guidance already explained it | R/Python width errors name the constructor and accepted range; all existing discovery routes remain |
| Descending blanks | Empty and null text appeared before populated text/numbers | Blank tokens stay last ascending and descending, including supplied hierarchy siblings; no data rewrite |
| Long headers | A narrow caller-sized column produced four awkward wrapped lines | Two-line label, full title and accessible name, native resize/sort/filter preserved |

Browser verification uses installed R/Python output at 1200, 768 and 390 pixels.
The maintained fixtures also include a 20,000-row, 15-column table and two
independent embedded components. Native instance identity, scoped filtering,
selection, targeted replacement, column resize/reorder, cleanup and host events
are observed. Scientific ULP and signed-zero tokens remain exact in the native
payload and scoped downloaded CSV. Save/Open remains data/presentation persistence,
not persistence of host browser interaction state.

Reproduction: run `dev/checks/browser-completion-fixtures.py NEW_DIRECTORY` with the
installed package on PYTHONPATH, serve that directory over loopback, and use
Playwright CLI in Chrome to run `dev/checks/browser-completion.js`. That driver uses
the current page origin. Optional r.html and r-reopened.html are inspected when
present. Use the same supplied six-row fixture through installed R for those pages.
Source tests additionally execute the shipped native comparator in Node.

Limitations: very long headers remain visually ellipsized at explicit narrow widths;
resize or use the full header name/hover. NaN/infinity are refused, not silently
converted to blanks. Browser editing changes display text and does not authorize
scientific writeback. Hosts reserve AG Grid's native `.ag-*` CSS namespace; pinned
upstream styles are not shadow-DOM isolated. This is bounded engineering evidence,
not an independent Product-Ready 10 certification or cross-platform qualification.

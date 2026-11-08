# Implementation handoff

This is an independent audit, not authorization to merge or change other owners. Implement in a separate implementation branch; do not edit the audit's expected outcomes merely to make tests green.

1. **Stop silent numerical changes:** SCI-001 nanosecond admission, SCI-004 R projection, TE-AGT-002 numeric coercion, TE-AGT-003 integer overflow/sentinel. Preserve exactly or refuse explicitly. Check the entire conversion path, including warnings lost at subprocess boundaries.
2. **Restore trustworthy typed persistence:** SCI-002 complete ordinary Open validation and duplicate-key refusal; TE-AGT-004 declared null/empty dtype; SCI-005 exact numeric comparisons at wide-integer boundaries. Original values and semantic type are separate obligations.
3. **Close advertised workflows:** TE-AGT-001 discovery IDs must be consumable; TE-AGT-005 nested shape/key validation must agree across adapters; TE-AGT-006 preview truncation must be truthfully labeled.
4. **Compose formatting and exports correctly:** SCI-003 interval/estimate formatting; UI-001 compound filter evaluation in filtered CSV. Preserve supplied lower/upper values and intentional hierarchy semantics.
5. **Complete actual product qualification:** execute audit/browser/independent_browser.py on a supported browser runtime; independently adjudicate any harness expectations; capture desktop/tablet/mobile representative themes and real controls/downloads. Add resizing, pointer scroll, live theme/update and assistive-technology checks omitted from this harness.
6. **Recheck package performance:** reproduce the measured R Save/CSV cost before optimizing. No universal latency target is inferred. Browser responsiveness remains a separate measurement.

## Regression gates

- Run independent scientific Python/R tests and cross-language original-byte fixtures.
- Run independent agent stdio and parity sweeps, plus expected-contract regression tests.
- Run shared renderer function witness, then verify actual filtered CSV downloads.
- Run existing fresh installed R and Python suites; give browser tests a portable executable selector rather than requiring a personal Windows path.
- Verify same source identity, all generated documentation checks, source preservation and explicit remaining limits.

No external integration, estimation, arbitrary-precision feature, model benchmark, backward-compatibility requirement or unrelated API redesign is added by this handoff. Direct package execution remains an acceptable agent route where MCP is unsuitable.

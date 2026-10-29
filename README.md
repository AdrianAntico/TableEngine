# TableIntelligence

Standalone R and Python core for portable table specifications, exact typed values, supplied-value plans, guarded authoring and persistence. Analytical owners supply calculations and scientific authority. ShinyCapabilities owns interactive rendering and transport; ReportIntelligence owns report placement and export. These owner adapters are separate dependencies, not bundled UI or analytical engines.

Run the [three installed flagship experiences](FLAGSHIPS.md) in R or Python, without a checkout or UI adapter.

Start with [TESTING.md](TESTING.md) for isolated installs and the self-contained core suite. [OWNER-WORKFLOW.md](OWNER-WORKFLOW.md) documents edit/refresh contracts and explicitly supplied owner adapters. [BOUNDED.md](BOUNDED.md) covers native bounded records. [SUBTOTAL-EXPORT.md](SUBTOTAL-EXPORT.md) describes the separate report-consumer contract. [CAPABILITY-LEDGER.md](CAPABILITY-LEDGER.md) states scope and limitations.

R/Python public document, command, preview, save/load and discovery APIs share the same specification. Resident structures include records, grouped/sectioned, property/comparison, supplied pivots and hierarchy. Typed scoped details retain separate grain. No totals, uncertainty, ratios or distinct counts are inferred. Duplicate pivot coordinates require authoritative prepared values.

Use exported ti_save/ti_load or save/load. An application supplies its owner callbacks and a separately authenticated adapter root for Studio or reporting. The core checkout does not contain those owner assets. Core tests require no SC/RI adapters or browser. Integration tests remain in the separately maintained integration bundle; see [TESTING.md](TESTING.md).

This private source package has no selected license and retains provisional R maintainer metadata. No public registry release, universal browser/accessibility support or performance superiority is claimed.

See [INTENT-AUTHORING.md](INTENT-AUTHORING.md) for explicit semantic discovery, portable proposals and safe scoped continuation.

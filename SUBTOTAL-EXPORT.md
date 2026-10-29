# Scientific context and separate reporting adapters

The TI core preserves typed observations and supplied non-observation subtotals with identity, label, authority, scope, qualifications and exact values. Totals never become observation rows and do not recalculate under filters. The core does not export Office files or calculate aggregates.

A separately supplied RI-owned adapter exposes report_tables and numeric_report_tables through authenticated ReportIntelligence public APIs. It must return separate observation/detail/subtotal tables and mandatory exact scientific context. Callers must place every returned table at the intended audience scope. Different-schema details retain their grain; hierarchy/pivot representation is disclosed when rectangularized.

Numeric projection is explicit by source ID and field. Identifiers, suppression, missing values and nonrepresentable exact decimals retain tagged text. Eligible ordinary numbers may become native cells, with all original types and raw strings in mandatory exact companions. Native workbook arithmetic is finite precision; no Excel-engine exactness or analytical aggregation authority follows.

The adapter is not included in the core checkout. [TESTING.md](TESTING.md) identifies separate integration prerequisites. The previously qualified dependency is RI commit 6b5d349fec18f876c22f5316598a64afac0a8536, tree 86e10f6215faa5002f713e2d70cd0368dcedebff; consumers must authenticate the actual installed dependency and adapter bytes. No R-native RI adapter or universal format/composition contract is claimed.

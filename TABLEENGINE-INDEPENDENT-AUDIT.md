# TableEngine independent product audit

**NOT_PRODUCT_READY_10.** The package has a substantial working core, but independently reproduced scientific data loss and supported workflow failures prevent qualification. Browser qualification remains blocked, not passed.

## Source and scope

- Audited private main: `3352daf21e4acda725705d6ca8faa0309c43c044`
- Audited tree: `7d3a2b290ba17e5423512be214f09424198fffa4`
- Audit branch: `dots/independent-product-audit-20261108`
- Main was verified before work and rechecked before report assembly.
- 424 runtime, package, documentation, test and fixture files were authenticated against GitHub blob hashes. The historical screenshot corpus was not copied. This is an isolated partial source snapshot, not a claimed full Git clone. Git transport credentials were unavailable; authorized GitHub publication adds only audit artifacts atop the exact audited commit.
- Implementation and all other repositories remain unchanged. No main merge is authorized or performed.

## Material findings

4 Critical, 5 High, 3 Medium confirmed findings. Full reproduction, expected/observed behavior, cause and correction are in TABLEENGINE-ISSUE-REGISTER.json.

- **SCI-001 (Critical)**: Datetime admission, values_digest, Save/Open. Both become 2023-11-14T22:13:20; their single-row values_digest strings are identical. Native copied frame retains distinct nanoseconds, but portable columns, rendered payload and persistence lose them.
- **SCI-002 (High)**: Open persisted document validation. All seven malformed variants are accepted. R and Python drop the extra column silently. Duplicate JSON key keeps first values in R and last values in Python. A column with numeric values 1,2 mislabeled logical renders FALSE,FALSE in R and TRUE,TRUE in Python. Short columns render a payload claiming two rows with only one value.
- **SCI-003 (Medium)**: Combined uncertainty presentation and column formatting. With uncertainty alone text is 1.25 (1.10, 1.40). Adding estimate-column digits yields only 1.25 in both languages; uncertainty remains configured but not shown beside the estimate. Lower/upper columns remain available, so this is not data loss.
- **SCI-004 (Critical)**: Governed authoring projection of large integers. Open retains exact decimal strings, but project_authoring returns NA values and the table renders missing values. R emits integer-coercion warnings but returns the corrupted object. Python project_authoring preserves both values.
- **SCI-005 (High)**: Conditional formatting numeric comparisons. Python eq,neq,gt,lte,between mark wrong rows near 2^53 because Int64 comparisons coerce to Float64. R eq(2) fails to mark integer 2 due to strict typeof gating; R reopened wide-integer columns compare decimal strings lexicographically, so gt(2) fails to mark integer 10.
- **TE-AGT-001 (High)**: Discovery example retrieval. example_id table.pin is rejected by get_example with EXAMPLE_UNKNOWN; all 29 catalog chains fail.
- **TE-AGT-002 (Critical)**: R numerical adapter admission. ok:true with x:null; NA and NaN strings also become null. Saved malformed input reopens as null.
- **TE-AGT-003 (Critical)**: R exact integer adapter admission. Positive overflow clamps to 9223372036854775807; -9223372036854775808 becomes null; 30-digit positive input also clamps.
- **TE-AGT-004 (High)**: Python declared column type preservation. All three become character for both null-only and empty columns. R and typed native Polars calls retain declared type.
- **TE-AGT-005 (Medium)**: Nested specification validation. Python ignores false/0/empty-string/empty-list across 13 structured fields. R ignores unknown keys in four nested structures that Python refuses.
- **TE-AGT-006 (Medium)**: Preview truthfulness. Returns 80 x characters plus ellipsis, truncated:false, labeled as admitted values.
- **UI-001 (High)**: Filtered CSV export with combined filters. Simple equality control passes; both compound filters also include excluded Gamma.

## What the evidence actually establishes

- Existing fresh installed R suite: 1,360 assertions, no failures, errors, warnings or skips. Existing fresh installed Python suite: 191 passed, 2 failed because browser tests require a Windows Edge path, no skips. Those two checks were not product-behavior failures. Earlier setup runs and their missing-fixture/dependency errors are retained separately and superseded by these configured runs.
- Independent scientific tests retain expected-contract failures rather than changing tests or implementation to force a pass. Original-byte binary64 witnesses, wide integer cross-language persistence and representative styled lifecycle controls pass. See scientific report for final case counts and limits.
- Real MCP stdio client: 276 recorded calls over 10 tools. Catalog counts and signature names are checked; valid lifecycle tools produce actual files. Discovery-to-example chains and type/refusal classes reveal gaps beyond generated-manifest admission.
- Shared renderer JavaScript function execution confirms compound filter/export divergence. This is not an end-to-end browser download test.
- Thirty fresh plain-package performance trials across five workloads in two languages, plus six Python styled trials. Measurements include construction, render generation, Save/Open, update, CSV, bytes and peak process RSS. They do not measure browser responsiveness.

## Browser and visual limitation

**Zero actual browser interactions and zero new candidate screenshots were completed.** Chromium cannot create required sockets in this execution environment, even after approved escalation. The supported cloud browser does not accept local file URLs and cannot reach the isolated loopback server. No undocumented injection or restriction bypass was used. Runnable workflow tests are supplied but unexecuted; do not count their assertions as coverage.

Thus sorting, filtering, search, column controls, pin/scroll behavior, selection, pagination, hierarchy/group interactions, keyboard accessibility, responsive visual quality, and host-page multi-instance behavior remain independently unqualified. Generated HTML and assets are not proof of these behaviors. UIV is unscored.

## Review of prior qualification

The agent-interface qualification record correctly separates its 29-route matrix, unit/handler coverage, positive in-process lifecycle calls and Edge mount checks. It explicitly states sorting was not clicked and does not award Product-Ready 10. Those claims are not promoted to independent interaction evidence here. Current procedure files distinguish historical source versions and require actual runs. We retained that distinction and did not rerun or rescore the weak-model campaign. Existing unit suites have broad value, but their green ordinary paths do not cover the confirmed boundary/composition cases above.

## Acceptance and next step

Fix scientific preservation and refusal first, then persistence validation and agent chaining, then presentation/export combinations. Run the unchanged independent tests, the full installed suites, and the prepared real-browser workflows on the corrected exact commit. Complete responsive screenshot review and browser performance before a new scorecard. See TABLEENGINE-IMPLEMENTATION-HANDOFF.md.

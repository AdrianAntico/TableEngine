# Independent numerical and lifecycle qualification

Audited source: 3352daf21e4acda725705d6ca8faa0309c43c044. Tests use the fresh installed package, not source imports. No implementation changes were made.

## Results

Python: **14 passed, 14 failed**, 28 parameterized tests. R: **6 passing groups, 11 failing groups**. Four subsequent cross-language checks passed. Failures are retained as correctness expectations, not rewritten to bless current behavior. Findings are in `findings.json`.

- 5,012 deterministic finite binary64 values (including signed zero, subnormals, extremes and random finite bit patterns) preserve every original bit through Python admission, Save/Open and CSV export, and R admission and Save/Open.
- The same 5,012 values pass original-byte comparison through R→Python and Python→R→Python. Int64 minimum/maximum and UInt64 maximum preserve exact decimal values through Python→R→Python.
- Distinct ULP neighbors and positive/negative zero have distinct ordinary-table digests in R and Python.
- Native data.table and NumPy backing-buffer mutation does not alter admitted table values/rendering in the tested cases.
- Styled Update→Save→Open preserves values, formatting, conditional rules, title, footnotes and rendered HTML in representative R/Python cases.
- Python date, UTC microsecond datetime, Unicode/long strings, boolean/missing values, all-null numeric column and explicit nonfinite refusals pass.
- Polars millisecond/microsecond timestamps pass. Nanosecond timestamps silently lose precision: **SCI-001**.
- Ordinary Open lacks full structural validation in both languages: **SCI-002**. Seven classes of malformed persisted documents are admitted; duplicate identities and type contradictions produce divergent R/Python results.
- Explicit estimate-column numeric formatting suppresses configured inline uncertainty in both languages: **SCI-003**. This is a supported-combination presentation failure, not loss of the original lower/upper columns.

- Valid governed wide integers become NA during R project_authoring: **SCI-004**. Python preserves them. R emits warnings but returns the corrupted table.
- Conditional formatting uses incorrect numeric comparisons in tested mixed-storage cases: **SCI-005**. Five of seven Python operators fail near 2^53 with a double threshold. R integer equality against a double threshold misses a matching value; wide integer strings use lexical ordering.

## Reproduction

Set PYTHONPATH to the fresh TableEngine installation followed by dependencies. Run `python -m pytest audit/scientific/test_scientific_independent.py`. The tests intentionally fail on the confirmed findings.

Run `prepare_interop.py` to create deterministic binary64 and integer fixtures. Run the R test with the intended installed TableEngine library. It records each independent check in `r-results.json`; the recorded groups are the outcome, not the process exit code. Run `verify_interop.py` for the final roundtrip assertions and `interop-results.json`; original binary64 bytes are in `interop/binary64.bin`.

This audit ran with Python 3.12 and Polars 2.1.0, PyArrow 26.0.1, R 4.5.0 and the installed Debian R dependencies. Exact parent environment receipt governs if those runtimes differ.

## Limits

These are bounded numerical/persistence checks, not universal type or lifecycle certification. No scientific score of 10 is justified while SCI-001 or SCI-004 remains. R has no native Polars nanosecond datetime type; SCI-001 is verified Python-only. Full R/Python scientific parity outside the explicit checks above is untested here. R integer64 admission was not exercised by this sub-audit; R exact reopening of externally supplied wide integer tokens was exercised. Native enum/category level metadata preservation is not asserted because TableEngine documents a portable character representation rather than full source-library metadata. Arbitrary mutation of internal returned dict/list fields is not counted as an input mutation test. Browser interaction correctness is a separate audit.

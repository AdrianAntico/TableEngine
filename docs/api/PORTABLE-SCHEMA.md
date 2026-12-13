# Portable schema

Package version 2.0.1. These rules are what R and Python must agree on. Semantic equality and byte equality are separate checks.

## Documents

Document schema versions remain `0.1` and `0.2`. `save_document` writes one canonical JSON text and a single trailing newline, and replaces an existing file. `portable_digest` is the SHA-256 of that text without the trailing newline. R and Python return the same hex for the same document. Parsed documents are the portable identity. A supplied integer zero, a missing raw value, and a suppressed raw value stay distinct. Recommendation and proposal receipts are not documents. Presentation stores only the keys the caller supplied. `resolve_style` fills the rest from `table_style` and does not write those defaults back into the document. `layout.supplied` is a JSON array of layout keys the caller passed to `command`, sorted, unique, and drawn from the real layout keys. It is not itself a command argument. A new document stores `[]`. A document with no `layout.supplied` field is valid, and saving it does not add the field. One supplied key is an array, not a string. Document schema versions stay `0.1` and `0.2`.

## Proposals

Proposal schema version is `1`. The binding keys are `document_id`, `base_revision`, `base_fingerprint`, `fingerprint_scope`, and `command`. `fingerprint_scope` is `language`. `base_fingerprint` and `checksum` authorize replay in the language that created the proposal. They are not compared across languages. Commit still refuses a stale revision, a changed base, or a tampered checksum inside that language.

## Recommendations

`field_usage.rows`, `field_usage.columns`, and `field_usage.values` are JSON arrays. A shelf with one field id is a one-element array, not a string. `parent_field` is one string or null. `public_workflow` names the current public functions, including `save_document` and `load_document`.

## What is not inferred

`construction_defaults()` lists the administrative defaults. Aggregation authority, missing-data treatment, rate or ratio method, grain, source owner, units, qualifications, and suppression are never selected by omission.

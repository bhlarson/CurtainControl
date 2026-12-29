**Owner:** Brad Larson

# Specify SdnApi address input formats

Date: 2026-12-29 (UTC)
Request/scope: Define hexadecimal and numeric address inputs for SdnApi. Documentation only; public schemas are unchanged.
Work: Explicit documentation request; [SdnApi functional API](../../../../docs/SdnApiSpec.md#functional-api).
Module(s): SdnApi.
Baseline: Git `a089433` plus existing specification and report edits.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Documentation checks passed; human acceptance pending.

### Final results

- Outcome: Private SdnApi address types accept prefixed hexadecimal strings or bounded integers, without changing the canonical public representation.
- Verification: PowerShell verified the example's numeric equivalence, accepted input rules, and the public-format reference. Scoped whitespace passed. No implementation or schema changes were made or tested.
- Status: One cycle completed (maximum three); documentation ready for review.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi spec](../../../../docs/SdnApiSpec.md#functional-api) | Modified | Specify private address inputs and normalization. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record documentation checks. |

### Key decisions

- Normalize both private input forms before domain validation and encoding. Preserve the public configuration and API schema.
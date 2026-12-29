**Owner:** Brad Larson

# Switch SDN query tests to a live rig

Date: 2026-12-29 (UTC)
Request/scope: Replace the isolated SDN query tests with a live-only read-only test and set the gateway and motor defaults. Other application tests are out of scope.
Work: Explicit request; [gateway integration contract](../../../../docs/SdnApiSpec.md#live-integration-test).
Module(s): SdnApi tests and test instructions.
Baseline: Git `785ede6` plus existing uncommitted SDN work.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Non-live suite passed; live test skipped; human acceptance pending.

### Final results

- Outcome: Replaced the isolated SDN query tests with a live-only, opt-in position/status test for Sunroom SE3 (`0x06796E`), using default `192.168.1.89:2000`. No other tests or application configuration changed.
- Verification: Pytest with strict markers and the live flag unset reported 36 passed and one hardware test skipped. No gateway connection or motor interaction was attempted.
- Status: One cycle completed (maximum three). Live evidence and human acceptance are pending. The unchanged milestone still requires isolated EX02 fault coverage; this live-only test does not satisfy that requirement or replace independent on-wire evidence.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SDN tests](../../../../tests/test_sdn_queries.py) | Modified | Use only an explicitly approved live ser2net session for read-only SDN checks. |
| [Module spec](../../../../docs/SdnApiSpec.md#live-integration-test) | Modified | Document defaults, opt-in, and test limits. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record actual results and outstanding acceptance checks. |

### Key decisions

- Interpret the supplied invalid IPv4 address `1982.168.1.89` as the previously documented `192.168.1.89`. Require an explicit unused controller address rather than assuming one.
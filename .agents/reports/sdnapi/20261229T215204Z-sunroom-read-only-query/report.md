**Owner:** Brad Larson

# Implement Sunroom SE1 read-only SDN path

Date: 2026-12-29 (UTC)
Request/scope: Implement the SdnApi read-only path for motor `0x067944`. Deferred controls, commissioning, and application startup composition are excluded.
Work: Explicit request; see [Milestone 2](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi) and the [SdnApi specification](../../../../docs/SdnApiSpec.md).
Module(s): SdnApi and its injected TCP byte adapter. Retained simulator imports share the SDN support types but the simulator is not activated.
Baseline: Git `a089433` plus prior docs edits; `785ede6` was present at the time the example was added.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Isolated tests passed; live rig not run; human acceptance pending.

### Final results

- Outcome: The retained SdnApi imports and accepts validated hex or integer motor addresses for reads. The TCP adapter and guarded example permit position and status reads for Sunroom SE1 without application startup wiring.
- Verification: Fixed request bytes matched both address forms and rejected reserved inputs. Two dedicated tests passed, including a production SdnApi/TCP loopback exchange for `0x067944` and fragmented position feedback. The CLI rejected missing rig confirmation before connection. The full suite initially lacked Windows IANA timezone data; after installing `tzdata` only in the temporary environment, `python -B -m pytest -q -p no:cacheprovider` passed 38 tests and 8 subtests, with dependency deprecation warnings.
- Status: One cycle completed (maximum three). No live gateway or motor was contacted; H02/EX02 hardware acceptance and the remaining target API are not complete. An approved exclusive rig, verified unused controller source address, and independent reply evidence are required for live verification.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Normalize query addresses, reject reserved addresses and invalid timeouts, and use local support types. |
| [SDN support](../../../../curtain_control_app/sdn_support.py) | Created | Supply clock, error, and structural request types required by the retained modules. |
| [SdnSim](../../../../curtain_control_app/sdn_sim.py) | Modified | Import the shared clock and error without activating the simulator. |
| [TCP adapter](../../../../curtain_control_app/tcp_backend.py) | Created | Provide a bounded raw TCP byte backend. |
| [SDN query tests](../../../../tests/test_sdn_queries.py) | Created | Verify framing and typed replies through an isolated peer. |
| [Read-only example](../../../../examples/sdn_read_only.py) and [SdnApi spec](../../../../docs/SdnApiSpec.md#use) | Created and modified | Provide and document the opt-in real-gateway query path. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record isolated verification separately from live acceptance. |

### Key decisions

- Keep the TCP backend explicitly injected and the initial FastAPI composition unchanged. Do not infer verified hardware support from offline request or reply fixtures.
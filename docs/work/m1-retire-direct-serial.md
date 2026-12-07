# M1-retire-direct-serial - Retire the local driver and document ser2net setup

- **Assignee:** Brad Larson.
- **Parent milestone:** [Milestone 1](../curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client).
- **Scope:** Retire the superseded Python serial transport, example, fixtures, and tests. Replace direct serial configuration with gateway configuration and document Raspberry Pi deployment. Do not implement the TCP backend, activate real hardware, or revise simulator behavior.
- **State:** In review. Implementation and repository checks are complete; no Pi deployment or SI06 result is claimed.
- **Baseline:** Git `af38f5a` plus the pre-existing uncommitted ser2net specification revision. Authorized scope: removal and documentation requested on 2026-12-06.

## PACR results

1. **Retire the local path.** Baseline: 31 initial-system tests passed. Removed the direct driver, its specification and dedicated tests, and `pyserial` from the runtime manifest. Critique: removing the driver alone would leave full-system configuration requiring an OS serial section. Revised it to validate the gateway endpoint and deadlines; 19 configuration tests passed, including simulator mode without a gateway.
2. **Document and verify the replacement setup.** Added the [Raspberry Pi setup](../../README.md#set-up-ser2net-on-raspberry-pi) and linked it from the [gateway specification](../../ModuleSpec/Ser2netSpec.md). Reviewed the packaged syntax against the Debian manual, parsed the example YAML, and checked its endpoint against the application model. The full local suite passed (36 tests; one existing Starlette warning). Neither a listening socket nor this documentation check satisfies SI06. The TCP backend, Pi deployment, and hardware verification remain pending.

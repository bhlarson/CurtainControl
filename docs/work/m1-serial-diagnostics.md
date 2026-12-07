# M1-serial-diagnostics - Integrate and verify web diagnostics

**Scope pending revision:** This planned task was defined against the former local transport. Before starting it, update its dependency and verification plan to the [ser2net gateway contract](../../ModuleSpec/Ser2netSpec.md). The original plan below is not authorization to integrate the superseded driver.

- **Assignee:** Brad Larson.
- **Parent milestone:** [Milestone 1: Serial/RS485 interface and web diagnostics](../curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client).
- **Dependency:** [M1-serial-interface](m1-serial-interface.md) owns standalone transport implementation and verification.
- **Scope:** Integrate the public SerialInterface API into the existing FastAPI service and browser diagnostics for Milestone 1. Deliver integration tests and operator instructions. Keep later modules inactive, leave the Node.js project unchanged, and exclude motor movement and programming writes.
- **Done when:**
  - SI01–SI05, the fake-driver EX01 variant, and the Milestone 1 portion of EX04 pass with isolated fixtures. Verify exact byte handling, diagnostic updates and polling fallback, invalid input with no write, and bounded cleanup. Initial-system regressions still pass.
  - The default suite never opens a physical port. An explicit hardware run rejects missing or invalid rig settings before opening an adapter and cannot fall back to mocks. The runbook identifies prerequisites, commands, and expected evidence for the read-only run.
  - With a separately authorized, configured read-only rig, run SI06, real-driver EX01, and the applicable Milestone 1 EX04/SI05 diagnostic checks. Record the effective settings, genuine returned chunks, browser/API results, and cleanup separately from mock evidence. If no approved rig is available, record those checks as **not run** and leave hardware acceptance pending.
- **State:** Planned follow-on for Brad Larson; not selected. Standalone SI01–SI04, SI06, and EX01 evidence listed above comes from the prerequisite; this task owns SI05 and Milestone 1 EX04 integration evidence.
- **References:** Original transport specification: Git `af38f5a:ModuleSpec/SerialInterfaceSpec.md`. Current requirements: [shared contracts](../contracts/README.md) and [backend selection and rig requirements](../curtain-control-requirements.md#mocked-simulated-and-real-communication-backends). Confirm the implementation baseline and rig approval before execution.

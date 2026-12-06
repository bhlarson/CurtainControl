# Module and shared-interface specification template

Use this structure for new standalone module specifications in `ModuleSpec/`. Link the result from the [program specification](../../curtain_control_spec.md#module-and-specification-index). Existing milestone definitions retain their own section structure.

Record the responsible developer if assigned, and the specification's review status. Link accepted decisions and label unresolved behavior; assignment, approval, and implementation evidence are separate.

## Description

State the module's purpose, required observable behavior, and exclusions. Link its owning milestone and the [assignment register](../../HUMANS.md#module-assignments). Give module-specific requirements stable IDs and concrete acceptance outcomes; link shared requirements rather than duplicating them.

## Interface

Describe public operations, inputs, outputs, defaults, units, error conditions, lifecycle, and side effects. Link canonical data models and [shared contracts](../contracts/README.md). Mark unresolved interface decisions explicitly.

For a standalone shared contract, identify its producer and consumers and describe what each side promises. Link the contract from both owning specifications and the shared-contract register. Keep module-private design in the module specification. Follow the [cross-boundary review rules](../../AGENTS.md#cross-boundary-changes).

## Use

Show the shortest executable example covering initialization, ordinary use, expected results, and cleanup. Add a meaningful error example. State prerequisites, including packages, local interfaces, and any operating-system or hardware requirements.

Link each example to its automated acceptance case and give the check command when available. Derive the expected result from the requirement, not the current implementation. Distinguish mock, simulator, real-driver, and hardware evidence. Mark examples without execution evidence as unverified.

## Design

Explain the major components, interactions, and consequential implementation choices. Keep design separate from required observable behavior and link verification reports rather than copying them.

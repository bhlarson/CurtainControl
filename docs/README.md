# CurtainControl documentation

Start with the [program specification](../curtain_control_spec.md) for scope, module boundaries, and cross-module acceptance. Follow the [detailed requirements](curtain-control-requirements.md) for normative behavior, stable IDs, and milestone checks.

## Product and operations

- [Run and verify the initial system](initial-system.md): implemented behavior, local setup, and configuration API.
- [Module specifications](../curtain_control_spec.md#module-and-specification-index): the standalone [ser2net gateway specification](Ser2netSpec.md), [SdnApi service specification](SdnApiSpec.md), and milestone contracts, including the retained SdnSim simulation.
- [Shared contracts](contracts/README.md), [architecture](curtain-control-requirements.md#application-integration), and [data models](curtain-control-requirements.md#pydantic-data-models).
- [Credentials and secrets](secrets.md), [deployment requirements](curtain-control-requirements.md#program-environment), and [open issues](curtain-control-requirements.md#open-issues).

## Development and collaboration

- [Milestones and tasks index](milestones.md) and [development rules and task template](development.md).
- [Repository file structure](file_structure.md) and [module and shared-interface specification template](templates/module_template.md).
- [Agent working instructions](../AGENTS.md) and [human assignments and defaults](../HUMANS.md).

The [creator interview](curtain-control-requirements.md#creator-interview) is background. The [initial implementation report](../curtain_control_implementation.md) records historical verification, not additional requirements or numbered-milestone acceptance.

# Repository file structure

This is the reference for file placement. Organize by purpose, not by author. Keep one authoritative home for each requirement and link to it elsewhere.

| Location | Purpose |
| --- | --- |
| Repository root | `curtain_control.py` launcher, program specification, agent and human working documents, dependency manifests, and nonsecret configuration examples. |
| `curtain_control_app/` | Python application support modules. The package does not load later-milestone modules on import. |
| `scripts/` | Developer utilities, including the program-flow graph tool; not runtime entry points. |
| `ModuleSpec/` | Standalone module specifications. Use the [module template](templates/module_template.md). Where no standalone spec exists, use the owning milestone contract. |
| `docs/` | Detailed product requirements, architecture references, operating guides, and development conventions. Start at the [documentation index](README.md). Prefer one Markdown file per guide; use a subdirectory when a guide needs companion documents or assets. |
| `docs/contracts/` | Shared interface index and standalone cross-module contracts when an owning specification is not the right home. |
| `docs/templates/` | Reusable documentation templates, not product requirements. |
| `docs/work/` | Standalone work definitions only when not kept in the owning specification. Create this directory only when needed and link definitions from the [milestones index](milestones.md). |
| `docs/archive/` | Superseded documentation if it is moved here later. Mark archived material as historical and preserve links to prior approvals and evidence. |
| `static/` | Bundled browser HTML, CSS, and JavaScript. |
| `tests/` and `examples/` | Executable checks, test fixtures, and independently runnable examples. Use isolated nonsecret data. |
| `schema/` | Existing machine-readable schema artifacts. Validated Python application models remain in the owning module; do not create competing definitions. |
| `Documents/` and existing Node.js files | Protocol references and legacy compatibility/deployment material. Legacy paths do not determine the Python application's layout. |

Use the same module name across specifications, schemas, tests, and examples. Create directories only when they have content. Keep implementation reports and supporting evidence separate from authored requirements. The [initial implementation report](../curtain_control_implementation.md) stays at its historical path, and the creator interview stays linked from the [documentation index](README.md). Populated settings, credentials, runtime logs/state, and private captures are not source artifacts.

The [program structure](curtain-control-requirements.md#program-structure) defines runtime responsibilities. Placement guidance does not authorize moving existing files or changing runtime composition. When a move is approved, update indexes and incoming links together.

## Python layout

Keep the root entry point and package support modules as defined in the [initial system definition](curtain-control-requirements.md#initial-system-definition). Moving a retained module does not activate it or establish milestone acceptance.

| Python files | Placement and role |
| --- | --- |
| [curtain_control.py](../curtain_control.py) and [config.py](../curtain_control_app/config.py) | Keep the launcher and launch paths at the root; load configuration through the package. |
| [serial_interface.py](../curtain_control_app/serial_interface.py) | Retained Milestone 1 transport module. |
| [sdn_api.py](../curtain_control_app/sdn_api.py), [controller.py](../curtain_control_app/controller.py), and [sdn_sim.py](../curtain_control_app/sdn_sim.py) | Retained Milestone 2, 3, and 4 support modules, respectively; not loaded by the initial system. |
| [curtains_schema.py](../curtain_control_app/curtains_schema.py), [schema/](../schema/), and [program_flow_graph.py](../scripts/program_flow_graph.py) | Retained schema definitions and developer tooling, separate from initial startup. |
| [tests/](../tests/) and [examples/](../examples/) | Keep existing paths. Update imports, launch checks, and public examples together if a later task changes a Python interface or path. |

Keep Python behavior in the detailed requirements and owning module specifications. Keep setup in the [initial system guide](initial-system.md) and completed verification in the historical report.

## Legacy Node.js paths to retain

- Keep [server.js](../server.js), [CurtainControl.js](../CurtainControl.js), [sdn-protocol.js](../sdn-protocol.js), [package.json](../package.json), and the Visual Studio [project](../CurtainControl.njsproj) and [solution](../CurtainControl.sln) in place. This preserves legacy startup paths and the compatibility references used by the Python spec.
- Leave the legacy setup section in [README.md](../README.md), the [root service file](../nodecurtain.service), the [reference service file](../Documents/nodecurtain.service), and [sync.sh](../sync.sh) in place. Keep the protocol references in [Documents/](../Documents/): both the legacy project and the Python protocol requirements refer to them.

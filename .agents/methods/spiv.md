**Owner:** Radek Jancik

# Specification-driven development: working rules

This is the canonical shared SDD procedure, including SPIV (Specify-Plan-Implement-Validate), for specifying, planning, implementing, or validating Navigation. It adapts the [SDD guide](../spec-driven-development.pdf), particularly its specification spectrum and cautions about excessive detail, drift, and false confidence. The [development-work specification](../../docs/development.md) owns milestone/task assignment, lifecycle, and review; sequencing belongs in the relevant approved work definition.

## Development approach

- Use **spec-anchored development**: write intended behavior before implementation and maintain specifications, contracts, code, and validation together throughout the project.
- Treat accepted specifications as authoritative. Implementation must satisfy them; implementation convenience does not determine requirements.
- Separate **what** the framework must do from **how** it will be built. Keep functional requirements and acceptance criteria independent of incidental implementation choices.
- Use enough detail to remove meaningful ambiguity. Avoid specifications that duplicate code as pseudo-code, unnecessary documents, or tools adopted solely because the guide mentions them.
- Do not assume spec-as-source development, complete code regeneration, or mandatory adoption of an SDD toolkit. Use generation only where its contract and validation are understood.
- Challenge unclear or inconsistent requirements constructively. Passing tests cannot prove that the specification describes the right product.

## Optional build methods

PACR (Plan, Act, Critique, Revise) is one optional method within the Specify-Plan-Implement-Validate workflow, not a replacement for it. Select the method using [AGENTS.md](../../AGENTS.md#selection-and-scope) and the Git-resolved [user defaults](../../HUMANS.md#user-defaults). Read and follow the [PACR guide](pacr.md) for its loop, budget, rubric, and reporting. Each SPIV/PACR iteration is limited to one assigned, authorized work item. Neither method changes permitted work. Zero code-generation iterations is valid for specification, review, manual work, or validation; PACR review cycles need not generate code.

## Research POC proportionality

This application is primarily a developer research/demo POC. Specify the behavior and shared data needed to run experiments; do not turn contracts into production service specifications. A short purpose, inputs/outputs, essential validation/privacy rules and example are normally enough.

Use one backend/worker and ordinary database transactions. Do not require generic idempotency/replay frameworks, distributed leases/fencing, profile registries, review version protocols, compatibility negotiation or large operational matrices without a concrete current need. Step-repeat handling, hidden GT, saved research evidence and meaningful scoring checks remain essential.

Keep SDD lightweight: agree intent, draft the smallest useful interface, implement within the approved milestone/task scope and check representative flows. Use proportionate tasks for small enhancements, not a mandatory repeat of the initial framework roadmap. Human review and affected-developer coordination still apply. These POC-specific rules take precedence over broader process suggestions below.

## Document ownership

| Artifact | Owns |
| --- | --- |
| [Program specification](../../navigation_spec.md) | Scope, terminology, end-to-end workflow, and unresolved decisions. |
| [Module guides](../../docs/README.md) | Detailed behavior/contracts in Interface, examples/checks in Use, and implementation choices in Design. Draft content is not an accepted decision. |
| Machine-readable API contract | Wire schemas, operation definitions, request/response examples, validation, and errors. |
| [Owning milestone/task specification](../../HUMANS.md#active-milestonetask) | Work sequence, scope, deliverables, status, checks, and links to approvals. |
| Linked task decisions or Git review | Questions, user answers, approvals, alternatives, rationale, and history; existing historical decision records remain valid. |

Follow the [file structure](../../docs/file_structure.md) and [documentation rules](../../AGENTS.md#documentation-rules). The overall [program specification](../../navigation_spec.md) defines scope; archived specifications are historical. Surface unresolved conflicts rather than silently selecting a baseline.

## Parallel collaboration

Multiple developers, including Radek Jancik and Brad Larson, may each be supported by multiple agents for specification, design, implementation, and validation within authorized tasks. Follow the [collaboration and change-path rules](../../AGENTS.md#multi-developer-and-multi-agent-collaboration) for module assignments, agent coordination, direct commits, and cross-boundary pull requests. Agents do not grant human approvals. Document ownership does not automatically assign ownership of the corresponding software component.

### Ownership and review

- Put **Owner** before the title of every Markdown document. The owner is accountable for its meaning and material revisions; contributors may propose edits. Identify a separate maintainer where useful. Ownership alone does not mean the owner has already accepted a draft.
- New shared-contract/spec owners must be assigned explicitly, not inferred from who generated a file.
- Assign one accountable developer per component, shared contract, and database-migration area before dividing implementation tasks. Record module scopes, developer-agent assignments, and shared responsibility canonically in [HUMANS.md](../../HUMANS.md#module-assignments); keep task definitions in their owning specifications and execution tracking in linked plans, issues, or reports. Record producer/consumer developers and reviewers for each shared interface in the [shared-contract register](../../docs/contracts/README.md). Resolve overlapping or pending assignments before affected implementation.

### Contracts before parallel implementation

- Agree the smallest usable producer/consumer contract before developers independently implement opposite sides. Define inputs/outputs, units/conventions, examples, relevant errors and observable effects; formal version policies are not required for this POC.
- In this framework, app/provider work needs an agreed Python-class method/data contract before independent implementation. Provider methods are local Python calls, not an application-facing HTTP service. Future SEM support can remain deferred if the class boundary supports the current work. Do not let each developer independently guess coordinate order, zoom meaning, dimensions, image format, or errors.
- Keep one canonical definition per interface and link it from both components. Split specs by responsibility only when useful; do not copy wire schemas into every component document. Track draft versus accepted status and the exact contract baseline used by each task.
- Use shared examples, fixtures, and mocks based on the accepted contract to unblock consumers while producers are being built. A mock is not proof that the real provider conforms; verify producer, consumer, and integration behavior separately.

### Coordinate changes and integration

- Work against a shared accepted specification baseline. Verified changes confined to one assigned module that preserve external contracts and behavior relied on by other modules may be committed directly with the responsible developer's authorization; a pull request is not required by these rules. Coordinate concurrent agents and preserve others' work.
- For changes crossing module assignments, shared-contract changes, or functionality affecting another developer's module, identify affected requirements, producer/consumer developers, persisted data/migrations, fixtures, and checks. Coordinate before dependent implementation, then supply a branch and pull request targeting `main` with contract/documentation updates and producer, consumer, and cross-module verification evidence. Obtain approval from every affected developer and pass required checks before merging; material changes require renewed affected-developer approval. Agree a compatible transition or coordinated breaking change; an unmerged proposal is not a new accepted baseline.
- Define each implementation task's owner, dependencies, requirement/scenario identifiers, consumed/produced contract baseline, acceptance checks, and integration point. Do not duplicate this task tracking in several documents.
- Integrate frequently and run contract checks plus representative cross-component scenarios. A component is not finished solely because its local tests pass; its interfaces must work with its consumers. Specify who owns end-to-end integration and shared database migrations.
- Keep review/validation independent where practical: an affected developer reviews a contract, the document owner reviews intent, and executable checks assess conformance. The agent must not record its own proposal as human approval.
- Before milestone acceptance, check that all participating components use compatible contracts, required integration checks pass, and specifications/implementation remain aligned. Outstanding work and deliberately deferred integrations must be explicit.

## Before starting a milestone/task

Resolve current work through [HUMANS.md](../../HUMANS.md#active-milestonetask), review the accepted baseline and open decisions, and follow the [work template and lifecycle](../../docs/development.md). A small task needs only a concise definition; an explicitly authorized request need not be approved again. Preserve design-only, skeleton-only, and other work restrictions.

## Specify behavior

- Use the agreed domain vocabulary. Give requirements stable identifiers and distinguish accepted requirements, proposals, and deferred items.
- Describe actors, inputs, preconditions, observable outcomes, invariants, failure behavior, and relevant operational constraints. Make clear what success means.
- Include normal scenarios and meaningful boundaries/errors: invalid inputs, retries, state transitions, concurrent operations, and failures where applicable.
- Express acceptance through Given/When/Then scenarios or concrete input/output examples. Include expected persisted effects and forbidden disclosures where relevant.
- Ask focused questions when multiple interpretations would materially affect behavior or contracts. Record answers; do not promote guesses into requirements. Continue independent work that does not depend on the answer.
- Review behavior with the user before fixing the technical design. Add detail where needed for verification, without forcing an implementation algorithm unnecessarily.

## Specification formats and diagrams

Use the following conventions for new detailed specifications. Keep behavior, wire contracts, and technical design in their owning artifacts; diagrams explain them but do not replace precise rules.

| Artifact | Format | Required clarity |
| --- | --- | --- |
| Behavioral specification | Stable requirement identifiers with Given/When/Then scenarios or concrete input/output examples | Actors, preconditions, observable outcomes, error/boundary cases, persisted effects, and acceptance criteria |
| Run lifecycle | Mermaid state diagram plus transition rules | Allowed transitions, initiating actions, guards, rejected transitions, and relevant completion/interruption behavior |
| Interaction flows | Mermaid sequence diagrams | Callers, requests/responses, ownership, persistence, and relevant error/retry paths |
| Domain/persistence model | Mermaid entity-relationship diagram plus field definitions | Entity identity, relationships/cardinality, field meaning, invariants, privacy, and persisted ownership |
| HTTP contracts | Canonical OpenAPI schemas with request/response examples and error definitions | Exact wire structure, required/optional/null behavior, types, units, validation, operation semantics, and compatibility |
| Internal/data contracts | Typed schema definitions with explicit invariants and examples | Exchanged data or operations, caller/producer obligations, validation/failures, and persisted effects; no HTTP requirement |

- Start with the existing component diagram. Add a run state diagram, new-run and submit-step sequence diagrams, and an ER diagram where they resolve design questions. Do not create duplicate diagrams for the same purpose or require elaborate UML for every component.
- Put behavior scenarios in the behavioral specification; place implementation-oriented sequences/data diagrams in the architecture and link the relevant contracts. Preserve one authoritative schema per shared interface.
- Use the [module template](../../docs/templates/module_template.md) for module guides and shared interfaces. For a shared contract, describe the boundary's purpose/users, data, essential rules, examples/checks, and remaining questions; link broader usage and design from the module guide. Link schemas/requirements instead of repeating them; omit irrelevant sections.
- Give scenarios stable identifiers and link them to requirements and planned checks. A diagram arrow labelled "evaluate" or "store" does not specify retry, concurrency, partial-failure, or acceptance behavior; describe these explicitly where relevant.
- Field definitions must state units/conventions, constraints, defaults, and what omission or null means. Define result/error meanings rather than relying only on their type names.
- Keep diagrams, schemas, and prose consistent. Validate machine-readable schemas and examples where possible; review each important scenario through the diagrams. Text/diagram disagreements require resolution, not a silent choice by the implementer.
- These are specification conventions, not accepted lifecycle states, database schemas, endpoint payloads, or technology selections. Actual contracts require their owners' and consumers' review under the milestone plan.

## Plan the implementation

- Derive architecture and contracts from the accepted behavior. Explain how component boundaries, data ownership, and technology choices satisfy requirements.
- Resolve public interfaces, persisted data, compatibility/versioning, validation, error handling, and consistency requirements before relying on them in the skeleton.
- Compare meaningful alternatives and record the reason for material choices. Do not choose frameworks or databases before understanding the constraints they must satisfy.
- Split implementation into small reviewable tasks with clear inputs, dependencies, expected outputs, relevant requirement/scenario identifiers, and planned verification.
- Prefer increments that demonstrate an observable behavior or integration. Do not impose a module implementation order unless justified by dependencies and agreed in the plan.
- Keep a compact mapping from requirement to scenario, contract, implementation task, and validation evidence. Maintain it in the owning spec or plan rather than creating duplicate tracking documents.
- Use diagrams and examples where they clarify responsibilities, lifecycle, data flow, or tradeoffs. Avoid decorative or redundant diagrams.

## Implement within the approved milestone/task

- Implement against accepted specifications and contracts, not against memory of the discussion or unstated assumptions.
- Derive meaningful verification tests from agreed scenarios before or alongside each implementation increment. Preserve their expected outcomes independently of implementation details.
- Keep the typed skeleton aligned with approved contracts. Explicitly mark unimplemented behavior; structural/stub checks do not demonstrate functional acceptance.
- Review each increment against its requirements and architectural constraints. Keep unrelated scope changes out of the task.
- Keep specifications, contracts, and tests synchronized with authorized changes. Include automated conformance checks in the project's validation workflow and CI when available.

## Validate and handle discrepancies

- Check observable behavior against the accepted scenarios, including persisted effects, errors, privacy boundaries, and relevant parallel/retry behavior.
- Use unit, contract, integration, acceptance, or property-based checks where they provide meaningful evidence. Do not create tests that merely restate code or require one test per function regardless of value.
- Review requirements independently of the implementation. Use controlled examples/fixtures and expected results where possible; tests generated from the same mistaken assumption are not independent evidence.
- Record what was checked, outcomes, requirement coverage, and material limitations. Distinguish unverified, intentionally deferred, and failed behavior.
- If implementation violates a valid specification, fix implementation. If the specification is wrong or incomplete, discuss the intended correction and update the authoritative artifacts and dependent checks before continuing affected work. Never weaken a requirement or expected result simply to obtain a passing test.

## Change control

When behavior changes, identify affected requirements, scenarios, contracts, architecture, code, and stored-data compatibility. Update the owning specification before or together with implementation, following the user's authorization and document-editing rules. Record material choices and propagate changes to dependent artifacts. A design or code refactor that preserves accepted behavior should not invent a new requirement.

## Before completing a milestone/task

1. Compare deliverables with the approved work record and completion criteria; identify missing work, drift, or unresolved assumptions.
2. Run checks appropriate to the milestone. Specification/design milestones use scenario walkthroughs, consistency reviews, and schema validation where applicable; implementation milestones also require executable behavioral evidence.
3. Review whether the specifications still represent the intended use case, rather than relying only on passing checks.
4. Refactor/polish documents or code: remove duplication and obsolete statements, fix links, and leave concise current specifications with history in the decision record.
5. Report deliverables, validation, limitations, and open items with an agreed resolution plan. Follow [Git-linked human acceptance](../../docs/development.md#lifecycle-and-review) before marking the milestone/task accepted.

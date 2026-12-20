# Behavior Specification: <unit-name>

## Purpose

<One concise paragraph describing the observable external responsibility of this unit. Do NOT describe internal modules, frameworks, or algorithms.>

## Out of Scope

- `OOS-001`: <Explicitly state a behavior, integration, or capability this unit MUST NOT implement.>

## Requirements

### Requirement: REQ-CORE-001 <Short atomic behavior title>

WHEN <observable trigger>, the <unit-name> SHALL <single observable response matching Inbound contract>.

#### Scenario: <Happy-path concrete scenario>
- **GIVEN** <initial observable state>
- **WHEN** <concrete input or action>
- **THEN** <concrete verifiable outcome>

#### Scenario: <Boundary or error scenario>
- **GIVEN** <initial observable state>
- **WHEN** <invalid, empty, or boundary input>
- **THEN** <exact declared error response / exit code and zero unintended side effects>

### Requirement: REQ-CORE-002 <Error or unwanted behavior title>

IF <unwanted condition>, THEN the <unit-name> SHALL <exact error response and state preservation guarantee>.

#### Scenario: <Failure handling scenario>
- **GIVEN** <precondition>
- **WHEN** <triggering failure condition>
- **THEN** <declared error contract is returned>
- **AND** <observable state remains unchanged>

## Invariants

### Invariant: INV-CORE-001 <Universal property title>
- **Category:** `idempotency` <!-- One of: format, boundary, idempotency, integrity, ordering, security, determinism -->
- **Verification:** `pbt` <!-- One of: pbt, contract, formal -->

The <unit-name> SHALL <universal invariant that holds across all valid inputs and states>.

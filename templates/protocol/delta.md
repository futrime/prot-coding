# Delta Proposal: <change-id>

## Summary

<One or two sentences explaining why the external contract of this unit must change.>

## Compatibility

- **Level:** `additive` <!-- One of: non-breaking | additive | breaking -->
- **Migration:** <None required, OR exact caller migration instructions if breaking.>

## Inbound Contract Diff

- <Describe exact changes to Inbound files in `protocol/` (e.g., new endpoint in `protocol/openapi.yaml`, new flag in `protocol/<cmd>.1.scd`), or `None`.>

## Outbound Effects Diff

- <Describe exact additions/removals to `protocol/effects.yaml`, or `None`.>

## ADDED Requirements

### Requirement: REQ-CORE-003 <New behavior title>

WHEN <observable trigger>, the <unit-name> SHALL <single observable response>.

#### Scenario: <Concrete scenario>
- **GIVEN** <precondition>
- **WHEN** <trigger>
- **THEN** <expected outcome>

## MODIFIED Requirements

<!-- Include the FULL updated requirement and all of its scenarios. Remove this section if unused. -->

## REMOVED Requirements

<!-- List removed requirements with Reason and Migration. Remove this section if unused. -->
<!--
### Requirement: REQ-CORE-001 <Removed behavior title>
- **Reason:** <Why this requirement is being retired>
- **Migration:** <Replacement behavior or caller guidance>
-->

## RENAMED Requirements

<!-- Use FROM/TO pairs for title-only renames. Remove this section if unused. -->
<!--
- **FROM:** `REQ-CORE-001` <Old Title>
- **TO:** `REQ-CORE-001` <New Title>
-->

## ADDED Invariants

<!-- Optional. Follow the same Invariant format as protocol/behavior.md. Remove if unused. -->

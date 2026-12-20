# Behavior Specification: envlint

## Purpose

Validate one or more `.env` files (or standard input via `-`) for syntax validity, duplicate keys, and optional schema compliance, emitting diagnostics to standard output and operational errors to standard error without mutating input files or executing shell substitutions.

## Out of Scope

- `OOS-001`: Modifying, formatting, or auto-fixing `.env` files in place.
- `OOS-002`: Evaluating shell expressions, command substitutions (`$(...)`), or variable expansion from the host environment.
- `OOS-003`: Loading `.envlint.schema` implicitly when `--schema` is not passed.

## Requirements

### Requirement: REQ-CLI-001 Default input file validation

WHEN invoked with no `FILE` operands, the envlint CLI SHALL validate `./.env` and emit diagnostics to `stdout` in `text` format.

#### Scenario: Valid default `.env` file
- **GIVEN** `./.env` exists and contains valid unique `KEY=VALUE` entries
- **WHEN** `envlint` is executed with no arguments
- **THEN** `envlint` exits with status `0` and writes zero error diagnostics to `stderr`

#### Scenario: Missing default `.env` file
- **GIVEN** `./.env` does not exist in the current working directory
- **WHEN** `envlint` is executed with no arguments
- **THEN** `envlint` writes an operational error message to `stderr` and exits with status `2`

### Requirement: REQ-CLI-002 Standard input validation

WHEN `-` is passed as a `FILE` operand, the envlint CLI SHALL read and validate dotenv content from `stdin`.

#### Scenario: Valid dotenv stream on stdin
- **GIVEN** `stdin` contains `APP_ENV=prod\nPORT=8080\n`
- **WHEN** `envlint -` is executed
- **THEN** `envlint` exits with status `0`

#### Scenario: Syntax error on stdin
- **GIVEN** `stdin` contains a malformed line without `=`
- **WHEN** `envlint --format json -` is executed
- **THEN** `envlint` writes valid JSON diagnostics to `stdout` and exits with status `1`

### Requirement: REQ-CLI-003 Duplicate key detection

IF a validated input defines the same key more than once, THEN the envlint CLI SHALL report a duplicate-key diagnostic and exit with status `1`.

#### Scenario: Duplicate key in a single file
- **GIVEN** `.env.local` defines `API_KEY=first` and later `API_KEY=second`
- **WHEN** `envlint .env.local` is executed
- **THEN** `envlint` reports the duplicate `API_KEY` on `stdout` and exits with status `1`

### Requirement: REQ-CLI-004 Strict warning promotion

WHERE `--strict` is supplied, the envlint CLI SHALL treat warnings such as empty values or unsorted keys as validation errors resulting in exit status `1`.

#### Scenario: Empty value under strict mode
- **GIVEN** `.env.example` contains `EMPTY_KEY=`
- **WHEN** `envlint --strict .env.example` is executed
- **THEN** `envlint` reports the warning as an error and exits with status `1`

#### Scenario: Empty value without strict mode
- **GIVEN** `.env.example` contains `EMPTY_KEY=` and no syntax errors
- **WHEN** `envlint .env.example` is executed
- **THEN** `envlint` exits with status `0`

### Requirement: REQ-CLI-005 Quiet output suppression

WHERE `--quiet` is supplied, the envlint CLI SHALL suppress all `stdout` output and communicate validation outcomes solely via exit status.

#### Scenario: Validation error with quiet flag
- **GIVEN** `.env.bad` contains a syntax error
- **WHEN** `envlint --quiet .env.bad` is executed
- **THEN** `stdout` is empty (0 bytes) and `envlint` exits with status `1`

### Requirement: REQ-CLI-006 Color suppression via NO_COLOR

WHERE the `NO_COLOR` environment variable is set to any non-empty value, the envlint CLI SHALL omit ANSI escape sequences from `text` output.

#### Scenario: Text output with NO_COLOR set
- **GIVEN** `NO_COLOR=1` and `.env.bad` contains a syntax error
- **WHEN** `envlint --format text .env.bad` is executed
- **THEN** `stdout` contains zero ANSI escape bytes (`\x1b[`)

### Requirement: REQ-CLI-007 Invocation error handling

IF an unknown flag, invalid `--format` value, unreadable input file, or malformed schema file is supplied, THEN the envlint CLI SHALL write an error diagnostic to `stderr` and exit with status `2`.

#### Scenario: Unknown CLI flag
- **GIVEN** any working directory
- **WHEN** `envlint --unknown-flag` is executed
- **THEN** `envlint` writes an invocation error to `stderr` and exits with status `2`

## Invariants

### Invariant: INV-CLI-001 Read-only filesystem safety
- **Category:** `integrity`
- **Verification:** `pbt`

The envlint CLI SHALL never modify, create, or delete any file on the filesystem regardless of input contents or CLI flags.

### Invariant: INV-CLI-002 Deterministic output
- **Category:** `determinism`
- **Verification:** `pbt`

The envlint CLI SHALL produce byte-identical `stdout`, `stderr`, and exit status across repeated runs on identical inputs, flags, and `NO_COLOR` state.

### Invariant: INV-CLI-003 No shell evaluation
- **Category:** `security`
- **Verification:** `pbt`

The envlint CLI SHALL treat all values containing shell metacharacters as literal data without spawning subprocesses.

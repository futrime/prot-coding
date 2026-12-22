# Protocol Coding

> **AI Agents:** To configure Protocol Coding in your working repository, read and execute [`BOOTSTRAP.md`](BOOTSTRAP.md).

**Protocol Coding** is a **strict black-box Spec Coding** methodology with an ultra-minimal footprint: installing it into a target repository adds only **one canonical self-contained skill directory** (`.agents/skills/protocol-coding/`, with relative symlinks for `.claude/skills/` and `.cursor/skills/`) and **one trigger line in `AGENTS.md`** (plus `@AGENTS.md` in `CLAUDE.md` for Claude Code), governing your project strictly through `protocol/`.

Mainstream Spec-Driven Development (SDD) tools (Spec Kit, OpenSpec, Kiro, BMAD) proved that specs must anchor AI coding—yet prose specs still suffer from interface drift, leaked internal architecture (`design.md`/`plan.md`), unbounded side effects, and prompt-only enforcement.

Protocol Coding fuses the best of industry SDD standards (**EARS**, **RFC 2119**, **BDD `GIVEN/WHEN/THEN`**, **OpenSpec Deltas**, **PBT invariants**, **ISO 29148 traceability**) with a strict black-box boundary under `protocol/`—governing **only three orthogonal planes**:

1. **Inbound Shape (`protocol/*`):** Industry-standard, machine-validatable interface specifications (POSIX `man`, OpenAPI, AsyncAPI, OpenRPC, Protobuf, GraphQL SDL, native SDK stubs, external schemas).
2. **Behavioral Contract (`protocol/behavior.md`):** Strict, machine-lintable EARS requirements (`REQ-*`), `GIVEN/WHEN/THEN` scenarios, universal invariants (`INV-*` bound to PBT/contract checks), and explicit `Out of Scope` (`OOS-*`) boundaries.
3. **Outbound Effects (`protocol/effects.yaml`):** A JSON-Schema-validated, default-deny manifest explicitly whitelisting every external side effect the unit is allowed to perform.

Everything outside `protocol/` remains a **100% unconstrained black-box interior**—zero `design.md`, zero internal class diagrams, zero refactoring lock-in.

---

## Why Protocol Coding vs. Conventional Spec Coding?

| Dimension | Ad-Hoc Spec Coding | Mainstream SDD (Spec Kit / Kiro / OpenSpec) | Protocol Coding (`protocol/`) |
| :--- | :--- | :--- | :--- |
| **Interface Contract** | Free-form Markdown prose | Usually Markdown descriptions | Mandatory industry standards (OpenAPI, man, Protobuf, WIT…) |
| **Behavioral Semantics** | Ambiguous prose | EARS / BDD scenarios | Strict machine-linted EARS + RFC 2119 + `GIVEN/WHEN/THEN` + Invariants + `Out of Scope` |
| **Internal Coupling** | Leaks classes & files | Often adds `design.md` / `plan.md` | **Strict black-box interior**; 100% unconstrained architecture & refactoring |
| **Side Effects** | Implicit & unbounded | Unspecified | **Default-deny whitelist** in `protocol/effects.yaml` + JSON Schema |
| **Change Governance** | Ad-hoc edits | Delta specs (OpenSpec) | Approved `delta.md` (`ADDED`/`MODIFIED`/`REMOVED`/`RENAMED` + Compatibility) |
| **Enforcement** | Subjective review | Mix of prompts & linters | **5-Gate Execution** + bundled `protocol_validate.py` + Failing-Test-First + 100% `REQ`/`INV` traceability |
| **Target Repo Footprint** | Scattered docs | CLI + multiple config/workflow dirs | **1 self-contained skill dir + 1 line in `AGENTS.md`** + your `protocol/` |

---

## The Strict Black-Box Architecture

```text
               Inbound Shape (Standard Specs)
        CLI / HTTP / RPC / Events / SDK / Schemas
                          +
         Behavioral Contract (protocol/behavior.md)
      EARS + GIVEN/WHEN/THEN + Invariants + Out of Scope
                          │
                          ▼
               ┌─────────────────────┐
               │  Black-Box Interior │  ← 100% unconstrained
               │  (src/, tests/...)  │    architecture & refactoring
               └─────────────────────┘
                          │
                          ▼
              Outbound (protocol/effects.yaml)
        FS / Network / Env / Subprocess / System / Obs
```

### 1. Inbound Shape — Standard Interface Protocols (`protocol/*`)

Every public surface **MUST** use the mainstream industry standard for its category—never ad-hoc prose:

| Surface | Mandatory Standard | Canonical Path in `protocol/` |
| :--- | :--- | :--- |
| **CLI** | POSIX `man` page (`roff`/`mdoc` or `scdoc`) | `protocol/<cmd>.1` (or `.1.scd`) |
| **HTTP / REST API** | OpenAPI 3.1+ | `protocol/openapi.yaml` |
| **Event / Stream / Pub-Sub** | AsyncAPI 3.0+ | `protocol/asyncapi.yaml` |
| **JSON-RPC** | OpenRPC 1.3+ | `protocol/openrpc.yaml` (or `.json`) |
| **gRPC / Binary RPC** | Protocol Buffers (`proto3`) | `protocol/*.proto` |
| **GraphQL** | GraphQL SDL | `protocol/schema.graphql` |
| **SDK / Library** | Language-native stubs + doc comments (`.d.ts`, `.pyi`, `.h`, `.wit`, traits/interfaces) | `protocol/sdk/<name>.<ext>` |
| **External Persistent Data** | JSON Schema / SQL DDL / Protobuf (only if externally read or persisted across versions) | `protocol/schemas/*` |

### 2. Behavioral Contract (`protocol/behavior.md`)

Interface schemas define *shape*, not *semantics*. `protocol/behavior.md` defines observable behavior without leaking internals:

- **`## Purpose`** & **`## Out of Scope` (`OOS-NNN`)**: Explicit responsibility and negative boundaries.
- **`## Requirements` (`REQ-<DOMAIN>-<NNN>`)**: Atomic (≤ 500 chars) **EARS** statements (`The ...`, `WHEN ...`, `WHILE ...`, `IF ... THEN ...`, `WHERE ...`) with RFC 2119 hard keywords (`SHALL`/`MUST`), zero vague words (`gracefully`, `properly`, `fast`, `etc.`, `TBD`), and mandatory `#### Scenario:` **GIVEN / WHEN / THEN** acceptance cases.
- **`## Invariants` (`INV-<DOMAIN>-<NNN>`)**: Universal properties tagged with category (`format`, `boundary`, `idempotency`, `integrity`, `ordering`, `security`, `determinism`) and verification mode (`pbt`, `contract`, `formal`).

### 3. Outbound Effects (`protocol/effects.yaml` — Default-Deny)

All external interactions are **forbidden by default** and validated against the bundled [`skills/protocol-coding/schemas/effects.schema.json`](skills/protocol-coding/schemas/effects.schema.json) across six surfaces:

- **Filesystem:** `read`, `write`, `create`, `delete`, `tmpdir`
- **Network:** `outbound`, `listen` (explicit URI schemes)
- **Environment:** `read`, `write` (exact uppercase env var names)
- **Subprocesses & IPC:** `exec`, `ipc`
- **System & Non-Determinism:** `clock`, `random`, `hardware`
- **Observability:** `stdout`, `stderr`, `endpoints`

Unused surfaces must be set explicitly to `[]` or `false`—never omitted.

### 4. Delta Governance & Five-Gate Execution

1. **Gate 1 — Clarify & Validate `protocol/`:** Resolve ambiguities first; bundled `protocol_validate.py protocol/` must exit `0` before any coding.
2. **Gate 2 — Boundary Check & Delta Approval:** Never edit existing `protocol/` silently. Any boundary change requires a validated `protocol/changes/<change-id>/delta.md` (`ADDED`/`MODIFIED`/`REMOVED`/`RENAMED` + `Compatibility` level & migration) and explicit user approval.
3. **Gate 3 — Failing-Test-First Black-Box Gate:** Derive black-box acceptance tests (`REQ-*`) and Property-Based Tests (`INV-*`) solely from `protocol/` and confirm they fail before implementing.
4. **Gate 4 — Black-Box Implementation & Outbound Audit:** Implement freely inside the interior; verify zero unwhitelisted side effects across code and dependencies.
5. **Gate 5 — Traceability, Reverse-Gap & Verification Evidence:** Require 100% `REQ-*`/`INV-*` test traceability, 0 orphan trace tags, clean Inbound contract validation, and zero undocumented public surface.

---

## Bundled Machine Validator (`skills/protocol-coding/scripts/protocol_validate.py`)

Zero external dependencies (Python 3.9+ stdlib only), bundled inside the skill directory:

```bash
# Validate Inbound specs, protocol/effects.yaml, protocol/behavior.md, and any active deltas
python3 skills/protocol-coding/scripts/protocol_validate.py examples/cli-tool/protocol --strict-warnings
python3 skills/protocol-coding/scripts/protocol_validate.py examples/http-api/protocol --strict-warnings

# Enforce 100% REQ/INV traceability against your black-box test suite
python3 skills/protocol-coding/scripts/protocol_validate.py protocol/ --tests tests/blackbox

# Validate a standalone Delta proposal and emit machine-readable JSON for CI
python3 skills/protocol-coding/scripts/protocol_validate.py protocol/ --delta protocol/changes/add-tag-delete/delta.md --json
```

Run the validator's own test suite:

```bash
python3 -m unittest discover -s tests -v
```

---

## Quick Start

### Option A: Let Your AI Agent Set It Up (Recommended)

Point your coding agent (Cursor, Claude Code, Codex, etc.) at this repository and run:

```text
Read this Protocol Coding repository (start with BOOTSTRAP.md) and configure Protocol Coding in my current project.
```

### Option B: Manual Setup (3 Steps)

1. **Install the skill bundle:** Copy [`skills/protocol-coding/`](skills/protocol-coding/) to `.agents/skills/protocol-coding/` as the canonical single source of truth, and create relative symlinks for Claude Code and Cursor:
   ```bash
   mkdir -p .claude/skills .cursor/skills
   ln -s ../../.agents/skills/protocol-coding .claude/skills/protocol-coding
   ln -s ../../.agents/skills/protocol-coding .cursor/skills/protocol-coding
   ```
2. **Add the hard trigger:** Add the line from [`templates/AGENTS.snippet.md`](templates/AGENTS.snippet.md) to `AGENTS.md`. For Claude Code, add `@AGENTS.md` to `CLAUDE.md` (creating a minimal `CLAUDE.md` if it does not exist).
3. **Scaffold `protocol/`:** Copy [`templates/protocol/effects.yaml`](templates/protocol/effects.yaml) and [`templates/protocol/behavior.md`](templates/protocol/behavior.md), add your standard Inbound spec(s), and run `python3 .agents/skills/protocol-coding/scripts/protocol_validate.py protocol/ --strict-warnings`.

---

## Examples

- **CLI Tool (`envlint`):** [`examples/cli-tool/protocol/envlint.1.scd`](examples/cli-tool/protocol/envlint.1.scd) + [`examples/cli-tool/protocol/behavior.md`](examples/cli-tool/protocol/behavior.md) + [`examples/cli-tool/protocol/effects.yaml`](examples/cli-tool/protocol/effects.yaml) — A `.env` validator specified as a POSIX `man` page (`scdoc`) with 7 EARS requirements, 3 PBT invariants, and strict read-only filesystem / `NO_COLOR`-only effects.
- **HTTP / REST API (`bookmarks-api`):** [`examples/http-api/protocol/openapi.yaml`](examples/http-api/protocol/openapi.yaml) + [`examples/http-api/protocol/behavior.md`](examples/http-api/protocol/behavior.md) + [`examples/http-api/protocol/effects.yaml`](examples/http-api/protocol/effects.yaml) + [`examples/http-api/protocol/changes/add-tag-delete/delta.md`](examples/http-api/protocol/changes/add-tag-delete/delta.md) — A bookmark service specified in OpenAPI 3.1.0 with RFC 9457 error contracts, formal idempotency & ordering invariants, explicit DB/clock/random/OTLP effects, and a validated additive Delta proposal.

---

## Repository Structure

```text
.
├── README.md                                  # Manifesto, architecture, and reference
├── BOOTSTRAP.md                               # Deterministic setup runbook for AI agents
├── skills/
│   └── protocol-coding/                       # Self-contained installable skill bundle
│       ├── SKILL.md                           # Strict Protocol Coding agent skill (5-Gate protocol)
│       ├── scripts/
│       │   └── protocol_validate.py           # Zero-dependency strict validator & traceability engine
│       └── schemas/
│           └── effects.schema.json            # JSON Schema Draft 2020-12 for protocol/effects.yaml
├── templates/
│   ├── AGENTS.snippet.md                      # Single-line AGENTS.md hard trigger
│   └── protocol/
│       ├── behavior.md                        # EARS + GIVEN/WHEN/THEN + Invariants template
│       ├── delta.md                           # OpenSpec-inspired Delta proposal template
│       └── effects.yaml                       # Default-deny effects manifest template
├── examples/
│   ├── cli-tool/protocol/
│   │   ├── envlint.1.scd                      # POSIX man page (scdoc) example
│   │   ├── behavior.md                        # Strict behavioral spec + PBT invariants
│   │   └── effects.yaml
│   └── http-api/protocol/
│       ├── openapi.yaml                       # OpenAPI 3.1.0 example
│       ├── behavior.md                        # Strict behavioral spec + PBT invariants
│       ├── effects.yaml
│       └── changes/
│           └── add-tag-delete/
│               └── delta.md                   # Validated additive Delta proposal example
└── tests/
    └── test_protocol_validate.py              # Validator test suite
```

# Protocol Coding (`prot coding`)

> **AI Agents:** To configure Protocol Coding in your working repository, read and execute [`BOOTSTRAP.md`](BOOTSTRAP.md).

**Protocol Coding** is a strict black-box development methodology designed to replace **Spec Coding**.

Instead of writing sprawling, ad-hoc prose specs that drift from reality and leak internal architecture, Protocol Coding governs every software unit through a single directory—`prot/`—that defines **only two orthogonal boundaries**:

1. **Inbound (`prot/*`):** Industry-standard, machine-validatable interface specifications (POSIX `man`, OpenAPI, AsyncAPI, OpenRPC, Protobuf, GraphQL SDL, native SDK stubs, external schemas).
2. **Outbound (`prot/effects.yaml`):** A default-deny manifest explicitly whitelisting every external side effect the unit is allowed to perform.

Everything outside `prot/` is an unconstrained **black-box interior**.

---

## Why Replace Spec Coding?

Spec Coding asks humans and AI agents to write natural-language documents describing how a feature should work, then generate code from those documents. In practice, Spec Coding fails in four structural ways:

| Dimension | Spec Coding (Ad-Hoc Prose) | Protocol Coding (`prot/`) |
| :--- | :--- | :--- |
| **Contract Format** | Free-form Markdown prose | Industry-standard, machine-validatable specs |
| **Internal Coupling** | Frequently prescribes classes, files, and algorithms | Strict black-box interior; 100% unconstrained refactoring |
| **Side Effects** | Implicit and unbounded (hidden env reads, telemetry, temp files) | Default-deny whitelist in `prot/effects.yaml` |
| **Verification** | Subjective review against ambiguous text | Contract validators + black-box acceptance tests |
| **Scope Creep** | Agents invent "helpful" undocumented flags and fallbacks | Zero undocumented surface; boundary breaches are hard failures |

When an AI coding agent works under Spec Coding, it spends effort reconciling prose ambiguity and often violates unspoken operational constraints. Under Protocol Coding, the boundary is crisp, formal, and auditable—while the agent retains complete freedom inside the black box.

---

## The Two Orthogonal Boundaries

```text
                Inbound (Standard Specs)
        CLI / HTTP / RPC / Events / SDK / Schemas
                          │
                          ▼
               ┌─────────────────────┐
               │  Black-Box Interior │  ← 100% unconstrained
               │  (src/, tests/...)  │    architecture & refactoring
               └─────────────────────┘
                          │
                          ▼
              Outbound (prot/effects.yaml)
        FS / Network / Env / Subprocess / System / Obs
```

### 1. Inbound — Standard Interface Protocols (`prot/*`)

Every public surface **MUST** use the mainstream industry standard for its category—never ad-hoc prose:

| Surface | Mandatory Standard | Canonical Path in `prot/` |
| :--- | :--- | :--- |
| **CLI** | POSIX `man` page (`roff`/`mdoc` or `scdoc`) | `prot/<cmd>.1` (or `.1.scd`) |
| **HTTP / REST API** | OpenAPI 3.1+ | `prot/openapi.yaml` |
| **Event / Stream / Pub-Sub** | AsyncAPI 3.0+ | `prot/asyncapi.yaml` |
| **JSON-RPC** | OpenRPC 1.3+ | `prot/openrpc.yaml` (or `.json`) |
| **gRPC / Binary RPC** | Protocol Buffers (`proto3`) | `prot/*.proto` |
| **GraphQL** | GraphQL SDL | `prot/schema.graphql` |
| **SDK / Library** | Language-native stubs + doc comments (`.d.ts`, `.pyi`, `.h`, `.wit`, traits/interfaces) | `prot/sdk/<name>.<ext>` |
| **External Persistent Data** | JSON Schema / SQL DDL / Protobuf (only if externally read or persisted across versions) | `prot/schemas/*` |
| **Outbound Side Effects** | Effect Manifest YAML (mandatory for every unit) | `prot/effects.yaml` |

### 2. Outbound — Default-Deny Effects (`prot/effects.yaml`)

All external interactions are **forbidden by default**. A unit may only touch resources explicitly whitelisted across six surfaces:

- **Filesystem:** Exact paths/globs and modes (`read`, `write`, `create`, `delete`, `tmpdir`).
- **Network:** Exact protocols, hosts, ports, and direction (`outbound`, `listen`).
- **Environment:** Exact environment variable names (`read`, `write`).
- **Subprocesses & IPC:** Exact executables, signals, or sockets (`exec`, `ipc`).
- **System & Non-Determinism:** Explicit opt-in for `clock`, `random`, and `hardware`.
- **Observability:** Explicit `stdout`, `stderr`, and telemetry `endpoints`.

Any unused surface must be set explicitly to `[]` or `false`—never omitted.

### 3. Execution Discipline

- **`prot/` is immutable without explicit user approval.** Agents never weaken a protocol to fit buggy code.
- **Stop on breach.** If a task requires changing an Inbound contract or touching an unwhitelisted resource, the agent stops immediately and proposes a diff to `prot/`.
- **Black-box verification.** Acceptance tests are derived from `prot/`, not coupled to internal structure.

---

## Quick Start

### Option A: Let Your AI Agent Set It Up (Recommended)

Point your coding agent (Cursor, Claude Code, Codex, etc.) at this repository and run:

```text
Read this Protocol Coding repository (start with BOOTSTRAP.md) and configure Protocol Coding in my current project.
```

The agent will automatically install the `prot-coding` skill, add the hard trigger to `AGENTS.md`, scaffold `prot/effects.yaml`, and stop to draft your initial Inbound specs for approval.

### Option B: Manual Setup (3 Steps)

1. **Install the skill** by copying [`skills/prot-coding/SKILL.md`](skills/prot-coding/SKILL.md) into your agent's skill directory (e.g., `.cursor/skills/prot-coding/SKILL.md`, `.claude/skills/prot-coding/SKILL.md`, or `.agents/skills/prot-coding/SKILL.md`).
2. **Add the single-line hard trigger** from [`templates/AGENTS.snippet.md`](templates/AGENTS.snippet.md) to your repository's `AGENTS.md`:
   ```markdown
   ALL design, implementation, and verification tasks MUST load and strictly enforce the `prot-coding` skill against `prot/`; any undeclared interface behavior or unwhitelisted effect is a hard failure.
   ```
3. **Create `prot/`** and copy [`templates/prot/effects.yaml`](templates/prot/effects.yaml) to `prot/effects.yaml`, then add your standard Inbound spec(s).

---

## Examples

- **CLI Tool (`envlint`):** [`examples/cli-tool/prot/envlint.1.scd`](examples/cli-tool/prot/envlint.1.scd) + [`examples/cli-tool/prot/effects.yaml`](examples/cli-tool/prot/effects.yaml) — A `.env` validator specified as a POSIX `man` page (`scdoc`) with strict read-only filesystem and `NO_COLOR`-only environment whitelists.
- **HTTP / REST API (`bookmarks-api`):** [`examples/http-api/prot/openapi.yaml`](examples/http-api/prot/openapi.yaml) + [`examples/http-api/prot/effects.yaml`](examples/http-api/prot/effects.yaml) — A bookmark service specified in OpenAPI 3.1.0 with RFC 9457 error contracts, idempotency keys, and explicit database/clock/random/OTLP effect boundaries.

---

## Repository Structure

```text
.
├── README.md                          # Human manifesto and overview
├── BOOTSTRAP.md                       # Deterministic setup runbook for AI agents
├── skills/
│   └── prot-coding/
│       └── SKILL.md                   # Complete prot-coding agent skill
├── templates/
│   ├── AGENTS.snippet.md              # Single-line AGENTS.md hard trigger
│   └── prot/
│       └── effects.yaml               # Default-deny effects manifest template
└── examples/
    ├── cli-tool/prot/
    │   ├── envlint.1.scd              # POSIX man page (scdoc) example
    │   └── effects.yaml
    └── http-api/prot/
        ├── openapi.yaml               # OpenAPI 3.1.0 example
        └── effects.yaml
```

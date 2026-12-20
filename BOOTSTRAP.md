# Agent Bootstrap Runbook — Protocol Coding

> **Target Audience:** AI coding agents (Cursor, Claude Code, Codex, Windsurf, etc.) instructed to configure Protocol Coding in a target repository.

Execute the following 4 steps in order inside the **target repository** (the repository you are working in). Do not modify implementation code during bootstrap.

---

## Step 1: Install the Self-Contained `protocol-coding` Skill Bundle

Detect which skills directory convention the target repository already uses (check in order):

1. `.cursor/skills/`
2. `.claude/skills/`
3. `.agents/skills/`
4. `skills/`

- If one of these directories already exists, use it.
- If none exists, pick the directory native to your agent harness (e.g., `.cursor/skills/` for Cursor, `.claude/skills/` for Claude Code, `.agents/skills/` for Codex/generic) or fall back to `skills/`.

Copy the entire [`skills/protocol-coding/`](skills/protocol-coding/) directory verbatim (including `SKILL.md`, `scripts/protocol_validate.py`, and `schemas/effects.schema.json`) to:

```text
<skills-dir>/protocol-coding/
├── SKILL.md
├── scripts/
│   └── protocol_validate.py
└── schemas/
    └── effects.schema.json
```

This keeps the entire `protocol-coding` framework self-contained inside a single skill directory with zero root-level `tools/` or `schemas/` clutter.

---

## Step 2: Wire the Hard Trigger in `AGENTS.md`

Read [`templates/AGENTS.snippet.md`](templates/AGENTS.snippet.md). Its exact content is:

```markdown
ALL design, implementation, and verification tasks MUST load and strictly enforce the `protocol-coding` skill against `protocol/` (Inbound interface specs, `protocol/behavior.md`, and `protocol/effects.yaml`); validate `protocol/` before coding, write black-box failing tests from `protocol/` first, and treat any undeclared interface behavior, unwhitelisted effect, or unapproved `protocol/` edit as a hard failure.
```

- If `AGENTS.md` exists at the target repository root: append the line above unless an equivalent `protocol-coding` trigger is already present.
- If `AGENTS.md` does not exist: create it containing that line.
- If the target repository uses `CLAUDE.md` and does not reference `AGENTS.md`: add the same line to `CLAUDE.md` as well.

---

## Step 3: Scaffold `protocol/effects.yaml` and `protocol/behavior.md`

Create the `protocol/` directory at the target repository root (or at each independently deployable module root in a monorepo).

1. If `protocol/effects.yaml` does not exist, copy [`templates/protocol/effects.yaml`](templates/protocol/effects.yaml) to `protocol/effects.yaml` and replace `<unit-name>` with the target repository or module name (matching `^[a-z][a-z0-9._-]*$`).
   - Preserve all six surfaces (`filesystem`, `network`, `env`, `subprocess`, `system`, `observability`) with unused entries explicitly set to `[]` or `false`.
2. If `protocol/behavior.md` does not exist, copy [`templates/protocol/behavior.md`](templates/protocol/behavior.md) to `protocol/behavior.md` and replace placeholders with real EARS requirements (`REQ-*`), `GIVEN/WHEN/THEN` scenarios, invariants (`INV-*`), and `Out of Scope` entries (`OOS-*`).

---

## Step 4: Clarify, Draft Inbound Specs, Validate, and Stop for Approval

1. Inspect the target repository's existing public surfaces (CLI entrypoints, HTTP routes, RPC services, event topics, library exports, external schemas), if any.
2. Run the **Clarify & Ambiguity Gate**: identify any ambiguous error contracts, bounds, idempotency/determinism rules, out-of-scope boundaries, or outbound effects. If critical ambiguities exist, ask the user before guessing.
3. Select the mandatory industry standard for each Inbound surface from Section 2 of [`skills/protocol-coding/SKILL.md`](skills/protocol-coding/SKILL.md) (see [`examples/cli-tool/protocol/`](examples/cli-tool/protocol/) and [`examples/http-api/protocol/`](examples/http-api/protocol/) for reference).
4. Draft the initial Inbound specification(s), `protocol/behavior.md`, and minimal `protocol/effects.yaml`.
5. Run the bundled machine validator and confirm exit code `0`:
   ```bash
   python3 <skills-dir>/protocol-coding/scripts/protocol_validate.py protocol/ --strict-warnings
   ```
6. **STOP.** Present the validated `protocol/` files (and any remaining clarifying questions) to the user and wait for explicit approval before writing or modifying any implementation code.

---

## Verification Checklist

Confirm all of the following before reporting completion:

- [ ] `<skills-dir>/protocol-coding/` is installed verbatim (`SKILL.md`, `scripts/protocol_validate.py`, `schemas/effects.schema.json`).
- [ ] `AGENTS.md` contains the single-line `protocol-coding` hard trigger.
- [ ] `protocol/` contains canonical Inbound spec(s), `protocol/behavior.md`, and `protocol/effects.yaml`.
- [ ] `python3 <skills-dir>/protocol-coding/scripts/protocol_validate.py protocol/ --strict-warnings` exits with status `0`.
- [ ] No implementation files were modified before the user approved `protocol/`.

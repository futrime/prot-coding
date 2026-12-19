# Agent Bootstrap Runbook — Protocol Coding (`prot coding`)

> **Target Audience:** AI coding agents (Cursor, Claude Code, Codex, Windsurf, etc.) instructed to configure Protocol Coding in a target repository.

Execute the following 5 steps in order inside the **target repository** (the repository you are working in). Do not modify implementation code during bootstrap.

---

## Step 1: Install the `prot-coding` Skill

Detect which skills directory convention the target repository already uses (check in order):

1. `.cursor/skills/`
2. `.claude/skills/`
3. `.agents/skills/`
4. `skills/`

- If one of these directories already exists, use it.
- If none exists, pick the directory native to your agent harness (e.g., `.cursor/skills/` for Cursor, `.claude/skills/` for Claude Code, `.agents/skills/` for Codex/generic) or fall back to `skills/`.

Copy [`skills/prot-coding/SKILL.md`](skills/prot-coding/SKILL.md) verbatim to:

```text
<skills-dir>/prot-coding/SKILL.md
```

---

## Step 2: Install the Machine Validator & Effects Schema

To enable deterministic pre-code and CI validation without external dependencies (Python 3.9+ stdlib only):

- Copy [`tools/prot_validate.py`](tools/prot_validate.py) to `tools/prot_validate.py` (or the target repository's scripts directory) and mark it executable.
- Copy [`schemas/effects.schema.json`](schemas/effects.schema.json) to `schemas/effects.schema.json` (or `prot/schemas/` if kept alongside project schemas).

---

## Step 3: Wire the Hard Trigger in `AGENTS.md`

Read [`templates/AGENTS.snippet.md`](templates/AGENTS.snippet.md). Its exact content is:

```markdown
ALL design, implementation, and verification tasks MUST load and strictly enforce the `prot-coding` skill against `prot/` (Inbound interface specs, `prot/behavior.md`, and `prot/effects.yaml`); validate `prot/` before coding, write black-box failing tests from `prot/` first, and treat any undeclared interface behavior, unwhitelisted effect, or unapproved `prot/` edit as a hard failure.
```

- If `AGENTS.md` exists at the target repository root: append the line above unless an equivalent `prot-coding` trigger is already present.
- If `AGENTS.md` does not exist: create it containing that line.
- If the target repository uses `CLAUDE.md` and does not reference `AGENTS.md`: add the same line to `CLAUDE.md` as well.

---

## Step 4: Scaffold `prot/effects.yaml` and `prot/behavior.md`

Create the `prot/` directory at the target repository root (or at each independently deployable module root in a monorepo).

1. If `prot/effects.yaml` does not exist, copy [`templates/prot/effects.yaml`](templates/prot/effects.yaml) to `prot/effects.yaml` and replace `<unit-name>` with the target repository or module name (matching `^[a-z][a-z0-9._-]*$`).
   - Preserve all six surfaces (`filesystem`, `network`, `env`, `subprocess`, `system`, `observability`) with unused entries explicitly set to `[]` or `false`.
2. If `prot/behavior.md` does not exist, copy [`templates/prot/behavior.md`](templates/prot/behavior.md) to `prot/behavior.md` and replace placeholders with real EARS requirements (`REQ-*`), `GIVEN/WHEN/THEN` scenarios, invariants (`INV-*`), and `Out of Scope` entries (`OOS-*`).

---

## Step 5: Clarify, Draft Inbound Specs, Validate, and Stop for Approval

1. Inspect the target repository's existing public surfaces (CLI entrypoints, HTTP routes, RPC services, event topics, library exports, external schemas), if any.
2. Run the **Clarify & Ambiguity Gate**: identify any ambiguous error contracts, bounds, idempotency/determinism rules, out-of-scope boundaries, or outbound effects. If critical ambiguities exist, ask the user before guessing.
3. Select the mandatory industry standard for each Inbound surface from Section 2 of [`skills/prot-coding/SKILL.md`](skills/prot-coding/SKILL.md) (see [`examples/cli-tool/prot/`](examples/cli-tool/prot/) and [`examples/http-api/prot/`](examples/http-api/prot/) for reference).
4. Draft the initial Inbound specification(s), `prot/behavior.md`, and minimal `prot/effects.yaml`.
5. Run the machine validator and confirm exit code `0`:
   ```bash
   python3 tools/prot_validate.py prot/ --strict-warnings
   ```
6. **STOP.** Present the validated `prot/` files (and any remaining clarifying questions) to the user and wait for explicit approval before writing or modifying any implementation code.

---

## Verification Checklist

Confirm all of the following before reporting completion:

- [ ] `<skills-dir>/prot-coding/SKILL.md` is installed verbatim.
- [ ] `tools/prot_validate.py` and `schemas/effects.schema.json` are installed.
- [ ] `AGENTS.md` contains the `prot-coding` hard trigger.
- [ ] `prot/` contains canonical Inbound spec(s), `prot/behavior.md`, and `prot/effects.yaml`.
- [ ] `python3 tools/prot_validate.py prot/ --strict-warnings` exits with status `0`.
- [ ] No implementation files were modified before the user approved `prot/`.

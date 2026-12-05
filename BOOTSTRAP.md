# Agent Bootstrap Runbook — Protocol Coding (`prot coding`)

> **Target Audience:** AI coding agents (Cursor, Claude Code, Codex, Windsurf, etc.) instructed to configure Protocol Coding in a target repository.

Execute the following 4 steps in order inside the **target repository** (the repository you are working in). Do not modify implementation code during bootstrap.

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

## Step 2: Wire the Hard Trigger in `AGENTS.md`

Read [`templates/AGENTS.snippet.md`](templates/AGENTS.snippet.md). Its exact content is:

```markdown
ALL design, implementation, and verification tasks MUST load and strictly enforce the `prot-coding` skill against `prot/`; any undeclared interface behavior or unwhitelisted effect is a hard failure.
```

- If `AGENTS.md` exists at the target repository root: append the line above unless an equivalent `prot-coding` trigger is already present.
- If `AGENTS.md` does not exist: create it containing that line.
- If the target repository uses `CLAUDE.md` and does not reference `AGENTS.md`: add the same line to `CLAUDE.md` as well.

---

## Step 3: Scaffold `prot/effects.yaml`

Create the `prot/` directory at the target repository root (or at each independently deployable module root in a monorepo).

- If `prot/effects.yaml` does not exist, copy [`templates/prot/effects.yaml`](templates/prot/effects.yaml) to `prot/effects.yaml` and replace `<unit-name>` with the target repository or module name.
- Preserve all six sections (`filesystem`, `network`, `env`, `subprocess`, `system`, `observability`) with unused entries explicitly set to `[]` or `false`.

---

## Step 4: Draft Inbound Specs and Stop for Approval

1. Inspect the target repository's existing public surfaces (CLI entrypoints, HTTP routes, RPC services, event topics, library exports, external schemas), if any.
2. Select the mandatory industry standard for each surface from Section 2 of [`skills/prot-coding/SKILL.md`](skills/prot-coding/SKILL.md) (see [`examples/cli-tool/prot/`](examples/cli-tool/prot/) and [`examples/http-api/prot/`](examples/http-api/prot/) for reference).
3. Draft the initial Inbound specification(s) in `prot/` and tailor `prot/effects.yaml` to the minimal effects required.
4. **STOP.** Present the proposed `prot/` files to the user and wait for explicit approval before writing or modifying any implementation code.

---

## Verification Checklist

Confirm all of the following before reporting completion:

- [ ] `<skills-dir>/prot-coding/SKILL.md` is installed verbatim.
- [ ] `AGENTS.md` contains the single-line `prot-coding` hard trigger.
- [ ] `prot/effects.yaml` exists with valid YAML and all six effect surfaces explicitly declared.
- [ ] No implementation files were modified before the user approved `prot/`.

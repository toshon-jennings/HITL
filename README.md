# HITL.md: The Human-in-the-Loop Ledger

A lightweight open convention for AI coding agents working alongside humans.

## The Problem

Agent instruction files (`AGENTS.md`, `CLAUDE.md`, etc.) define how agents must behave. Architectural Decision Records (ADRs) document technical choices made by engineers.

Neither record the *human* rulings—the key judgment calls regarding taste, scope, product trade-offs, and risk tolerance. Without a central record of these decisions, agents repeatedly ask questions the human has already resolved, or make assumptions on matters they do not own. `HITL.md` records the human's rulings to close this feedback loop.

## The Convention

A `HITL.md` file resides at the root of a repository. It is an append-only Markdown document, ordered with the newest entries first, containing exactly two required sections:

### 1. Bring the human in for
A short list of categories where agents **must** stop and ask the human before taking action. Repositories customize this list based on their specific constraints. Common examples include:
- Architectural changes or shifts in direction rather than extensions.
- Actions risking data loss or state resets.
- Introducing new external dependencies or services.
- Deleting code or features not created by the agent in the current session.
- Publishing code or artifacts to external registries.

### 2. Rulings
A chronological ledger of human verdicts, with the newest entries at the top. Each entry is a dated block containing:
1. A date header (YYYY-MM-DD).
2. A short imperative title.
3. 1 to 3 sentences detailing what was raised, what the human ruled, and the ruling's scope.

Rulings are never edited or deleted. If a ruling is changed, it is superseded by a newer entry that references the date of the original ruling.

## Agent Contract

Coding agents are expected to adhere to the following contract:
- **Check `HITL.md`** before asking the human a question. The answer may already be in the ledger.
- **Check `HITL.md`** before acting on anything in the "Bring the human in for" list. If a task falls under those categories, stop, ask for a ruling, and append the result.
- **Do not relitigate rulings.** Extend or supersede a ruling with a new entry rather than arguing with existing ones.

## Positioning

| Document | Purpose | Audience | Lifetime |
| :--- | :--- | :--- | :--- |
| `AGENTS.md` / `CLAUDE.md` | Standing instructions on behavior, style, and rules | Agents | Persistent, editable |
| `DECISIONS.md` / `ADR` | Rationale for engineering and architecture choices | Engineers & Agents | Append-only |
| `HANDOFF.md` | Session state, active checklists, and immediate next steps | Next Agent Session | Temporary, mutable |
| **`HITL.md`** | **Human rulings on taste, scope, limits, and when to ask** | **Agents & Human** | **Append-only** |

## Example File

Here is a complete, realistic `HITL.md` file:

```markdown
# Human-in-the-Loop Ledger (HITL.md)

## Bring the human in for
- Adding external API dependencies.
- Resetting local databases.

## Rulings

### 2026-06-11: Write warnings to stderr instead of stdout
We found that warning output was polluting stdout pipes. The human ruled that all warning messages must use process.stderr.write (superseding the 2026-05-20 ruling). Stdout is reserved exclusively for raw data.

### 2026-05-20: Use console.warn for warnings (Superseded by 2026-06-11)
An agent proposed adding a heavy logging package. The human ruled to keep dependencies minimal and use native console.warn for errors.
```

## Adopting in an Existing Repository

To adopt this convention, copy the `HITL.md` template file at the root of this repository to your repository root. Then, add a single pointer line at the top of your agent instruction file (e.g., `AGENTS.md` or `CLAUDE.md`):

> Consult `HITL.md` at the repository root for human-in-the-loop categories and historical rulings before asking questions or making out-of-scope changes.

## Validation & Agent Skill

### Zero-Dependency Validator

Verify that your `HITL.md` follows the convention (both required sections, valid ISO dates, non-empty ruling bodies, newest-first ordering) locally or in CI:

```bash
python3 scripts/validate_hitl.py HITL.md

# Machine-readable JSON output for hooks/CI
python3 scripts/validate_hitl.py HITL.md --json
```

### Portable Agent Skill

If your agent supports `SKILL.md` (Antigravity, Claude Code, Codex CLI, etc.), copy [`skills/hitl-md/SKILL.md`](skills/hitl-md/SKILL.md) into your skills directory so agents automatically consult `HITL.md` before asking repeat questions or crossing human-only boundaries.

## Contributing

Contributions are welcome—especially new domain examples under `examples/`, validator edge-case tests, and agent skill refinements.

```bash
# 1. Fork & branch
git checkout -b feat/your-improvement

# 2. Verify locally
python3 -m unittest discover -s scripts -v
python3 scripts/validate_hitl.py examples/cli-tool-example.md examples/web-app-example.md

# 3. Open a Pull Request
```

See [`CONTRIBUTING.md`](CONTRIBUTING.md), [open an issue](https://github.com/toshon-jennings/HITL/issues), or [submit a pull request](https://github.com/toshon-jennings/HITL/pulls).

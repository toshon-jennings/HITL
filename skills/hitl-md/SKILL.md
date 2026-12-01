---
name: hitl-md
description: Consult HITL.md before asking repeat questions or acting on human-only categories, and append dated human rulings in newest-first order.
---

# HITL.md Skill

Use `HITL.md` as an append-only ledger of human rulings on taste, scope, product trade-offs, and risk boundaries.

## Agent Contract

1. **Check `HITL.md` before asking a question.** If a past ruling already answers it, follow the ruling instead of re-asking.
2. **Check `HITL.md` before acting on any item in `## Bring the human in for`.** If a task falls under those categories, halt, ask the human for a ruling, and append the verdict before proceeding.
3. **Never relitigate or edit past rulings.** To change a ruling, append a newer entry at the top of `## Rulings` that explicitly supersedes the earlier date.

## Entry Format

Append new rulings at the **top** of `## Rulings` (newest first):

```markdown
### YYYY-MM-DD: Short imperative title
1 to 3 sentences covering what was raised, what the human ruled, and the ruling's scope.
```

## Validate Before Finishing

If `scripts/validate_hitl.py` is available, verify section structure, valid ISO dates, and newest-first ordering:

```bash
python3 scripts/validate_hitl.py HITL.md
```

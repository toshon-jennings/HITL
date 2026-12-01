#!/usr/bin/env python3
"""Zero-dependency validator for HITL.md (Human-in-the-Loop Ledger) files.

Checks invariants defined in README.md and HITL.md:
  1. Required sections present: `## Bring the human in for` and `## Rulings`
  2. At least one category bullet under `## Bring the human in for`
  3. Ruling headings use `### YYYY-MM-DD: Short imperative title` with valid ISO dates
     (template placeholder `### YYYY-MM-DD: [...]` is accepted with `--allow-template`)
  4. Non-empty ruling body for every entry (warns if body exceeds 4 sentences)
  5. Newest-first chronological ordering (same-day rulings allowed)

Usage:
  python3 scripts/validate_hitl.py [path/to/HITL.md ...] [--json] [--allow-template]
"""

from __future__ import annotations

import datetime
import json
import re
import sys
from pathlib import Path

HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
H2_RE = re.compile(r"^##\s+(.+?)\s*$")
H3_RE = re.compile(r"^###\s+(.+?)\s*$")
RULING_HEADING_RE = re.compile(r"^###\s+(\d{4}-\d{2}-\d{2})\s*:\s*(.*)$")
TEMPLATE_PLACEHOLDER_RE = re.compile(r"^###\s+YYYY-MM-DD\s*:\s*(.*)$")
BULLET_RE = re.compile(r"^[-*]\s+\S")


def strip_html_comments_preserve_lines(markdown: str) -> str:
    """Strip HTML comments while preserving newline counts for exact line numbers."""
    return HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), markdown)


def is_valid_iso_date(date_str: str) -> bool:
    """Return True if date_str is a valid YYYY-MM-DD calendar date."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
        return False
    try:
        datetime.date.fromisoformat(date_str)
        return True
    except ValueError:
        return False


def validate_hitl_markdown(
    raw_content: str,
    file_path: str = "HITL.md",
    *,
    allow_template: bool = False,
) -> dict:
    """Validate a HITL.md document and return structured diagnostics."""
    errors: list[dict] = []
    warnings: list[dict] = []
    entries: list[dict] = []

    cleaned = strip_html_comments_preserve_lines(raw_content)
    lines = cleaned.splitlines()

    bring_idx: int | None = None
    rulings_idx: int | None = None
    h2_sections: list[tuple[int, str]] = []

    for idx, line in enumerate(lines):
        m = H2_RE.match(line.strip())
        if m:
            heading = m.group(1).strip()
            h2_sections.append((idx, heading))
            lower = heading.lower()
            if lower == "bring the human in for" and bring_idx is None:
                bring_idx = idx
            elif lower == "rulings" and rulings_idx is None:
                rulings_idx = idx

    if bring_idx is None:
        errors.append({
            "line": 1,
            "message": 'Missing required section "## Bring the human in for".',
        })
    if rulings_idx is None:
        errors.append({
            "line": 1,
            "message": 'Missing required section "## Rulings".',
        })

    # Validate bullets under `## Bring the human in for`
    category_count = 0
    if bring_idx is not None:
        next_h2 = next((i for i, _ in h2_sections if i > bring_idx), len(lines))
        for idx in range(bring_idx + 1, next_h2):
            if BULLET_RE.match(lines[idx].strip()):
                category_count += 1
        if category_count == 0:
            errors.append({
                "line": bring_idx + 1,
                "message": 'Section "## Bring the human in for" must list at least one bullet category.',
            })

    # Validate entries under `## Rulings`
    placeholder_count = 0
    if rulings_idx is not None:
        next_h2 = next((i for i, _ in h2_sections if i > rulings_idx), len(lines))
        i = rulings_idx + 1
        while i < next_h2:
            line_num = i + 1
            trimmed = lines[i].strip()

            if not trimmed or re.fullmatch(r"-{3,}", trimmed):
                i += 1
                continue

            if H3_RE.match(trimmed):
                tpl_match = TEMPLATE_PLACEHOLDER_RE.match(trimmed)
                if tpl_match:
                    placeholder_count += 1
                    if not allow_template:
                        errors.append({
                            "line": line_num,
                            "message": 'Unreplaced template placeholder heading "### YYYY-MM-DD: ...". Replace with a real ISO date or pass --allow-template.',
                        })
                    i += 1
                    while i < next_h2 and not H3_RE.match(lines[i].strip()):
                        i += 1
                    continue

                rm = RULING_HEADING_RE.match(trimmed)
                if not rm:
                    errors.append({
                        "line": line_num,
                        "message": 'Invalid ruling heading. Expected "### YYYY-MM-DD: Short imperative title".',
                    })
                    i += 1
                    continue

                date_str = rm.group(1)
                title = rm.group(2).strip()
                if not is_valid_iso_date(date_str):
                    errors.append({
                        "line": line_num,
                        "message": f'Invalid calendar date "{date_str}".',
                    })
                if not title:
                    errors.append({
                        "line": line_num,
                        "message": f"Ruling for {date_str} is missing a short imperative title.",
                    })

                body_lines: list[str] = []
                j = i + 1
                while j < next_h2 and not H3_RE.match(lines[j].strip()):
                    t = lines[j].strip()
                    if t and not re.fullmatch(r"-{3,}", t):
                        body_lines.append(t)
                    j += 1

                body_text = " ".join(body_lines).strip()
                if not body_text:
                    errors.append({
                        "line": line_num,
                        "message": f"Ruling ({date_str}) has an empty body. Add 1 to 3 sentences describing what was raised, what was ruled, and scope.",
                    })
                else:
                    sentences = [s for s in re.split(r"[.!?]+(?:\s+|$)", body_text) if s.strip()]
                    if len(sentences) > 4:
                        warnings.append({
                            "line": line_num,
                            "message": f"Ruling ({date_str}) has {len(sentences)} sentences; the convention recommends 1 to 3 concise sentences.",
                        })

                entries.append({"date": date_str, "title": title, "line": line_num})
                i = j
                continue

            i += 1

    # Invariant: newest-first chronological ordering
    for idx in range(1, len(entries)):
        prev = entries[idx - 1]
        curr = entries[idx]
        if is_valid_iso_date(prev["date"]) and is_valid_iso_date(curr["date"]) and curr["date"] > prev["date"]:
            errors.append({
                "line": curr["line"],
                "message": (
                    f'Out-of-order ruling: {curr["date"]} appears after older ruling '
                    f'{prev["date"]} (line {prev["line"]}). Newest rulings go first.'
                ),
            })

    if rulings_idx is not None and not entries and placeholder_count == 0 and not errors:
        warnings.append({
            "line": rulings_idx + 1,
            "message": 'Section "## Rulings" has no entries yet.',
        })

    return {
        "file": file_path,
        "valid": len(errors) == 0,
        "category_count": category_count,
        "ruling_count": len(entries),
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    as_json = "--json" in args
    allow_template = "--allow-template" in args
    targets = [a for a in args if not a.startswith("-")] or ["HITL.md"]

    results = []
    all_valid = True

    for target_arg in targets:
        target_path = Path(target_arg)
        try:
            content = target_path.read_text(encoding="utf-8")
        except OSError as exc:
            msg = f'Cannot read "{target_arg}": {exc}'
            results.append({"file": target_arg, "valid": False, "errors": [{"line": 0, "message": msg}], "warnings": []})
            all_valid = False
            if not as_json:
                print(f"ERROR: {msg}", file=sys.stderr)
            continue

        result = validate_hitl_markdown(content, target_arg, allow_template=allow_template)
        results.append(result)
        if not result["valid"]:
            all_valid = False

        if not as_json:
            if result["valid"]:
                r_noun = "ruling" if result["ruling_count"] == 1 else "rulings"
                c_noun = "category" if result["category_count"] == 1 else "categories"
                print(f'OK: {result["file"]} ({result["category_count"]} {c_noun}, {result["ruling_count"]} {r_noun})')
                for w in result["warnings"]:
                    print(f'  WARN  line {w["line"]}: {w["message"]}', file=sys.stderr)
            else:
                e_noun = "error" if len(result["errors"]) == 1 else "errors"
                print(f'FAIL: {result["file"]} ({len(result["errors"])} {e_noun})', file=sys.stderr)
                for e in result["errors"]:
                    print(f'  ERROR line {e["line"]}: {e["message"]}', file=sys.stderr)
                for w in result["warnings"]:
                    print(f'  WARN  line {w["line"]}: {w["message"]}', file=sys.stderr)

    if as_json:
        payload = results[0] if len(results) == 1 else {"valid": all_valid, "results": results}
        print(json.dumps(payload, indent=2))

    return 0 if all_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())

import unittest
from pathlib import Path

from validate_hitl import validate_hitl_markdown

REPO_ROOT = Path(__file__).resolve().parent.parent


class ValidateHitlTests(unittest.TestCase):
    def test_accepts_repo_examples(self) -> None:
        for example_name in ("cli-tool-example.md", "web-app-example.md"):
            path = REPO_ROOT / "examples" / example_name
            result = validate_hitl_markdown(path.read_text(encoding="utf-8"), str(path))
            self.assertTrue(result["valid"], msg=f"{example_name} failed: {result['errors']}")
            self.assertGreaterEqual(result["category_count"], 1)
            self.assertGreaterEqual(result["ruling_count"], 1)

    def test_template_requires_allow_template_flag(self) -> None:
        template = (REPO_ROOT / "HITL.md").read_text(encoding="utf-8")
        strict = validate_hitl_markdown(template, "HITL.md", allow_template=False)
        self.assertFalse(strict["valid"])
        self.assertTrue(any("template placeholder" in e["message"] for e in strict["errors"]))

        allowed = validate_hitl_markdown(template, "HITL.md", allow_template=True)
        self.assertTrue(allowed["valid"])
        self.assertEqual(allowed["category_count"], 5)

    def test_rejects_missing_required_sections(self) -> None:
        md = "# HITL.md\n\n## Rulings\n\n### 2026-06-11: Keep deps minimal\nUse stdlib only.\n"
        result = validate_hitl_markdown(md)
        self.assertFalse(result["valid"])
        self.assertTrue(any("Bring the human in for" in e["message"] for e in result["errors"]))

    def test_rejects_empty_categories_list(self) -> None:
        md = """# HITL.md

## Bring the human in for

(none yet)

## Rulings

### 2026-06-11: Keep deps minimal
Use stdlib only.
"""
        result = validate_hitl_markdown(md)
        self.assertFalse(result["valid"])
        self.assertTrue(any("at least one bullet category" in e["message"] for e in result["errors"]))

    def test_rejects_out_of_order_rulings(self) -> None:
        md = """# HITL.md

## Bring the human in for
- Adding dependencies.

## Rulings

### 2026-05-01: Older ruling
First ruling.

### 2026-06-11: Newer ruling
Second ruling placed below older one.
"""
        result = validate_hitl_markdown(md)
        self.assertFalse(result["valid"])
        self.assertTrue(any("Out-of-order ruling" in e["message"] for e in result["errors"]))

    def test_rejects_invalid_calendar_date(self) -> None:
        md = """# HITL.md

## Bring the human in for
- Adding dependencies.

## Rulings

### 2026-02-30: Impossible date
The human ruled against impossible dates.
"""
        result = validate_hitl_markdown(md)
        self.assertFalse(result["valid"])
        self.assertTrue(any("Invalid calendar date" in e["message"] for e in result["errors"]))

    def test_rejects_empty_ruling_body(self) -> None:
        md = """# HITL.md

## Bring the human in for
- Adding dependencies.

## Rulings

### 2026-06-11: Missing explanation
"""
        result = validate_hitl_markdown(md)
        self.assertFalse(result["valid"])
        self.assertTrue(any("empty body" in e["message"] for e in result["errors"]))

    def test_allows_same_day_rulings(self) -> None:
        md = """# HITL.md

## Bring the human in for
- Adding dependencies.

## Rulings

### 2026-06-11: Write warnings to stderr
Stdout stays clean for JSON piping.

### 2026-06-11: Use stdlib only
Keep zero runtime dependencies.
"""
        result = validate_hitl_markdown(md)
        self.assertTrue(result["valid"])
        self.assertEqual(result["ruling_count"], 2)


if __name__ == "__main__":
    unittest.main()

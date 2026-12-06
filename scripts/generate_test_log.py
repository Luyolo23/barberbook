"""Run pytest and write docs/test-log.md from the ACTUAL results.

Usage: python scripts/generate_test_log.py
"What is tested" and "Expected" come from each test's docstring; the result
comes from pytest's JUnit XML. Nothing is written unless pytest actually ran.
"""
import ast
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
XML = ROOT / ".pytest-results.xml"
OUT = ROOT / "docs" / "test-log.md"


def docstrings():
    info = {}
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                doc = ast.get_docstring(node) or ""
                what, _, expected = doc.partition("Expected:")
                info[(path.stem, node.name)] = (" ".join(what.split()), " ".join(expected.split()))
    return info


def main():
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q", f"--junitxml={XML}"],
                          cwd=ROOT, capture_output=True, text=True)
    summary = (proc.stdout.strip().splitlines() or [""])[-1]
    cases = ET.parse(XML).getroot().iter("testcase")
    docs = docstrings()
    rows, passed = [], 0
    for case in cases:
        module = case.get("classname").split(".")[-1]
        name = case.get("name")
        what, expected = docs.get((module, name.split("[")[0]), ("", ""))
        problem = case.find("failure") if case.find("failure") is not None else case.find("error")
        if problem is None:
            status, actual = "PASS", "Behaved as expected"
            passed += 1
        else:
            status, actual = "FAIL", " ".join((problem.get("message") or "").split())[:160]
        rows.append(f"| `{module}::{name}` | {what} | {expected} | {actual} | {status} |")

    now = datetime.now(ZoneInfo("Africa/Johannesburg"))
    lines = [
        "# Test Log", "",
        f"- **Execution date:** {now:%Y-%m-%d %H:%M} (Africa/Johannesburg)",
        f"- **Environment:** Python {platform.python_version()} on {platform.system()}",
        "- **Command:** `python scripts/generate_test_log.py` (runs `pytest`)",
        f"- **Result:** {summary}",
        f"- **Total:** {len(rows)} tests, {passed} passed, {len(rows) - passed} failed", "",
        "Generated from actual pytest output; do not edit by hand. Parametrised tests appear once per case.", "",
        "| Test | What is being tested | Expected result | Actual result | Status |",
        "|---|---|---|---|---|", *rows, "",
    ]
    OUT.write_text("\n".join(lines))
    XML.unlink(missing_ok=True)
    print(summary)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())

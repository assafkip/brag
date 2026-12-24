"""docs/SECURITY.md and the verify skill name only files git holds, and CLAUDE.md points to both (ASK-8026).

RULE-2026-12-24-BRAG-SECPAGE: this test is the enforcer that section of CLAUDE.md names.
why: a page that lists a guard which is gone reads as a protection we have. Asks git and not
the disk, because ignored folders exist on one computer and nowhere else.

Run:  python3 -m pytest scripts/test_security_page.py -q
"""
import pathlib
import re
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ("docs/SECURITY.md", ".claude/skills/verify/SKILL.md")
# A video project holds rulings.json, this repo does not. The skill writes the checker's full path first, then its name.
NOT_ROOT_FILES = {"rulings.json", "verify.py"}


def in_repo():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    files = set(out.stdout.splitlines())
    return files | {f"{parent}/" for f in files for parent in pathlib.PurePath(f).parents}


def named_paths(text):
    """Paths in backticks, also inside a command: a slash with a known start, or a root file by its extension."""
    code = re.findall(r"`([^`\n]+)`", re.sub(r"```.*?```", "", text, flags=re.S))
    words = [w for c in code for w in c.split()]
    return [w for w in words if re.fullmatch(r"\.?\w[\w./-]*/[\w./-]*|\.?[\w-]+\.(?:py|sh|mjs|json|yml|md)|\.gitignore", w)]


def missing_paths(text):
    held = in_repo()
    return sorted({p for p in named_paths(text) if p not in held and p not in NOT_ROOT_FILES})


@pytest.mark.parametrize("page", PAGES)
def test_every_path_the_page_names_is_in_the_repo(page):
    text = (ROOT / page).read_text(encoding="utf-8")
    assert len(named_paths(text)) > 5, "the page names almost no files: nothing was checked"
    assert missing_paths(text) == []


def test_claude_md_points_to_both_pages():
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    assert [p for p in PAGES if f"`{p}`" not in text] == []


def test_the_finder_sees_a_path_that_is_gone():
    gone = "`skills/no_such_guard.py` `node scripts/no-such.mjs` `no-such-root.yml` `.no-such-dir/` `.mcp.json` `docs/`"
    assert missing_paths(gone) == [".no-such-dir/", "no-such-root.yml", "scripts/no-such.mjs", "skills/no_such_guard.py"]

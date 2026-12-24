"""The one approval check for paid scripts.

A yes is a line in the brief template's form: "Spend approved: up to $5 for ElevenLabs narration".
It needs an amount and the service name. Any other wording, including "not yet", "pending" or
"none", is a no. The line can be inline or under a "Spend approved" heading.
"""
import re

_SPEND_LINE = re.compile(r"^\W*spend approved\W*:?\s*(.*)$", re.I)
_APPROVED_FORM = re.compile(
    r"^(?:[-*+]\s+)?up\s+to\s+\$\s*\d[\d,]*(?:\.\d+)?\s+for\s+(.+)$", re.I
)


def _says_yes(text, service):
    m = _APPROVED_FORM.match(text.strip())
    if not m:
        return False
    return re.search(rf"(?<!\w){re.escape(service)}(?!\w)", m.group(1), re.I) is not None


def approved(brief_text, service):
    """True only when BRIEF.md clearly approves an amount for this service."""
    lines = brief_text.splitlines()
    for i, line in enumerate(lines):
        m = _SPEND_LINE.match(line.strip())
        if not m:
            continue
        block = [m.group(1)]
        if line.lstrip().startswith("#"):
            for nxt in lines[i + 1:]:
                if nxt.startswith("#"):
                    break
                block.append(nxt)
        if any(_says_yes(text, service) for text in block):
            return True
    return False
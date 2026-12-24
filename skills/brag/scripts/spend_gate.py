"""The one approval check for paid scripts.

A yes is a line in the brief template's form: "Spend approved: up to $5 for ElevenLabs narration".
It needs an amount and the service name. Any other wording, including "not yet", "pending" or
"none", is a no. The line can be inline or under a "Spend approved" heading.

Pending language anywhere in the approval block makes it no approval. A service named only in a
clause that also denies it ("not ElevenLabs narration", "ElevenLabs denied") is not approved.
A denial for one service does not cancel a clear approval for another service. A trailing bare
denial ("OpenAI images, denied", "ElevenLabs narration, not approved") cancels the approval.
"""
import re

_SPEND_LINE = re.compile(r"^\W*spend approved\W*:?\s*(.*)$", re.I)
_APPROVED_FORM = re.compile(
    r"^(?:[-*+]\s+)?up\s+to\s+\$\s*\d[\d,]*(?:\.\d+)?\s+for\s+(.+)$", re.I
)
_PENDING = re.compile(
    r"(?<!\w)(?:pending|awaiting|not\s+yet|unapproved|tbd|tbc|to\s+be\s+approved|"
    r"subject\s+to\s+approval|on\s+hold)(?!\w)",
    re.I,
)
_DENIAL = re.compile(
    r"(?<!\w)(?:not|no|never|none|except|excluded|excluding|without|denied|declined|rejected|skip|omit)(?!\w)",
    re.I,
)
_BARE_DENIAL_FILLER = re.compile(
    r"(?<!\w)(?:approved|approval|spend|spending|budget|costs?|it|this|that|is|are|was|were|be|been|"
    r"being|for|to|of|on|in|at|by|with|from|as|and|or|but|the|a|an|up|further|all|still|only|just|now)(?!\w)",
    re.I,
)
_CLAUSE = re.compile(
    r"[,;]|\bbut\b|\band(?=\s+(?:not|no|never|none|except|excluded|excluding|without|"
    r"denied|declined|rejected|skip|omit)\b)",
    re.I,
)


def _is_bare_denial(clause):
    if not _DENIAL.search(clause):
        return False
    rest = _BARE_DENIAL_FILLER.sub(" ", _DENIAL.sub(" ", clause))
    return not re.search(r"[^\W\d_]", rest)


def _says_yes(text, service):
    m = _APPROVED_FORM.match(text.strip())
    if not m:
        return False
    service_re = re.compile(rf"(?<!\w){re.escape(service)}(?!\w)", re.I)
    clauses = _CLAUSE.split(m.group(1))
    if any(_is_bare_denial(clause) for clause in clauses):
        return False
    found = False
    for clause in clauses:
        if not service_re.search(clause):
            continue
        if _DENIAL.search(clause):
            return False
        found = True
    return found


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
        if any(_PENDING.search(text) for text in block):
            continue
        if any(_says_yes(text, service) for text in block):
            return True
    return False
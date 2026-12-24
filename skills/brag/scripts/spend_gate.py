"""The one approval check for paid scripts.

A yes is a line in the brief template's form: "Spend approved: up to $5 for ElevenLabs narration".
It needs an amount and the service name. Any other wording, including "not yet", "pending" or
"none", is a no. The line can be inline or under a "Spend approved" heading.

Pending language anywhere in the approval block makes it no approval. A denial anywhere in the
block, including a separate line under a heading, vetoes the approval unless it names a different
service ("not ElevenLabs narration" leaves a clear OpenAI approval standing). Qualified denials
such as "explicitly denied" or "not actually approved" count as denials too.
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
_CLAUSE = re.compile(
    r"[,;()]|\bbut\b|\band(?=\s+(?:not|no|never|none|except|excluded|excluding|without|"
    r"denied|declined|rejected|skip|omit)\b)",
    re.I,
)
_WORD = re.compile(r"[^\W\d_][\w'-]*")
_FILLER_WORDS = frozenset(
    "approved approval spend spending budget cost costs it this that is are was were be been "
    "being for to of on in at by with from as and or but the a an up further all still only "
    "just now founder client team ceo cto owner manager user customer company".split()
)
_DENIAL_WORDS = frozenset(
    "not no never none except excluded excluding without denied declined rejected skip omit".split()
)
_KNOWN_SERVICES = tuple(
    name.lower()
    for name in (
        "OpenAI", "ElevenLabs", "Kling", "Sora", "Hailuo", "Gemini", "Apify",
        "Runway", "Pika", "Luma", "Veo", "Midjourney",
    )
)


def _names_other_service(clause, service_re):
    rest = service_re.sub(" ", clause)
    lowered = rest.lower()
    for name in _KNOWN_SERVICES:
        if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", lowered):
            return True
    for word in _WORD.findall(rest):
        if not word[0].isupper():
            continue
        low = word.lower()
        if low in _FILLER_WORDS or low in _DENIAL_WORDS or low.endswith("ly"):
            continue
        return True
    return False


def _denies(clause, service_re):
    """True when a denial clause applies to this service or to the whole block."""
    if not _DENIAL.search(clause):
        return False
    if service_re.search(clause):
        return True
    return not _names_other_service(clause, service_re)


def _block_denied(block, service_re):
    return any(
        _denies(clause, service_re)
        for text in block
        for clause in _CLAUSE.split(text)
    )


def _says_yes(text, service_re):
    m = _APPROVED_FORM.match(text.strip())
    if not m:
        return False
    for clause in _CLAUSE.split(m.group(1)):
        if service_re.search(clause) and not _DENIAL.search(clause):
            return True
    return False


def approved(brief_text, service):
    """True only when BRIEF.md clearly approves an amount for this service."""
    service_re = re.compile(rf"(?<!\w){re.escape(service)}(?!\w)", re.I)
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
        if _block_denied(block, service_re):
            continue
        if any(_says_yes(text, service_re) for text in block):
            return True
    return False
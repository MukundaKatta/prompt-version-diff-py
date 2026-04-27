"""Line-level diff between two prompt templates with risk classification.

Mirrors the JS sibling:

* split each prompt on ``\\n+``
* trim, drop blanks
* compute ``added`` / ``removed`` set differences
* classify added lines as risky if they match any of: ``ignore``,
  ``secret``, ``system``, ``tool``, ``always``, ``never`` (case-insensitive)

The Python addition: a richer ``classification`` list with per-line
``kind`` / ``risky`` / ``matches``, and a ``DiffReport`` dataclass for
typed access to fields.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

# Risk keywords mirror the JS sibling. Case-insensitive substring match per line.
RISK_PATTERN = re.compile(r"ignore|secret|system|tool|always|never", re.IGNORECASE)

_LINE_SPLIT = re.compile(r"\n+")


@dataclass
class DiffReport:
    """Result of :func:`diff`.

    Attributes:
        changed: True if any line was added or removed.
        added: New lines (in original order from ``new_prompt``).
        removed: Lines no longer present (in original order from ``old_prompt``).
        risky: Subset of ``added`` that matched risk patterns.
        classification: Per-changed-line dict with ``text``, ``kind``
            (``"added"`` / ``"removed"``), ``risky``, ``matches``.
    """

    changed: bool
    added: List[str]
    removed: List[str]
    risky: List[str]
    classification: List[dict] = field(default_factory=list)


def _lines(text) -> List[str]:
    s = "" if text is None else str(text)
    return [line.strip() for line in _LINE_SPLIT.split(s) if line.strip()]


def _matches(line: str) -> List[str]:
    return [m.group(0).lower() for m in RISK_PATTERN.finditer(line)]


def diff(old_prompt, new_prompt) -> DiffReport:
    """Diff two prompt templates and flag risky instruction changes."""
    a = _lines(old_prompt)
    b = _lines(new_prompt)
    a_set = set(a)
    b_set = set(b)
    added = [line for line in b if line not in a_set]
    removed = [line for line in a if line not in b_set]

    classification: List[dict] = []
    risky: List[str] = []
    for line in added:
        matches = _matches(line)
        is_risky = bool(matches)
        classification.append(
            {"text": line, "kind": "added", "risky": is_risky, "matches": matches}
        )
        if is_risky:
            risky.append(line)
    for line in removed:
        matches = _matches(line)
        classification.append(
            {"text": line, "kind": "removed", "risky": bool(matches), "matches": matches}
        )

    return DiffReport(
        changed=bool(added or removed),
        added=added,
        removed=removed,
        risky=risky,
        classification=classification,
    )


def diff_prompts(before, after) -> DiffReport:
    """JS-parity alias for ``diffPrompts(before, after)``."""
    return diff(before, after)

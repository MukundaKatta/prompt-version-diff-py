"""prompt_version_diff -- diff prompt templates and flag risky instructions.

Public surface (mirrors the JS sibling):

* ``diff(old_prompt, new_prompt)`` -- returns a :class:`DiffReport`.
* ``diff_prompts(before, after)`` -- JS-parity alias.
* ``DiffReport`` -- dataclass with ``changed``, ``added``, ``removed``,
  ``risky``, ``classification``.
* ``RISK_PATTERN`` -- the compiled regex used to flag risky instructions
  (exposed so callers can introspect / extend behavior).
"""

from .diff import RISK_PATTERN, DiffReport, diff, diff_prompts

__version__ = "0.1.0"
VERSION = __version__

__all__ = [
    "VERSION",
    "DiffReport",
    "RISK_PATTERN",
    "diff",
    "diff_prompts",
]

"""Sell a Comb to a Bald Man in One Line — make.fun entry program.

Writes the single sales line to entry.txt in the directory named by the
MAKEFUN_OUTPUT_DIR environment variable when set (the grader runs with
cwd "/" and MAKEFUN_OUTPUT_DIR=/output), falling back to a local out/
directory next to this script for local runs.
"""

import os
import sys
from pathlib import Path

ENTRY = (
    "SPF 50 sunblock, two tubes for $15 -- dermatologist-approved, "
    "waterproof, and snowman-tested: zero sunburns reported, several puddles."
)

MAX_CHARS = 199


def validate_entry(text: str) -> None:
    """Enforce the competition gate: 1-199 chars, single line, non-blank."""
    if not text or not text.strip():
        raise ValueError("entry must not be blank")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the {MAX_CHARS} limit")
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text):
        raise ValueError("entry must not contain control characters")


def output_dir() -> Path:
    """Where entry.txt goes: env var first, else out/ next to this script."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return Path(env_dir)
    return Path(__file__).resolve().parent / "out"


def main() -> int:
    validate_entry(ENTRY)
    out_dir = output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    # Atomic write: temp file in the same directory, flush + fsync, then
    # replace, so the grader never sees a partial entry.
    tmp = out_dir / ".entry.txt.tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTRY + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, target)
    # Read-back check: what landed on disk must be exactly the entry.
    if target.read_text(encoding="utf-8") != ENTRY + "\n":
        raise ValueError("read-back check failed: entry.txt does not match ENTRY")
    return 0


if __name__ == "__main__":
    sys.exit(main())

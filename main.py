"""One Packet, One Genius Upgrade — make.fun entry.

The upgrade: bloom the instant-noodle seasoning packet in hot garlic oil
(tempering, the way a chef blooms spices in fat) instead of stirring it
raw into water, then toss the noodles through the brick-red, nutty oil
until every strand glistens, crackles, and tastes toasted.

Gates enforced before writing (the entry must pass all of them):
- non-empty and not only whitespace
- a single line (no newline or carriage return characters)
- at most 180 characters
- encodable as UTF-8

The program writes LINE plus a trailing newline to entry.txt inside
$MAKEFUN_OUTPUT_DIR (or /output when unset), creating the directory.
It is deterministic: no network, no randomness.
"""

import os
import sys

LINE = (
    "Bloom the seasoning packet in hot garlic oil until it foams "
    "brick-red and smells nutty, then toss the noodles through until "
    "every strand glistens, crackles, and tastes toasted."
)

MAX_CHARS = 180


def check(text):
    """Return a list of gate-failure reasons for text (empty means pass)."""
    reasons = []
    if not text:
        reasons.append("empty")
    if text and not text.strip():
        reasons.append("only whitespace")
    if "\n" in text or "\r" in text:
        reasons.append("not a single line")
    if len(text) > MAX_CHARS:
        reasons.append(f"too long: {len(text)} chars > {MAX_CHARS}")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        reasons.append(f"not UTF-8 encodable: {exc}")
    return reasons


def main():
    reasons = check(LINE)
    if reasons:
        print("gate failure: " + "; ".join(reasons), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    print(f"wrote {path} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

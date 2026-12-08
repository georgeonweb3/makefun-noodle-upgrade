"""One Packet, One Genius Upgrade — make.fun entry.

The upgrade: bloom the instant-noodle seasoning packet in hot garlic oil
(tempering, the way a chef blooms spices in fat) instead of stirring it
raw into water, then toss the noodles through the brick-red, nutty oil
until every strand glistens, crackles, and tastes toasted.

Gates enforced before writing (the entry must pass all of them):
- non-empty and not only whitespace
- strict whitespace: no leading or trailing whitespace, no padded
  whitespace of any kind, and no runs of two or more spaces, so the
  shipped text is exactly the judged text (nothing is trimmed or
  collapsed silently)
- no control characters (ord < 32 or ord == 127)
- no zero-width or invisible format characters (U+200B-U+200F,
  U+202A-U+202E, U+2060, U+FEFF)
- no line or paragraph separators (U+2028, U+2029)
- a single line (no newline or carriage return)
- at most 180 characters
- encodable as UTF-8

These gates exist so what is written to entry.txt is byte-for-byte the
sentence that was judged: invisible padding, zero-width characters, or
embedded separators would otherwise change the judged text without
changing how it reads.

The program writes LINE plus a trailing newline to entry.txt inside
$MAKEFUN_OUTPUT_DIR (or /output when unset), creating the directory.
It is deterministic: no network, no randomness.
"""

import os
import sys
import unicodedata

LINE = (
    "Bloom the seasoning packet in hot garlic oil until it foams "
    "brick-red and smells nutty, then toss the noodles through until "
    "every strand glistens, crackles, and tastes toasted."
)

MAX_CHARS = 180

ZERO_WIDTH = set(range(0x200B, 0x2010)) | set(range(0x202A, 0x202F)) | {0x2060, 0xFEFF}
SEPARATORS = {0x2028, 0x2029}


def check(text):
    """Return a list of gate-failure reasons for text (empty means pass).

    Validation is strict and never normalises the input: padded
    whitespace, multiple spaces, control characters, zero-width
    characters, and line separators all fail loudly instead of being
    silently cleaned, so the text that ships is exactly the text
    that was judged.
    """
    reasons = []
    if not text:
        reasons.append("empty")
    if text and not text.strip():
        reasons.append("only whitespace")
    if text != text.strip():
        reasons.append("leading or trailing whitespace")
    if "  " in text:
        reasons.append("multiple consecutive spaces")
    for ch in text:
        code = ord(ch)
        if code < 32 or code == 127:
            reasons.append(f"control character: U+{code:04X}")
            break
        if code in ZERO_WIDTH:
            reasons.append(f"zero-width character: U+{code:04X}")
            break
        if code in SEPARATORS:
            reasons.append(f"line separator: U+{code:04X}")
            break
        if unicodedata.category(ch) == "Cf":
            reasons.append(f"invisible format character: U+{code:04X}")
            break
        if ch.isspace() and ch != " ":
            reasons.append(f"non-space whitespace: U+{code:04X}")
            break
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

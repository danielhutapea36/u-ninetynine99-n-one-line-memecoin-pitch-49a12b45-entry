#!/usr/bin/env python3
"""One-Line Memecoin Pitch — make.fun entry program.

Writes one deadpan pitch sentence for an invented memecoin to
/output/entry.txt, then validates the competition gate (UTF-8 text,
1 to 160 characters, one line, no control characters) and proves
the write with a byte-level read-back check.

The coin: SpamFolder. Every crypto user knows the spam folder: the
place where airdrop announcements go to die. Each one arrived
promising the recipient had already won something, and each one was
exactly as worthless as the folder it landed in. The pitch sells
that with a completely straight face — a real pitch cadence, an
absurd premise delivered seriously — and the name and the line need
each other: the folder is the coin, and the coin is the folder.
"""

import hashlib
import os
import sys

SENTENCE = (
    "SpamFolder is a memecoin where your airdrops go to die, "
    "and every one of them promised you had already won."
)

MIN_CHARS = 1
MAX_CHARS = 160


def entry_text():
    """Return the single pitch sentence for this entry."""
    return SENTENCE


def check_gate(text):
    """Validate the competition gate; return a list of violations."""
    problems = []
    if not isinstance(text, str):
        return ["entry is not text"]
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(
            "length %d outside %d-%d characters" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        problems.append("entry is only whitespace")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("entry spans more than one line")
    if any(ord(ch) < 32 and ch not in ("\t",) for ch in text):
        problems.append("control character present")
    if not any(ch.isalpha() for ch in text):
        problems.append("entry holds no letters")
    if text and text[-1] not in ".!?":
        problems.append("entry does not end with terminal punctuation")
    return problems


def write_entry(output_dir):
    """Write entry.txt, validate the gate, and read the bytes back."""
    text = entry_text()
    problems = check_gate(text)
    if problems:
        for problem in problems:
            print("gate violation: %s" % problem, file=sys.stderr)
        return 1
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    data = text.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        read_back = handle.read()
    if read_back != data:
        print("read-back mismatch: bytes on disk differ", file=sys.stderr)
        return 1
    digest = hashlib.sha256(read_back).hexdigest()
    print("wrote %s (%d chars, %d bytes)" % (path, len(text), len(data)))
    print("sha256: %s" % digest)
    return 0


def run_self_tests():
    """Exercise the gate against valid and invalid fixtures."""
    cases = [
        ("", ["length 0 outside 1-160 characters", "entry is only whitespace",
              "entry holds no letters"]),
        ("   ", ["entry is only whitespace", "leading or trailing whitespace",
                 "entry holds no letters",
                 "entry does not end with terminal punctuation"]),
        ("x" * 161, ["length 161 outside 1-160 characters",
                     "entry does not end with terminal punctuation"]),
        ("x" * 159 + ".", []),
        ("Two lines\none pitch.", ["entry spans more than one line",
                                    "control character present"]),
        ("Bad\x01char.", ["control character present"]),
        ("No terminal punctuation", ["entry does not end with terminal punctuation"]),
        ("12345.", ["entry holds no letters"]),
        (" Trailing space.", ["leading or trailing whitespace"]),
        (SENTENCE, []),
        ("z.", []),
    ]
    passed = 0
    for text, expected in cases:
        got = check_gate(text)
        if got == expected:
            passed += 1
        else:
            print("FAIL %r: expected %r, got %r" % (text[:40], expected, got))
    print("%d/%d self-tests passed" % (passed, len(cases)))
    return 0 if passed == len(cases) else 1


def main(argv):
    if "--self-test" in argv:
        return run_self_tests()
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return write_entry(output_dir)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

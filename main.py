"""One Line, One Whole Story.

Writes one line holding a complete tiny story to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

The story is the curated tournament winner (10 Dec 2026, 29 candidates,
two-direction pairwise duels against the official judge rubric, 4 shadow
opponents, trimming test): a father opens his late mother's recipe box,
finds every card blank except one that reads "you already know it by
heart". Character, turn and an ending that lands, in 124 characters.

Pure Python stdlib. No network, no LLM, no randomness at runtime: the line
is a fixed constant, so every run is byte-identical. Stdout carries only
the line. Stderr is used only in explicit debug mode (MAKEFUN_DEBUG=1) or
on a validation failure.
"""

import os
import re
import sys

STORY = (
    "When Grandma died, Dad opened her recipe box and found every card "
    "blank, except one that read: you already know it by heart."
)

# Blacklist from the merged strategy: LLM-metaphor nouns, emotion
# abstractions, perception verbs, cliche names. Word-boundary matched.
BLACKLIST = [
    "lighthouse", "storm", "echo", "shadow", "ghost", "ash", "horizon",
    "compass", "grief", "loneliness", "memory", "silence", "forgiveness",
    "eternity", "realized", "noticed", "knew", "understood", "felt",
    "elara", "vance", "thorne", "lyra", "kael", "julian mercer",
]


def _debug(message):
    if os.environ.get("MAKEFUN_DEBUG") == "1":
        sys.stderr.write("[debug] " + message + "\n")


def validate(story):
    """Hard validator: the gate the sealed scorer enforces, plus the brief."""
    if not story or not story.strip():
        raise ValueError("story is empty")
    if not 1 <= len(story) <= 240:
        raise ValueError("story outside 1-240 characters: %d" % len(story))
    if "\n" in story or "\r" in story:
        raise ValueError("story must be exactly one line")
    if story != story.strip():
        raise ValueError("story has leading or trailing whitespace")
    if story != story.encode("utf-8").decode("utf-8"):
        raise ValueError("story is not valid UTF-8")
    if any(ord(ch) > 127 for ch in story):
        raise ValueError("story must be plain ASCII punctuation")
    if not 120 <= len(story) <= 175:
        raise ValueError("story outside target 120-175 characters: %d"
                         % len(story))
    lowered = story.lower()
    for term in BLACKLIST:
        if re.search(r"\b" + re.escape(term) + r"\b", lowered):
            raise ValueError("blacklisted term present: %s" % term)
    return True


def main():
    _debug("story: %r (%d chars)" % (STORY, len(STORY)))
    validate(STORY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(STORY + "\n")
    sys.stdout.write(STORY + "\n")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as exc:
        sys.stderr.write("error: %s\n" % exc)
        raise SystemExit(1)

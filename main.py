#!/usr/bin/env python3
"""One Line, 2027 -- a single bold sentence about AI.

The competition gate requires /output/entry.txt to be UTF-8 text of
1 to 200 characters, not only white space.  This program holds one
finished sentence, validates it against every rule that matters
(length, single sentence, on-topic, no hedging, no market talk),
resolves the output location from the environment, writes the
sentence byte-for-byte, then reads it back and verifies it.

No network access and no third-party packages are used.
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# The entry: one sharp, specific, repeatable claim about AI in 2027.
# It stakes a cultural prediction -- that human authorship becomes a
# quaint, slow novelty -- rather than hedging about capabilities.
SENTENCE = (
    'By late 2027, AI will make "human-written" sound like '
    '"hand-cranked": charming, slow, and nobody\'s first choice.'
)

MIN_CHARS = 1
MAX_CHARS = 200
REQUIRED_YEAR = "2027"
REQUIRED_TOPIC = "AI"

# Subjects this entry must stay away from entirely.
FORBIDDEN_TERMS = (
    "bitcoin",
    "btc",
    "crypto",
    "gold",
    "price",
    "prices",
    "market",
    "stock",
    "dollar",
    "dollars",
    "$",
)

# Words that would soften the claim into a forecast memo.
HEDGING_TERMS = (
    "maybe",
    "might",
    "could possibly",
    "perhaps",
    "probably",
    "likely",
    "i think",
    "in my opinion",
    "it is possible",
    "somewhat",
)

# Sentence-ending punctuation; exactly one, at the very end.
TERMINATORS = ".!?"


class EntryError(ValueError):
    """Raised when the sentence fails any validation rule."""


@dataclass(frozen=True)
class Report:
    """Facts about the validated sentence, for the final log line."""

    text: str
    char_count: int
    byte_count: int
    word_count: int
    sha256: str


def check_length(text: str) -> None:
    """Enforce the gate's 1..200 character window."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise EntryError(
            f"length {len(text)} outside {MIN_CHARS}..{MAX_CHARS} characters"
        )


def check_not_blank(text: str) -> None:
    """Reject empty or whitespace-only text, as the gate does."""
    if not text.strip():
        raise EntryError("entry is only white space")
    if text != text.strip():
        raise EntryError("entry has leading or trailing white space")


def check_single_sentence(text: str) -> None:
    """Require exactly one sentence, ending in one terminator."""
    if text[-1] not in TERMINATORS:
        raise EntryError("entry must end with sentence punctuation")
    body = text[:-1]
    stray = [ch for ch in body if ch in TERMINATORS]
    if stray:
        raise EntryError(f"entry contains extra terminators: {stray!r}")
    if "\n" in text or "\r" in text or "\t" in text:
        raise EntryError("entry must be a single line without tabs")
    if "  " in text:
        raise EntryError("entry contains a double space")


def check_typography(text: str) -> None:
    """Reject control characters and unbalanced quotation marks.

    The sentence leans on two quoted labels for its twist, so a
    dropped quote would blunt it; control characters have no place
    in a one-line entry at all.
    """
    controls = [ch for ch in text if ord(ch) < 0x20 or ord(ch) == 0x7F]
    if controls:
        raise EntryError(f"entry contains control characters: {controls!r}")
    if text.count('"') % 2 != 0:
        raise EntryError("entry has unbalanced double quotes")
    if text.count("(") != text.count(")"):
        raise EntryError("entry has unbalanced parentheses")


def check_topic(text: str) -> None:
    """Require the year and the AI topic to be named outright."""
    if REQUIRED_YEAR not in text:
        raise EntryError(f"entry must mention {REQUIRED_YEAR}")
    if not re.search(r"\bAI\b", text):
        raise EntryError("entry must mention AI explicitly")


def check_forbidden(text: str) -> None:
    """Keep the sentence purely about AI: no markets, no prices."""
    lowered = text.lower()
    for term in FORBIDDEN_TERMS:
        if term in lowered:
            raise EntryError(f"entry contains forbidden term {term!r}")


def check_no_hedging(text: str) -> None:
    """A bold call carries no hedging or throat-clearing."""
    lowered = text.lower()
    for term in HEDGING_TERMS:
        if term in lowered:
            raise EntryError(f"entry hedges with {term!r}")


def check_utf8(text: str) -> bytes:
    """Encode as UTF-8 and confirm the round trip is lossless."""
    try:
        encoded = text.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:  # pragma: no cover - defensive
        raise EntryError(f"entry is not encodable as UTF-8: {exc}") from exc
    if encoded.decode("utf-8") != text:
        raise EntryError("UTF-8 round trip changed the entry")
    return encoded


def validate(text: str) -> Report:
    """Run every check and summarise the sentence that passed."""
    check_not_blank(text)
    check_length(text)
    check_single_sentence(text)
    check_typography(text)
    check_topic(text)
    check_forbidden(text)
    check_no_hedging(text)
    encoded = check_utf8(text)
    return Report(
        text=text,
        char_count=len(text),
        byte_count=len(encoded),
        word_count=len(text.split()),
        sha256=hashlib.sha256(encoded).hexdigest(),
    )


def resolve_output_path() -> Path:
    """Pick the destination, honouring the grader's environment.

    Order: $MAKEFUN_OUTPUT_DIR/entry.txt, then $MAKEFUN_OUTPUT as a
    file or directory, then /output/entry.txt when /output exists,
    and finally ./output/entry.txt for a plain local run.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if output_dir:
        return Path(output_dir) / "entry.txt"

    output = os.environ.get("MAKEFUN_OUTPUT", "").strip()
    if output:
        candidate = Path(output)
        if candidate.is_dir() or output.endswith(("/", os.sep)):
            return candidate / "entry.txt"
        return candidate

    if Path("/output").is_dir():
        return Path("/output/entry.txt")

    return Path.cwd() / "output" / "entry.txt"


def write_and_verify(path: Path, text: str) -> None:
    """Write the sentence atomically, then read it back byte-for-byte.

    The bytes land in a sibling temporary file first and are moved
    into place with os.replace, so a reader never sees a partial
    entry and a failed write leaves any previous file untouched.
    """
    expected = text.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        with temporary.open("wb") as handle:
            handle.write(expected)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    actual = path.read_bytes()
    if actual != expected:
        raise EntryError(
            f"read-back mismatch at {path}: wrote {len(expected)} bytes, "
            f"read {len(actual)} bytes"
        )
    # The bytes on disk must also decode to the same sentence.
    if actual.decode("utf-8") != text:
        raise EntryError(f"read-back text mismatch at {path}")


def main(argv: list[str] | None = None) -> int:
    """Validate the sentence, write it out, and report the result."""
    del argv  # The entry takes no arguments; the sentence is fixed.
    try:
        report = validate(SENTENCE)
        destination = resolve_output_path()
        write_and_verify(destination, report.text)
    except (EntryError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        f"wrote {destination} "
        f"({report.char_count} chars, {report.byte_count} bytes, "
        f"{report.word_count} words, sha256={report.sha256})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

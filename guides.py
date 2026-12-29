"""Loads the troubleshooting guides and finds the ones that match a ticket."""

import re
from pathlib import Path

FOLDER = Path(__file__).parent / "guides"
SKIP = {"the", "and", "for", "that", "this", "with", "when", "have", "has", "was",
        "are", "not", "but", "you", "your", "can", "will", "after", "from", "its",
        "it", "is", "my", "to", "a", "an", "of", "on", "in", "or", "i", "if"}


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in SKIP}


def load():
    """Return every guide as {name: text}."""
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(FOLDER.glob("*.md"))}


def search(ticket, limit=3):
    """Score each guide by how many words it shares with the ticket."""
    ticket_words = words(ticket)
    scored = [(len(ticket_words & words(text)), name, text) for name, text in load().items()]
    scored = [s for s in scored if s[0] > 0]
    scored.sort(key=lambda s: (-s[0], s[1]))
    return {name: text for _, name, text in scored[:limit]}

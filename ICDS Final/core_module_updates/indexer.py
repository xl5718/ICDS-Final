"""
indexer.py
==========
Search index and Shakespeare sonnet helper for the chat project.

Improvements over the starter version
-------------------------------------
1. Case-insensitive and punctuation-insensitive search.
2. Safer file handling with context managers.
3. Helpful error messages when AllSonnets.txt or roman.txt.pk is missing.
4. Robust sonnet lookup for valid poem numbers.

The public classes `Index` and `PIndex` are preserved so the existing server can
continue using `indexer.Index(name)` and `indexer.PIndex("AllSonnets.txt")`.
"""

from __future__ import annotations

import pickle
import re
from pathlib import Path
from typing import Dict, List, Tuple

TOKEN_RE = re.compile(r"[A-Za-z0-9']+")


def normalize_tokens(text: str) -> List[str]:
    """Convert text into searchable lowercase tokens.

    This lets users search for ``Love``, ``love,`` or ``LOVE`` and still find the
    same messages/poem lines. It is a small change that makes the search feature
    feel much more polished in the GUI demo.
    """
    return [token.lower() for token in TOKEN_RE.findall(text)]


class Index:
    """In-memory inverted index for chat history."""

    def __init__(self, name: str):
        self.name = name
        self.msgs: List[str] = []
        self.index: Dict[str, List[int]] = {}
        self.total_msgs = 0
        self.total_words = 0

    def get_total_words(self) -> int:
        return self.total_words

    def get_msg_size(self) -> int:
        return self.total_msgs

    def get_msg(self, n: int) -> str:
        return self.msgs[n]

    def add_msg(self, m: str) -> None:
        self.msgs.append(m)
        self.total_msgs += 1

    def add_msg_and_index(self, m: str) -> None:
        self.add_msg(m)
        self.indexing(m, self.total_msgs - 1)

    def indexing(self, m: str, line_no: int) -> None:
        words = normalize_tokens(m)
        self.total_words += len(words)
        for word in words:
            self.index.setdefault(word, []).append(line_no)

    def search(self, term: str) -> List[Tuple[int, str]]:
        """Search for a term and return ``(line_number, message)`` pairs."""
        tokens = normalize_tokens(term)
        if not tokens:
            return []

        # For a multi-word search, return messages containing all tokens.
        matching_sets = []
        for token in tokens:
            matching_sets.append(set(self.index.get(token, [])))
        if not matching_sets:
            return []

        matched_lines = set.intersection(*matching_sets)
        return [(i, self.msgs[i]) for i in sorted(matched_lines)]


class PIndex(Index):
    """Poem index specialized for Shakespeare's sonnets."""

    def __init__(self, name: str, roman_map_path: str = "roman.txt.pk"):
        super().__init__(name)
        self.name_path = Path(name)
        self.roman_map_path = Path(roman_map_path)
        self.int2roman = self._load_roman_map()
        self.load_poems()

    def _load_roman_map(self) -> Dict[int, str]:
        """Load integer-to-Roman mapping used by the sonnet headings."""
        if not self.roman_map_path.exists():
            raise FileNotFoundError(
                f"Missing {self.roman_map_path}. Generate it before using poem search."
            )
        with self.roman_map_path.open("rb") as roman_int_f:
            return pickle.load(roman_int_f)

    def load_poems(self) -> None:
        """Load and index the poem text file line by line."""
        if not self.name_path.exists():
            raise FileNotFoundError(f"Missing poem file: {self.name_path}")
        with self.name_path.open("r", encoding="utf-8") as f:
            for line in f:
                self.add_msg_and_index(line.rstrip("\n"))

    def get_poem(self, p: int | str) -> List[str]:
        """Return the full sonnet whose number is ``p``.

        Args:
            p: Sonnet number. Strings are accepted because server requests arrive
               from JSON as text.

        Returns:
            A list of poem lines. An empty list means the requested sonnet does
            not exist or the input is invalid.
        """
        try:
            number = int(p)
        except (TypeError, ValueError):
            return []

        if number not in self.int2roman:
            return []

        p_str = self.int2roman[number] + "."
        p_next_str = self.int2roman.get(number + 1, "") + "."

        temp = self.search(p_str)
        if not temp:
            return []
        go_line = temp[0][0]

        poem: List[str] = []
        while go_line < self.get_msg_size():
            this_line = self.get_msg(go_line)
            if p_next_str != "." and go_line != temp[0][0] and this_line == p_next_str:
                break
            poem.append(this_line)
            go_line += 1
        return poem


if __name__ == "__main__":
    sonnets = PIndex("AllSonnets.txt")
    print("\n".join(sonnets.get_poem(18)))
    print(sonnets.search("summer"))

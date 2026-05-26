from __future__ import annotations

from dataclasses import dataclass

from src.domain.graph.value_objects.types import WordIdx, SenseKey, OdourVector


@dataclass
class LeskDictionary:
    """
    The integer-indexed dictionary that powers the ExtLesk algorithm.
    Built once from WordNet before the simulation starts.
    Read-only during the entire simulation - never modified.

    Why integer indices?
    --------------------
    By mapping every word to a unique integer and sorting the resulting arrays,
    we reduce the overlap computation to a sorted-list intersection in O(m) time
    (where m > n are the lengths of the two definition vectors).

    Fields
    ------
    word_to_index
        Maps every unique word found in any WordNet sense definition to its
        integer index.
        e.g. {"tree": 90, "kind": 14, "evergreen": 34, "some": 123, ...}

    sense_vectors
        Maps each WordNet sense key to its pre-computed, sorted OdourVector.
        This is the expanded ExtLesk vector (hyponyms, hypernyms, meronyms, etc.)
        following Banerjee & Pedersen 2002.
        e.g. {"refer%2:38:00::": (3, 14, 34, 90, 101, 123), ...}
    """

    word_to_index : dict[str, WordIdx]           # "tree" => 90
    sense_vectors : dict[SenseKey, OdourVector]  # "refer%2:38:00::" => (3, 14, ...)

from __future__ import annotations

from dataclasses import dataclass

from src.domain.graph.value_objects.types import WordIdx, SenseKey, OdourVector


@dataclass
class LeskDictionary:
    """Integer-indexed ExtLesk dictionary; read-only during simulation."""

    word_to_index : dict[str, WordIdx]           # "tree" => 90
    sense_vectors : dict[SenseKey, OdourVector]  # "refer%2:38:00::" => (3, 14, ...)

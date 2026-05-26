from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.corpus.value_objects.word_instance import WordInstance


@dataclass(frozen=True)
class Sentence:
    """One corpus sentence; stores only ambiguous word instances."""

    sentence_id : str
    instances   : tuple[WordInstance, ...] = field(default_factory=tuple)

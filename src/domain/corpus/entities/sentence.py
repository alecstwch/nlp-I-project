from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.corpus.value_objects.word_instance import WordInstance


@dataclass(frozen=True)
class Sentence:
    """
    One sentence from the corpus.

    A sentence may contain plain tokens (not to be disambiguated) and
    WordInstance tokens (to be disambiguated).  Only `instances` is
    needed by the algorithm; `sentence_id` is kept for traceability.

    Fields
    ------
    sentence_id
        The SemEval sentence identifier, e.g. "d001.s001".

    instances
        All ambiguous word tokens in this sentence, in order.
        Plain tokens (non-instance words) are not stored here.
    """

    sentence_id : str
    instances   : tuple[WordInstance, ...] = field(default_factory=tuple)

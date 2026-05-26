from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.corpus.entities.sentence import Sentence
from src.domain.corpus.value_objects.word_instance import WordInstance
from src.domain.graph.value_objects.types import InstanceId, SenseKey


@dataclass(frozen=True)
class Document:
    """
    One text document from the SemEval 2007 Task 7 corpus.

    The corpus contains 5 documents from different domains.  Each
    document is processed independently by the ACA (one WSD graph
    per document).

    Fields
    ------
    doc_id
        The SemEval document identifier, e.g. "d001".

    sentences
        All sentences in this document, in order.

    gold_senses
        The gold-standard annotations loaded from the .ans file.
        Maps instance_id => sense_key.
        e.g. {"d001.s001.t001": "editorial%1:10:00::"}
        Empty dict if no gold standard is available.
    """

    doc_id    : str
    sentences : tuple[Sentence, ...]
    gold_senses : dict[InstanceId, SenseKey] = field(default_factory=dict)

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    def all_instances(self) -> list[WordInstance]:
        """Return every WordInstance in the document, in order."""
        result: list[WordInstance] = []
        for sentence in self.sentences:
            result.extend(sentence.instances)
        return result

    def instance_count(self) -> int:
        """Total number of ambiguous word instances in this document."""
        return sum(len(s.instances) for s in self.sentences)

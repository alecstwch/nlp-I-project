from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.corpus.entities.sentence import Sentence
from src.domain.corpus.value_objects.word_instance import WordInstance
from src.domain.graph.value_objects.types import InstanceId, SenseKey


@dataclass(frozen=True)
class Document:
    """One SemEval document with sentences, instances, and gold labels."""

    doc_id    : str
    sentences : tuple[Sentence, ...]
    gold_senses : dict[InstanceId, SenseKey] = field(default_factory=dict)

    # Convenience helpers

    def all_instances(self) -> list[WordInstance]:
        """Return every WordInstance in the document, in order."""
        result: list[WordInstance] = []
        for sentence in self.sentences:
            result.extend(sentence.instances)
        return result

    def instance_count(self) -> int:
        """Total number of ambiguous word instances in this document."""
        return sum(len(s.instances) for s in self.sentences)

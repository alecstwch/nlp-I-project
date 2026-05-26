from __future__ import annotations

from abc import ABC, abstractmethod

from src.domain.corpus.entities.document import Document


class CorpusRepository(ABC):
    """
    Port (abstract interface) for loading corpus documents.

    The domain depends only on this abstract class.
    The concrete implementation lives in infrastructure/corpus/semeval/.
    """

    @abstractmethod
    def load_documents(self) -> list[Document]:
        """Load and return all documents from the corpus."""
        ...

    @abstractmethod
    def load_gold_senses(self) -> dict[str, str]:
        """
        Load the gold-standard sense assignments.

        Returns a flat dict mapping instance_id => sense_key
        across all documents.
        """
        ...

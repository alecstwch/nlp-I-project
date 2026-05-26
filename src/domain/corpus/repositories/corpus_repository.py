from __future__ import annotations

from abc import ABC, abstractmethod

from src.domain.corpus.entities.document import Document


class CorpusRepository(ABC):
    """Abstract interface for loading corpus documents."""

    @abstractmethod
    def load_documents(self) -> list[Document]:
        """Load and return all documents from the corpus."""
        ...

    @abstractmethod
    def load_gold_senses(self) -> dict[str, str]:
        """Return instance_id => sense_key gold assignments."""
        ...

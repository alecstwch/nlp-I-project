from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from src.domain.graph.entities.node import Node
from src.domain.graph.value_objects.node_type import NodeType
from src.domain.graph.value_objects.types import OdourVector, SenseKey, PosTag

# TYPE_CHECKING guard prevents circular imports at runtime.
if TYPE_CHECKING:
    from src.domain.graph.entities.word_node import WordNode
    from src.domain.ant_colony.entities.ant import Ant


@dataclass(eq=False, kw_only=True)
class NestNode(Node):
    """Node for one word sense; produces ants and accumulates energy."""

    sense_key        : SenseKey     # WordNet sense key, e.g. "refer%2:38:00::"
    lemma            : str          # dictionary form,   e.g. "refer"
    pos              : PosTag       # part-of-speech:    "n" | "v" | "a" | "r"

    # The ant odour for this nest - a sorted tuple of integer word indices.
    definition_vector : OdourVector

    # Parent WordNode; set by the graph builder after construction.
    word_node : WordNode | None = None

    # Ants currently alive that were born in this nest.
    living_ants : list[Ant] = field(default_factory=list)

    # Validation

    def __post_init__(self) -> None:
        if self.node_type != NodeType.NEST:
            raise ValueError(
                f"NestNode must be created with node_type=NodeType.NEST, "
                f"got {self.node_type!r}.  Fix: NestNode(node_type=NodeType.NEST, ...)"
            )

    # Domain helpers

    def enemy_nests(self) -> list[NestNode]:
        """Return all other senses of the same word (enemy nests)."""
        if self.word_node is None:
            return []
        return [n for n in self.word_node.nests if n is not self]

    def is_enemy_of(self, other: NestNode) -> bool:
        """True when `other` is a different sense of the same word."""
        return other is not self and self.word_node is not None and other.word_node is self.word_node

    def __repr__(self) -> str:
        return (
            f"NestNode(id={self.node_id!r}, sense={self.sense_key!r}, "
            f"energy={self.energy:.2f}, ants={len(self.living_ants)})"
        )

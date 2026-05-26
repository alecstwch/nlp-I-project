from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from src.domain.graph.entities.node import Node
from src.domain.graph.value_objects.node_type import NodeType
from src.domain.graph.value_objects.types import InstanceId, PosTag

# TYPE_CHECKING guard prevents circular import between WordNode and NestNode.
if TYPE_CHECKING:
    from src.domain.graph.entities.nest_node import NestNode


@dataclass(eq=False, kw_only=True)
class WordNode(Node):
    """Node for one ambiguous word instance; children are its NestNodes."""

    lemma       : str          # dictionary form,   e.g. "refer"
    pos         : PosTag       # part-of-speech:    "n" | "v" | "a" | "r"
    instance_id : InstanceId   # SemEval id,        e.g. "d001.s001.t003"

    # All possible senses; populated by the graph builder.
    nests : list[NestNode] = field(default_factory=list)

    # Validation

    def __post_init__(self) -> None:
        if self.node_type != NodeType.WORD:
            raise ValueError(
                f"WordNode must be created with node_type=NodeType.WORD, "
                f"got {self.node_type!r}.  Fix: WordNode(node_type=NodeType.WORD, ...)"
            )

    # Domain helpers

    def get_winning_nest(self) -> NestNode | None:
        """Return the nest with the highest energy (the predicted sense)."""
        if not self.nests:
            return None
        return max(self.nests, key=lambda n: n.energy)

    def __repr__(self) -> str:
        return (
            f"WordNode(id={self.node_id!r}, lemma={self.lemma!r}, "
            f"pos={self.pos!r}, senses={len(self.nests)})"
        )

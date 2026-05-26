from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from src.domain.graph.entities.node import Node
from src.domain.graph.value_objects.node_type import NodeType
from src.domain.graph.value_objects.types import InstanceId, PosTag

# TYPE_CHECKING guard breaks the mutual dependency:
#   WordNode.nests : list[NestNode]  and  NestNode.word_node : WordNode
if TYPE_CHECKING:
    from src.domain.graph.entities.nest_node import NestNode


@dataclass(eq=False, kw_only=True)
class WordNode(Node):
    """
    A word node anchors all possible senses (nests) of one word instance.

    Its children in the graph hierarchy are NestNode objects - one per
    sense available in WordNet for this lemma/POS combination.

    Role in WSD
    -----------
    At the end of the simulation, the winning sense for this word is
    determined by `get_winning_nest()`: the nest with the highest energy.
    `instance_id` maps that decision back to the SemEval answer format:

        d001 d001.s001.t003 refer%2:38:00::
        ^    ^               ^
        doc  instance_id     winning_nest.sense_key

    The `nests` list also enables fast enemy detection: given any NestNode
    that is a child of this WordNode, all other entries in `nests` are its
    enemies.

    kw_only=True - see NestNode for the explanation.
    """

    lemma       : str          # dictionary form,   e.g. "refer"
    pos         : PosTag       # part-of-speech:    "n" | "v" | "a" | "r"
    instance_id : InstanceId   # SemEval id,        e.g. "d001.s001.t003"

    # All possible senses for this word.  Populated by the graph builder
    # right after the WordNode is created.
    nests : list[NestNode] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def __post_init__(self) -> None:
        if self.node_type != NodeType.WORD:
            raise ValueError(
                f"WordNode must be created with node_type=NodeType.WORD, "
                f"got {self.node_type!r}.  Fix: WordNode(node_type=NodeType.WORD, ...)"
            )

    # ------------------------------------------------------------------
    # Domain helpers
    # ------------------------------------------------------------------

    def get_winning_nest(self) -> NestNode | None:
        """
        Return the nest with the highest energy - the current best sense.

        Called at the end of every cycle to build the configuration snapshot.
        In the final output this gives the WSD answer for this word instance.

        Returns None only if no senses exist (should not happen for corpus words;
        monosemous words will have exactly one nest which always wins).
        """
        if not self.nests:
            return None
        return max(self.nests, key=lambda n: n.energy)

    def __repr__(self) -> str:
        return (
            f"WordNode(id={self.node_id!r}, lemma={self.lemma!r}, "
            f"pos={self.pos!r}, senses={len(self.nests)})"
        )

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from src.domain.graph.entities.node import Node
from src.domain.graph.value_objects.node_type import NodeType
from src.domain.graph.value_objects.types import OdourVector, SenseKey, PosTag

# TYPE_CHECKING guard breaks the mutual dependency:
#   NestNode.word_node : WordNode   and   WordNode.nests : list[NestNode]
#   NestNode.living_ants : list[Ant]  and  Ant.home_nest : NestNode
if TYPE_CHECKING:
    from src.domain.graph.entities.word_node import WordNode
    from src.domain.ant_colony.entities.ant import Ant


@dataclass(eq=False, kw_only=True)
class NestNode(Node):
    """
    A nest node represents one possible sense of a word.

    Nests are the only nodes that:
      - Produce ants at the start of each cycle.
      - Hold a fixed odour = the ExtLesk definition vector of their sense.
      - Accumulate energy brought back by returning ants.

    The energy level of a nest drives both ant production (higher energy means
    higher probability of producing an ant each cycle) and is the final signal
    used to pick the winning sense: the nest with the highest energy at the end
    of the simulation is the chosen sense for its word.

    Odour immutability
    ------------------
    `definition_vector` is a `tuple` (OdourVector) - immutable by type.
    This encodes the paper's rule: "The odour of nest nodes is never modified."
    The base class `odour_vector` (a mutable list) is inherited but unused
    on nest nodes; it stays empty throughout the simulation.

    Enemy nests
    -----------
    Two nests are enemies when they are children of the same WordNode
    (i.e. they are two different senses of the same word).  An ant born
    in this nest will never build a bridge to an enemy.  The `enemy_nests()`
    method encodes this rule explicitly.

    kw_only=True
    ------------
    Because Node has fields with defaults (odour_vector, edges, ...) and
    NestNode adds required fields (sense_key, lemma, ...), all fields must be
    keyword-only to avoid the "non-default after default" dataclass error.
    """

    sense_key        : SenseKey     # WordNet sense key, e.g. "refer%2:38:00::"
    lemma            : str          # dictionary form,   e.g. "refer"
    pos              : PosTag       # part-of-speech:    "n" | "v" | "a" | "r"

    # The ant odour for this nest - a sorted tuple of integer word indices.
    definition_vector : OdourVector

    # Back-reference to the parent WordNode.
    # Set by the graph builder immediately after construction; None only
    # during the brief window between NestNode.__init__ and graph assembly.
    word_node : WordNode | None = None

    # All ants that were born in this nest and are still alive.
    # len(living_ants) is the current "ant population" of this nest.
    living_ants : list[Ant] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def __post_init__(self) -> None:
        if self.node_type != NodeType.NEST:
            raise ValueError(
                f"NestNode must be created with node_type=NodeType.NEST, "
                f"got {self.node_type!r}.  Fix: NestNode(node_type=NodeType.NEST, ...)"
            )

    # ------------------------------------------------------------------
    # Domain helpers
    # ------------------------------------------------------------------

    def enemy_nests(self) -> list[NestNode]:
        """
        Return all other senses of the same word - the enemy nests.

        An ant born here treats these nests as enemies: it will never build
        a bridge to any of them.
        """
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

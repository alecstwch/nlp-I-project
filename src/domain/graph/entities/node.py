from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from src.domain.graph.value_objects.types import NodeId, MutableOdourVector
from src.domain.graph.value_objects.node_type import NodeType

# TYPE_CHECKING guard: these imports exist only for static type checkers
# At runtime they are never executed, which breaks the
# circular dependency:  Node => Edge => Node  and  Node => Ant => Node.
if TYPE_CHECKING:
    from src.domain.graph.entities.edge import Edge
    from src.domain.ant_colony.entities.ant import Ant


@dataclass(eq=False)
class Node:
    """
    Base representation of every node in the WSD environment graph.

    There are two kinds of node:

      Plain nodes  (TEXT, SENTENCE, WORD)
          Store energy and a mutable odour vector.
          Ants pass through them, deposit odour, and collect energy.

      Nest nodes   (NEST) - see NestNode subclass
          Additionally produce ants, hold a fixed sense-definition vector,
          and are the target that returning ants head back to.

    Graph topology
    --------------
    Each node keeps its own adjacency list (`edges`).  An ant standing on
    a node can therefore read its movement options directly from
    `self.edges` without querying a global structure.

    When a bridge is created it is appended to the edges of both endpoint
    nests, so bridge traversal is handled by the same movement code as
    regular edge traversal.

    Audit trail
    -----------
    `ants_present` tracks who is on the node right now (changes as ants
    step on/off within a single cycle).

    `ants_visited_this_cycle` accumulates every ant that arrived here
    during the current cycle and is reset to [] at the start of the next
    cycle.
    """

    node_id   : NodeId    # e.g. "d001", "d001.s001", "d001.s001.t003"
    node_type : NodeType
    energy    : float     # E(N) - initialised to E0 for all nodes

    # Mutable odour vector for plain nodes (max length = LV).
    # For NestNode the relevant vector is `definition_vector` (immutable tuple);
    # this field is inherited but not written to on nest nodes.
    odour_vector : MutableOdourVector = field(default_factory=list)

    edges : list[Edge] = field(default_factory=list)

    ants_present : list[Ant] = field(default_factory=list)

    ants_visited_this_cycle : list[Ant] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Structural helpers
    # ------------------------------------------------------------------

    def neighbour_nodes(self) -> list[Node]:
        """All nodes directly reachable from here via any edge or bridge."""
        return [edge.other_node(self) for edge in self.edges]

    def get_edge_to(self, other: Node) -> Edge | None:
        """Return the edge connecting this node to `other`, or None."""
        for edge in self.edges:
            if edge.node_a is other or edge.node_b is other:
                return edge
        return None

    # ------------------------------------------------------------------
    # Identity - nodes are equal when they share the same node_id.
    # We use `is` throughout the algorithm for physical identity checks
    # (e.g. "is this my home nest?") and `==` for logical equality.
    # eq=False on the dataclass prevents Python from generating __eq__
    # based on all fields, which would cause infinite recursion through
    # the edges => node_a/node_b => edges cycle.
    # ------------------------------------------------------------------

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return NotImplemented
        return self.node_id == other.node_id

    def __hash__(self) -> int:
        return hash(self.node_id)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.node_id!r}, type={self.node_type.value}, energy={self.energy:.2f})"

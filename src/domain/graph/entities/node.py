from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from src.domain.graph.value_objects.types import NodeId, MutableOdourVector
from src.domain.graph.value_objects.node_type import NodeType

# TYPE_CHECKING guard prevents circular imports: Node/Edge/Ant cycle.
if TYPE_CHECKING:
    from src.domain.graph.entities.edge import Edge
    from src.domain.ant_colony.entities.ant import Ant


@dataclass(eq=False)
class Node:
    """Base WSD graph node; all types share energy, edges, and odour."""

    node_id   : NodeId    # e.g. "d001", "d001.s001", "d001.s001.t003"
    node_type : NodeType
    energy    : float     # E(N) - initialised to E0 for all nodes

    # Mutable odour for plain nodes (max LV); not used on NestNodes.
    odour_vector : MutableOdourVector = field(default_factory=list)

    edges : list[Edge] = field(default_factory=list)

    ants_present : list[Ant] = field(default_factory=list)

    ants_visited_this_cycle : list[Ant] = field(default_factory=list)

    # Structural helpers

    def neighbour_nodes(self) -> list[Node]:
        """All nodes directly reachable from here via any edge or bridge."""
        return [edge.other_node(self) for edge in self.edges]

    def get_edge_to(self, other: Node) -> Edge | None:
        """Return the edge connecting this node to `other`, or None."""
        for edge in self.edges:
            if edge.node_a is other or edge.node_b is other:
                return edge
        return None

    # eq=False: node identity is based on node_id only.

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return NotImplemented
        return self.node_id == other.node_id

    def __hash__(self) -> int:
        return hash(self.node_id)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.node_id!r}, type={self.node_type.value}, energy={self.energy:.2f})"

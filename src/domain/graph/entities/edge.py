from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

# TYPE_CHECKING guard breaks the mutual dependency:  Edge => Node => Edge.
if TYPE_CHECKING:
    from src.domain.graph.entities.node import Node


@dataclass(eq=False)
class Edge:
    """Structural link between two graph nodes; carries pheromone."""

    edge_id   : str
    node_a    : Node
    node_b    : Node
    pheromone : float = 0.0   # always >= 0

    def other_node(self, current: Node) -> Node:
        """Return the endpoint that is not `current`."""
        return self.node_b if self.node_a is current else self.node_a

    # eq=False: edge identity is based on edge_id only.

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Edge):
            return NotImplemented
        return self.edge_id == other.edge_id

    def __hash__(self) -> int:
        return hash(self.edge_id)

    def __repr__(self) -> str:
        return (
            f"Edge(id={self.edge_id!r}, "
            f"{self.node_a.node_id!r} <=> {self.node_b.node_id!r}, "
            f"phi={self.pheromone:.4f})"
        )

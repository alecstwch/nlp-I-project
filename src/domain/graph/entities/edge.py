from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

# TYPE_CHECKING guard breaks the mutual dependency:  Edge => Node => Edge.
if TYPE_CHECKING:
    from src.domain.graph.entities.node import Node


@dataclass(eq=False)
class Edge:
    """
    A connection between two nodes in the WSD graph.

    Regular (structural) edges are created once during graph construction and
    never removed.  They mirror the text hierarchy:

        TextNode  <=>  SentenceNode
        SentenceNode  <=>  WordNode
        WordNode  <=>  NestNode

    Pheromone
    ---------
    Every edge carries a non-negative pheromone value.
    Ants deposit pheromone when they cross an edge (both modes):
        pheromone increases by theta (a fixed deposit amount).
    At the end of every cycle pheromone evaporates:
        pheromone decreases by a fraction delta of its current value.
    Pheromone is clamped to 0.0 and never goes negative.

    See Bridge (subclass) for the dynamic edges created between nests.
    """

    edge_id   : str
    node_a    : Node
    node_b    : Node
    pheromone : float = 0.0   # always >= 0

    def other_node(self, current: Node) -> Node:
        """
        Given one endpoint of this edge, return the other.

        Used by the movement code:
            next_node = edge.other_node(ant.current_node)
        """
        return self.node_b if self.node_a is current else self.node_a

    # ------------------------------------------------------------------
    # Identity - edges are equal when they share the same edge_id.
    # eq=False prevents structural __eq__ that would recursively compare
    # the node_a / node_b fields (and their edges lists => cycle).
    # ------------------------------------------------------------------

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

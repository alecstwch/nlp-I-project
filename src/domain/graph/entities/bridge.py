from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.graph.entities.edge import Edge

# TYPE_CHECKING guard prevents circular import between Bridge and NestNode.
if TYPE_CHECKING:
    from src.domain.graph.entities.nest_node import NestNode


@dataclass(eq=False, kw_only=True)
class Bridge(Edge):
    """Dynamic edge between two NestNodes; collapses at zero pheromone."""

    nest_a : NestNode   # the ant's home nest (ant was born here)
    nest_b : NestNode   # the visited friend nest

    @property
    def has_collapsed(self) -> bool:
        """True when pheromone is zero; the bridge should be removed."""
        return self.pheromone <= 0.0

    def __repr__(self) -> str:
        return (
            f"Bridge(id={self.edge_id!r}, "
            f"{self.nest_a.node_id!r} <=> {self.nest_b.node_id!r}, "
            f"phi={self.pheromone:.4f}, collapsed={self.has_collapsed})"
        )

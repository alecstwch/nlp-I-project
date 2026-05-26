from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.graph.entities.edge import Edge

# TYPE_CHECKING guard: Bridge references NestNode, and NestNode references Edge
# (via the inherited Node.edges field).  The guard prevents a runtime cycle.
if TYPE_CHECKING:
    from src.domain.graph.entities.nest_node import NestNode


@dataclass(eq=False, kw_only=True)
class Bridge(Edge):
    """
    A dynamic edge between two NestNodes.

    Creation
    --------
    A bridge is created when a returning ant visits a node adjacent to a
    "potential friend nest" (any nest that is not an enemy of its home nest)
    and chooses to step onto that nest.  At that moment:
      1. A bridge is instantiated connecting `nest_a` (home) and `nest_b`
         (visited friend).
      2. The bridge is appended to `nest_a.edges` and `nest_b.edges` so
         that future ants can traverse it like a normal edge.
      3. The bridge is also registered in `WSDGraph.bridges` for management.

    Collapse
    --------
    At the start of each cycle, every bridge whose pheromone has reached 0
    is "collapsed" (removed from both nests' edge lists and from
    `WSDGraph.bridges`).  The property `has_collapsed` encodes this check.

    Semantics
    ---------
    A surviving bridge between nest_a and nest_b means the algorithm has
    found evidence that the two senses are semantically related: ants from
    nest_a kept reinforcing the path to nest_b and back.  Clusters of
    mutually bridged nests are called "meta-nests" in the paper.

    Implementation note
    -------------------
    `node_a` and `node_b` (inherited from Edge) point to the exact same
    objects as `nest_a` and `nest_b`.  The duplication is intentional:
      - `node_a` / `node_b` keep Bridge compatible with the generic Edge
        interface used in movement code.
      - `nest_a` / `nest_b` provide strongly-typed NestNode references for
        bridge-specific logic (creation conditions, collapse, semantics).

    kw_only=True is required because Edge has `pheromone` with a default
    value, and Bridge adds `nest_a` / `nest_b` without defaults.  Making
    all fields keyword-only avoids the "non-default after default" error
    and keeps construction calls explicit and readable.
    """

    nest_a : NestNode   # the ant's home nest (ant was born here)
    nest_b : NestNode   # the visited friend nest

    @property
    def has_collapsed(self) -> bool:
        """
        A bridge collapses when its pheromone concentration reaches zero.

        Called at the start of every cycle during the cleanup phase:
            collapsed = [b for b in graph.bridges if b.has_collapsed]
        """
        return self.pheromone <= 0.0

    def __repr__(self) -> str:
        return (
            f"Bridge(id={self.edge_id!r}, "
            f"{self.nest_a.node_id!r} <=> {self.nest_b.node_id!r}, "
            f"phi={self.pheromone:.4f}, collapsed={self.has_collapsed})"
        )

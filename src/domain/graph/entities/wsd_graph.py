from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.graph.entities.node import Node
from src.domain.graph.entities.edge import Edge
from src.domain.graph.entities.bridge import Bridge
from src.domain.graph.entities.nest_node import NestNode
from src.domain.graph.entities.word_node import WordNode
from src.domain.graph.value_objects.types import NodeId, InstanceId, SenseKey


@dataclass
class WSDGraph:
    """WSD environment graph: nodes, edges, bridges, and helper subsets."""

    text_id : str

    # All nodes by NodeId - O(1) lookup used during graph construction.
    nodes : dict[NodeId, Node] = field(default_factory=dict)

    edges : list[Edge] = field(default_factory=list)

    bridges : list[Bridge] = field(default_factory=list)

    # Fast-access subsets of `nodes`.
    nests      : list[NestNode]  = field(default_factory=list)
    word_nodes : list[WordNode]  = field(default_factory=list)

    # Traversal helpers

    def all_edges(self) -> list[Edge]:
        """Return all edges: permanent structural edges plus active bridges."""
        return self.edges + self.bridges  # type: ignore[return-value]

    # WSD output

    def get_configuration(self) -> dict[InstanceId, SenseKey]:
        """Map each word's instance_id to its highest-energy sense key."""
        configuration: dict[InstanceId, SenseKey] = {}
        for word_node in self.word_nodes:
            winning_nest = word_node.get_winning_nest()
            if winning_nest is not None:
                configuration[word_node.instance_id] = winning_nest.sense_key
        return configuration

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
    """
    The complete environment in which the Ant Colony Algorithm operates.

    Graph hierarchy
    ---------------
    The nodes form a tree that mirrors the document structure:

        TextNode
        +-- SentenceNode(s)
            +-- WordNode(s)        - one per ambiguous word instance
                +-- NestNode(s)    - one per WordNet sense of that word

    Structural edges connect each level to the next (permanent).
    Bridge edges connect pairs of NestNodes (dynamic, can collapse).

    Two edge registers
    ------------------
    `edges`   - permanent structural edges.  Never removed.
    `bridges` - dynamic bridges between nests.  Added when returning
                ants visit friend nests; removed when pheromone <= 0.

    Bridges are also stored in the `edges` list of their endpoint nests
    (for uniform traversal by movement code).  The separate `bridges`
    register exists so the cycle cleanup can iterate only bridges without
    isinstance() checks.

    Convenience lists
    -----------------
    `nests` and `word_nodes` are subsets of `nodes` kept for fast
    iteration in the hot-path cycle loops:
      - nest loop:  produce ants, evaporate pheromone, clean collapsed bridges
      - word loop:  build the configuration snapshot each cycle
    """

    text_id : str

    # All nodes by NodeId - O(1) lookup used during graph construction.
    nodes : dict[NodeId, Node] = field(default_factory=dict)

    edges : list[Edge] = field(default_factory=list)

    bridges : list[Bridge] = field(default_factory=list)

    # Fast-access subsets of `nodes`.
    nests      : list[NestNode]  = field(default_factory=list)
    word_nodes : list[WordNode]  = field(default_factory=list)

    # ------------------------------------------------------------------
    # Traversal helpers
    # ------------------------------------------------------------------

    def all_edges(self) -> list[Edge]:
        """
        All currently traversable edges: permanent structural + active bridges.

        Note: bridges already exist in nest nodes' own adjacency lists, but
        this method is used when code needs to iterate all edges globally
        (e.g. pheromone evaporation at the end of a cycle).
        """
        return self.edges + self.bridges  # type: ignore[return-value]

    # ------------------------------------------------------------------
    # WSD output
    # ------------------------------------------------------------------

    def get_configuration(self) -> dict[InstanceId, SenseKey]:
        """
        Build the current WSD configuration from the energy state of the graph.

        For each word, the winning sense is the nest whose energy is highest.
        The method returns a dict that maps every SemEval instance_id to the
        sense_key of its current best nest.

        Called at the end of every cycle; the simulation tracks the best
        configuration seen across all cycles (see SimulationState).

        Example output:
            {
              "d001.s001.t003": "refer%2:38:00::",
              "d001.s002.t001": "bank%1:14:01::",
              ...
            }
        """
        configuration: dict[InstanceId, SenseKey] = {}
        for word_node in self.word_nodes:
            winning_nest = word_node.get_winning_nest()
            if winning_nest is not None:
                configuration[word_node.instance_id] = winning_nest.sense_key
        return configuration

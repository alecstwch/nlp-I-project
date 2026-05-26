from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.ant_colony.value_objects.ant_mode import AntMode
from src.domain.graph.value_objects.types import OdourVector

# TYPE_CHECKING guard breaks the mutual dependency:
#   Ant.current_node / previous_node : Node  and  Node.ants_present : list[Ant]
#   Ant.home_nest : NestNode          and  NestNode.living_ants : list[Ant]
if TYPE_CHECKING:
    from src.domain.graph.entities.node import Node
    from src.domain.graph.entities.nest_node import NestNode


@dataclass(eq=False)
class Ant:
    """
    A virtual ant agent that explores the WSD graph.

    Lifecycle (one full simulation run)
    ------------------------------------
    1. Born at `home_nest` at the start of a cycle.
       The nest pays 1 unit of energy to produce the ant.
       The ant inherits a copy of the nest's definition_vector as its
       own `odour_vector`.

    2. EXPLORATION phase.
       The ant wanders the graph, preferring high-energy nodes and
       low-pheromone edges.  At every node visit it:
         - Deposits some of the node's odour into the node's odour vector
           (RETURN: picks up odour components and enriches the visited node)
         - Collects `Ea` units of energy from the node into `energy_carried`
         - Deposits pheromone on the edge it just crossed

    3. Cases to switch from EXPLORATION mode to RETURN mode.
       At each step the ant draws a random number.  If it is less than
       the switch probability (energy_carried / Emax), the mode switches to RETURN.
       If energy_carried == Emax, the switch is forced immediately.

    4. RETURN phase.
       The ant heads back toward `home_nest`, following high-pheromone
       edges and nodes whose odour resembles its own odour_vector.
       On the way back it may detour into a "friend nest" and create a
       Bridge between that nest and its home nest.

    5. Death.
       At the start of a new cycle, ants with lifespan_remaining == 0 are
       cleaned up.  A dying ant deposits its remaining `energy_carried` on
       whichever node it currently occupies (energy is conserved).

    Fields
    ------
    odour_vector
        Fixed copy of home_nest.definition_vector.  Set at birth, never
        changed.  The ant always "smells" like its home sense.

    previous_node
        The node the ant came from.  Prevents immediate backtracking:
        when an ant chooses its next step it skips the edge leading back
        to previous_node unless there is no other option.
        None only for a brand-new ant (no step taken yet).
    """

    ant_id            : str
    home_nest         : NestNode   # where this ant was born

    odour_vector      : OdourVector

    energy_carried    : float   # E(ant): 0.0 <= energy_carried <= Emax
    mode              : AntMode # EXPLORATION or RETURN
    lifespan_remaining: int     # decremented once per cycle; 0 => dies at cleanup
    current_node      : Node    # where the ant is right now (updated at every step)
    birth_cycle       : int     # which simulation cycle this ant was born in

    previous_node     : Node | None = None

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def is_alive(self) -> bool:
        """
        An ant is alive as long as its lifespan counter has not reached zero.

        The cleanup step at the start of each cycle removes any ant for which
        this property is False.
        """
        return self.lifespan_remaining > 0

    # ------------------------------------------------------------------
    # Identity - ants are equal when they share the same ant_id.
    # eq=False on the dataclass prevents the generated __eq__ from
    # recursively comparing current_node => edges => nodes => ants => ...
    # ------------------------------------------------------------------

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Ant):
            return NotImplemented
        return self.ant_id == other.ant_id

    def __hash__(self) -> int:
        return hash(self.ant_id)

    def __repr__(self) -> str:
        return (
            f"Ant(id={self.ant_id!r}, home={self.home_nest.node_id!r}, "
            f"mode={self.mode.name}, E={self.energy_carried:.2f}, "
            f"life={self.lifespan_remaining}, at={self.current_node.node_id!r})"
        )

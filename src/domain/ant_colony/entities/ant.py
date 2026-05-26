from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.ant_colony.value_objects.ant_mode import AntMode
from src.domain.graph.value_objects.types import OdourVector

# TYPE_CHECKING guard prevents circular imports at runtime.
if TYPE_CHECKING:
    from src.domain.graph.entities.node import Node
    from src.domain.graph.entities.nest_node import NestNode


@dataclass(eq=False)
class Ant:
    """Virtual ant; explores the graph and carries energy back to its nest."""

    ant_id            : str
    home_nest         : NestNode   # where this ant was born

    odour_vector      : OdourVector

    energy_carried    : float   # E(ant): 0.0 <= energy_carried <= Emax
    mode              : AntMode # EXPLORATION or RETURN
    lifespan_remaining: int     # decremented once per cycle; 0 => dies at cleanup
    current_node      : Node    # where the ant is right now (updated at every step)
    birth_cycle       : int     # which simulation cycle this ant was born in

    previous_node     : Node | None = None

    # Properties

    @property
    def is_alive(self) -> bool:
        """True while lifespan_remaining is above zero."""
        return self.lifespan_remaining > 0

    # eq=False: ant identity is based on ant_id only.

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

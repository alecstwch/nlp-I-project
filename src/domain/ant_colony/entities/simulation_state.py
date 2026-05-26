from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.graph.entities.wsd_graph import WSDGraph
from src.domain.ant_colony.entities.ant import Ant
from src.domain.ant_colony.value_objects.aca_parameters import ACAParameters
from src.domain.lesk.value_objects.lesk_dictionary import LeskDictionary
from src.domain.graph.value_objects.types import InstanceId, SenseKey


@dataclass
class SimulationState:
    """Mutable state for one simulation run: graph, ants, and best config."""

    graph         : WSDGraph
    parameters    : ACAParameters
    lesk_dict     : LeskDictionary

    living_ants   : list[Ant] = field(default_factory=list)
    current_cycle : int       = 0

    # Best WSD assignment across all cycles: instance_id => sense_key.
    best_configuration : dict[InstanceId, SenseKey] = field(default_factory=dict)
    best_score         : float                       = 0.0

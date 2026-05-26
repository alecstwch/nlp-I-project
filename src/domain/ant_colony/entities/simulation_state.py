from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.graph.entities.wsd_graph import WSDGraph
from src.domain.ant_colony.entities.ant import Ant
from src.domain.ant_colony.value_objects.aca_parameters import ACAParameters
from src.domain.lesk.value_objects.lesk_dictionary import LeskDictionary
from src.domain.graph.value_objects.types import InstanceId, SenseKey


@dataclass
class SimulationState:
    """
    A complete snapshot of the simulation at a specific point in time.

    Design principle
    ----------------
    Every piece of mutable state lives here, not scattered across modules.
    Holding one SimulationState object is sufficient to:
      - Resume a simulation after a pause
      - Compare two runs (different ACAParameters) objectively
      - Write a unit test that inspects any internal state after N cycles
      - Answer "What was the configuration at cycle 37?" by running to cycle 37

    Fields
    ------
    graph
        The WSD environment: all nodes, permanent edges, bridges, pheromone
        levels, energy levels, and ant occupancy.

    parameters
        The immutable ACAParameters that govern this simulation run.
        Frozen to guarantee they cannot drift mid-run.

    lesk_dict
        The ExtLesk integer dictionary built from WordNet before the simulation.
        Used in RETURN mode to score how similar a candidate node's odour is
        to the ant's own odour.

    living_ants
        All ants that are currently alive across the entire graph.
        Updated at the start of each cycle (new ants born, dead ants removed)
        and after each ant step.

    current_cycle
        Cycle counter.  Incremented at the top of the main loop.
        Range: 1 ... parameters.cac.

    best_configuration
        The WSD assignment (instance_id => sense_key) that scored highest
        on the oracle when evaluated against the SemEval gold standard.
        Updated whenever a new cycle's configuration beats `best_score`.
        This is the dict that gets written to the answer file at the end.

    best_score
        The F-score (or precision, depending on scorer) corresponding to
        `best_configuration`.  0.0 until the first configuration is evaluated.
    """

    graph         : WSDGraph
    parameters    : ACAParameters
    lesk_dict     : LeskDictionary

    living_ants   : list[Ant] = field(default_factory=list)
    current_cycle : int       = 0

    # Best WSD assignment seen across all cycles of the simulation.
    # Maps SemEval instance_id => WordNet sense_key.
    best_configuration : dict[InstanceId, SenseKey] = field(default_factory=dict)
    best_score         : float                       = 0.0

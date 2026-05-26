from __future__ import annotations

import math
import random
import uuid
from functools import lru_cache

from src.domain.ant_colony.entities.ant import Ant
from src.domain.ant_colony.entities.simulation_state import SimulationState
from src.domain.ant_colony.value_objects.ant_mode import AntMode
from src.domain.ant_colony.value_objects.aca_parameters import ACAParameters
from src.domain.graph.entities.bridge import Bridge
from src.domain.graph.entities.edge import Edge
from src.domain.graph.entities.nest_node import NestNode
from src.domain.graph.entities.node import Node
from src.domain.graph.entities.word_node import WordNode
from src.domain.graph.entities.wsd_graph import WSDGraph
from src.domain.lesk.services.ext_lesk import ext_lesk_overlap
from src.domain.lesk.value_objects.lesk_dictionary import LeskDictionary
from src.domain.graph.value_objects.types import OdourVector, MutableOdourVector


# ---------------------------------------------------------------------------
# Cached pairwise overlap -- avoids redundant computation in the global score.
# The cache is keyed by (sorted tuple of indices_a, sorted tuple of indices_b)
# which are already tuples (OdourVector).  The cache persists for the process
# lifetime; collisions across documents are harmless (same index space).
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _cached_overlap(vec_a: OdourVector, vec_b: OdourVector) -> int:
    return ext_lesk_overlap(vec_a, vec_b)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def run_simulation(state: SimulationState) -> SimulationState:
    """
    Execute the full ACA simulation and return the updated state.

    The simulation runs for `state.parameters.cac` cycles.
    After each cycle the current WSD configuration is extracted and its
    global score is computed; the best configuration is kept.

    Parameters
    ----------
    state
        Fully initialised SimulationState (graph + parameters + lesk_dict).

    Returns
    -------
    SimulationState
        The same object, mutated in-place, with `best_configuration` and
        `best_score` populated.
    """
    import time as _time
    params = state.parameters
    _t_start = _time.perf_counter()
    for _cycle in range(params.cac):
        state.current_cycle += 1
        _run_cycle(state)
        if state.current_cycle % 10 == 0:
            elapsed = _time.perf_counter() - _t_start
            print(f"  cycle {state.current_cycle}/{params.cac}  "
                  f"best={state.best_score:.0f}  "
                  f"elapsed={elapsed:.1f}s  "
                  f"ants={len(state.living_ants)}", flush=True)

    return state


# ---------------------------------------------------------------------------
# One cycle
# ---------------------------------------------------------------------------

def _run_cycle(state: SimulationState) -> None:
    params = state.parameters
    graph  = state.graph

    # ------------------------------------------------------------------
    # Step 1: Cleanup -- remove dead ants and collapsed bridges
    # ------------------------------------------------------------------
    _cleanup(state)

    # ------------------------------------------------------------------
    # Step 2: Produce ants from nests
    # ------------------------------------------------------------------
    for nest in graph.nests:
        _maybe_produce_ant(nest, state)

    # ------------------------------------------------------------------
    # Step 3: Move each ant, possibly create a bridge
    # ------------------------------------------------------------------
    for ant in list(state.living_ants):
        _move_ant(ant, state)

    # ------------------------------------------------------------------
    # Step 4: Update environment
    #   a. Evaporate pheromone on all edges
    #   b. Transfer energy from ants that are on nests (return deposit)
    # ------------------------------------------------------------------
    _evaporate_pheromone(graph, params)

    # ------------------------------------------------------------------
    # Step 5: Evaluate current configuration; track best
    # ------------------------------------------------------------------
    config = graph.get_configuration()
    score  = _global_score(config, state.lesk_dict)
    if score > state.best_score or not state.best_configuration:
        state.best_score         = score
        state.best_configuration = config

    # Reset per-cycle tracking on every node.
    for node in graph.nodes.values():
        node.ants_visited_this_cycle.clear()


# ---------------------------------------------------------------------------
# Cleanup
# ---------------------------------------------------------------------------

def _cleanup(state: SimulationState) -> None:
    graph = state.graph

    # Remove dead ants; their energy stays on the node where they die.
    alive: list[Ant] = []
    for ant in state.living_ants:
        ant.lifespan_remaining -= 1
        if ant.lifespan_remaining <= 0:
            # Deposit carried energy on current node.
            ant.current_node.energy += ant.energy_carried
            # Remove from nest's living list.
            if ant in ant.home_nest.living_ants:
                ant.home_nest.living_ants.remove(ant)
            # Remove from current node's present list.
            if ant in ant.current_node.ants_present:
                ant.current_node.ants_present.remove(ant)
        else:
            alive.append(ant)
    state.living_ants = alive

    # Collapse bridges with no pheromone.
    collapsed = [b for b in graph.bridges if b.has_collapsed]
    for bridge in collapsed:
        _remove_bridge(bridge, graph)


def _remove_bridge(bridge: Bridge, graph: WSDGraph) -> None:
    graph.bridges.remove(bridge)
    if bridge in bridge.nest_a.edges:
        bridge.nest_a.edges.remove(bridge)
    if bridge in bridge.nest_b.edges:
        bridge.nest_b.edges.remove(bridge)


# ---------------------------------------------------------------------------
# Ant production
# ---------------------------------------------------------------------------

def _maybe_produce_ant(nest: NestNode, state: SimulationState) -> None:
    """
    Each nest node N has the opportunity to produce one ant per cycle.

    Production probability (sigmoid):
        P(NA) = arctan(E(N)) / pi  +  0.5

    Cost: 1 unit of nest energy.  If energy < 1, no ant is produced.
    """
    if nest.energy < 1.0:
        return

    p_produce = math.atan(nest.energy) / math.pi + 0.5
    if random.random() > p_produce:
        return

    nest.energy -= 1.0

    ant = Ant(
        ant_id=str(uuid.uuid4()),
        home_nest=nest,
        odour_vector=nest.definition_vector,
        energy_carried=0.0,
        mode=AntMode.EXPLORATION,
        lifespan_remaining=state.parameters.omega,
        current_node=nest,
        birth_cycle=state.current_cycle,
        previous_node=None,
    )

    state.living_ants.append(ant)
    nest.living_ants.append(ant)
    nest.ants_present.append(ant)
    nest.ants_visited_this_cycle.append(ant)


# ---------------------------------------------------------------------------
# Ant movement
# ---------------------------------------------------------------------------

def _move_ant(ant: Ant, state: SimulationState) -> None:
    params = state.parameters
    graph  = state.graph

    # Determine mode switch first.
    _update_mode(ant, params)

    # Choose next node.
    neighbours = _candidate_moves(ant)
    if not neighbours:
        return  # trapped -- stay put this step

    # -------------------------------------------------------------------
    # Special case: ant is adjacent to a potential friend nest.
    # The paper says the ant can decide to step onto the friend nest
    # and build a bridge, ignoring pheromone (Evalf(A) = 0) for that edge.
    # We evaluate each candidate normally but handle nest bridging after.
    # -------------------------------------------------------------------
    next_node = _choose_next_node(ant, neighbours, params, graph)

    # Check if the chosen node is a potential friend nest.
    if (
        isinstance(next_node, NestNode)
        and not next_node.is_enemy_of(ant.home_nest)
        and next_node is not ant.home_nest
        and ant.mode == AntMode.RETURN
    ):
        _create_bridge_if_needed(ant, next_node, graph, state)

    # Cross the edge and deposit pheromone.
    edge = ant.current_node.get_edge_to(next_node)
    if edge is not None:
        edge.pheromone += params.theta

    # Update ant position.
    if ant in ant.current_node.ants_present:
        ant.current_node.ants_present.remove(ant)
    ant.previous_node = ant.current_node
    ant.current_node  = next_node
    next_node.ants_present.append(ant)
    next_node.ants_visited_this_cycle.append(ant)

    # -------------------------------------------------------------------
    # Update node state depending on mode.
    # -------------------------------------------------------------------
    if ant.mode == AntMode.EXPLORATION:
        _exploration_arrive(ant, next_node, params)
    else:
        _return_arrive(ant, next_node, params)


def _update_mode(ant: Ant, params: ACAParameters) -> None:
    """
    Switch from EXPLORATION to RETURN with probability E(ant)/Emax,
    or immediately when carrying capacity is reached.
    """
    if ant.mode == AntMode.RETURN:
        return
    p_return = ant.energy_carried / params.Emax
    if p_return >= 1.0 or random.random() < p_return:
        ant.mode = AntMode.RETURN


def _candidate_moves(ant: Ant) -> list[tuple[Node, Edge]]:
    """
    Return (neighbour_node, edge) pairs reachable from the ant's current node.

    The ant cannot immediately backtrack to the node it just came from
    (previous_node rule), unless there is no other option.
    """
    options: list[tuple[Node, Edge]] = []
    for edge in ant.current_node.edges:
        neighbour = edge.other_node(ant.current_node)
        if neighbour is ant.previous_node:
            continue
        options.append((neighbour, edge))

    # If no forward option, allow backtracking.
    if not options:
        for edge in ant.current_node.edges:
            neighbour = edge.other_node(ant.current_node)
            options.append((neighbour, edge))

    return options


def _choose_next_node(
    ant: Ant,
    candidates: list[tuple[Node, Edge]],
    params: ACAParameters,
    graph: WSDGraph,
) -> Node:
    """
    Select the next node by weighted random sampling.

    Exploration:
        Evalf(N) = E(N) / sum_of_all_node_energies
        Evalf(A) = 1 - phi(A)   [avoid high-pheromone edges]

    Return:
        Evalf(N) = ExtLesk(V(N), V(ant)) / sum_of_all_lesk_scores
        Evalf(A) = phi(A)        [follow high-pheromone edges]

    The total evaluation is Evalf(N,A) = Evalf(N) + Evalf(A).
    """
    if ant.mode == AntMode.EXPLORATION:
        return _choose_exploration(ant, candidates, graph)
    else:
        return _choose_return(ant, candidates, graph)


def _choose_exploration(
    ant: Ant,
    candidates: list[tuple[Node, Edge]],
    graph: WSDGraph,
) -> Node:
    """
    Exploration mode movement: favour high-energy nodes and low-pheromone edges.
    """
    # Normalise node energies.
    total_energy = sum(n.energy for n, _ in candidates) or 1.0
    # Max pheromone (for normalising edge evaluation).
    max_phi = max((e.pheromone for _, e in candidates), default=1.0)

    weights: list[float] = []
    for node, edge in candidates:
        eval_node = node.energy / total_energy
        eval_edge = 1.0 - (edge.pheromone / max_phi) if max_phi > 0 else 1.0
        weights.append(max(eval_node + eval_edge, 1e-10))

    return _weighted_sample(candidates, weights)[0]


def _choose_return(
    ant: Ant,
    candidates: list[tuple[Node, Edge]],
    graph: WSDGraph,
) -> Node:
    """
    Return mode movement: follow pheromone trails and nodes with similar odour.
    """
    lesk_scores: list[float] = []
    for node, _ in candidates:
        if isinstance(node, NestNode):
            vec = node.definition_vector
        else:
            vec = node.odour_vector
        score = float(ext_lesk_overlap(ant.odour_vector, vec))
        lesk_scores.append(max(score, 0.0))

    total_lesk = sum(lesk_scores) or 1.0
    max_phi = max((e.pheromone for _, e in candidates), default=1.0)

    weights: list[float] = []
    for i, (node, edge) in enumerate(candidates):
        eval_node = lesk_scores[i] / total_lesk
        eval_edge = edge.pheromone / max_phi if max_phi > 0 else 0.0
        weights.append(max(eval_node + eval_edge, 1e-10))

    return _weighted_sample(candidates, weights)[0]


def _weighted_sample(
    candidates: list[tuple[Node, Edge]],
    weights: list[float],
) -> tuple[Node, Edge]:
    """Weighted random choice from candidates."""
    total = sum(weights)
    r = random.random() * total
    cumulative = 0.0
    for (node, edge), w in zip(candidates, weights):
        cumulative += w
        if r <= cumulative:
            return node, edge
    return candidates[-1]


# ---------------------------------------------------------------------------
# Arrival actions
# ---------------------------------------------------------------------------

def _exploration_arrive(ant: Ant, node: Node, params: ACAParameters) -> None:
    """
    When an ant in EXPLORATION mode arrives on a node:
    - Collect Ea units of energy from the node (capped at Emax).
    - Deposit a fraction delta_V of its odour into the node's odour vector.
    """
    # Collect energy.
    collect = min(params.Ea, node.energy, params.Emax - ant.energy_carried)
    node.energy           = max(0.0, node.energy - collect)
    ant.energy_carried   += collect

    # Deposit odour (only on plain nodes -- not nests).
    if not isinstance(node, NestNode):
        _deposit_odour(ant, node, params)


def _return_arrive(ant: Ant, node: Node, params: ACAParameters) -> None:
    """
    When an ant in RETURN mode arrives on a node:
    - If the node is the home nest, deposit carried energy there.
    - Deposit a fraction delta_V of its odour into the node's odour vector.
    """
    if node is ant.home_nest:
        node.energy        += ant.energy_carried
        ant.energy_carried  = 0.0
        ant.mode            = AntMode.EXPLORATION

    if not isinstance(node, NestNode):
        _deposit_odour(ant, node, params)


def _deposit_odour(ant: Ant, node: Node, params: ACAParameters) -> None:
    """
    Deposit a random subset of the ant's odour vector components onto a
    plain node's odour vector.

    The paper: "ants deposit some of the components of its odour vector
    (following a uniform distribution), which will be added to or will
    replace existing components of the node's vector V(N)."

    Implementation:
    - Each component of the ant's odour is included with probability delta_V.
    - The node's vector is kept sorted and trimmed to max length LV.
    """
    if not ant.odour_vector:
        return

    # Randomly select a subset of the ant's odour indices.
    incoming: list[int] = [
        idx for idx in ant.odour_vector if random.random() < params.delta_V
    ]
    if not incoming:
        return

    # Merge with current node odour (sorted union, capped at LV).
    current: set[int] = set(node.odour_vector)
    current.update(incoming)
    node.odour_vector = sorted(current)[:params.LV]


# ---------------------------------------------------------------------------
# Bridge creation
# ---------------------------------------------------------------------------

def _create_bridge_if_needed(
    ant: Ant,
    friend_nest: NestNode,
    graph: WSDGraph,
    state: SimulationState,
) -> None:
    """
    When a returning ant chooses to step onto a potential friend nest, build
    a bridge between that nest and the ant's home nest (if one doesn't exist
    already).

    The bridge is then used by the ant to return directly home.

    Decision
    --------
    The ant evaluates the friend nest using only Evalf(N) = ExtLesk score
    (pheromone on the bridge edge is ignored: Evalf(A)=0 per the paper).
    If the friend nest scores higher than at least one other candidate,
    the ant goes there and builds a bridge.
    """
    params = state.parameters

    # Avoid duplicate bridges.
    for existing in graph.bridges:
        if (
            (existing.nest_a is ant.home_nest and existing.nest_b is friend_nest)
            or (existing.nest_a is friend_nest and existing.nest_b is ant.home_nest)
        ):
            return  # bridge already exists

    # Compute similarity between friend nest and ant's home nest.
    similarity = ext_lesk_overlap(
        ant.home_nest.definition_vector,
        friend_nest.definition_vector,
    )
    if similarity == 0:
        return  # no semantic relation -- no bridge

    # Create bridge.
    bridge = Bridge(
        edge_id=f"bridge_{ant.home_nest.node_id}__{friend_nest.node_id}",
        node_a=ant.home_nest,
        node_b=friend_nest,
        pheromone=params.theta,  # initial pheromone deposit by this ant
        nest_a=ant.home_nest,
        nest_b=friend_nest,
    )
    ant.home_nest.edges.append(bridge)
    friend_nest.edges.append(bridge)
    graph.bridges.append(bridge)


# ---------------------------------------------------------------------------
# Pheromone evaporation
# ---------------------------------------------------------------------------

def _evaporate_pheromone(graph: WSDGraph, params: ACAParameters) -> None:
    """
    At the end of each cycle, reduce pheromone on all edges by factor (1-delta).
    Pheromone is clamped to 0.
    """
    for edge in graph.all_edges():
        edge.pheromone = max(0.0, edge.pheromone * (1.0 - params.delta))


# ---------------------------------------------------------------------------
# Global score (fitness function)
# ---------------------------------------------------------------------------

def _global_score(
    config: dict[str, str],
    lesk_dict: LeskDictionary,
) -> float:
    """
    Compute the global WSD fitness score for a configuration.

    Score(C) = sum_{i=1}^{m} sum_{j=i+1}^{m} ExtLesk(sense_i, sense_j)

    This is the objective function described in Section 4.1 of the paper.
    It is O(m^2) in the number of ambiguous words.
    Pairwise overlaps are memoised via _cached_overlap to avoid redundant
    computation across cycles (the configuration changes slowly).
    """
    sense_keys = list(config.values())
    total = 0.0
    for i in range(len(sense_keys)):
        vec_i = lesk_dict.sense_vectors.get(sense_keys[i], ())
        for j in range(i + 1, len(sense_keys)):
            vec_j = lesk_dict.sense_vectors.get(sense_keys[j], ())
            total += _cached_overlap(vec_i, vec_j)
    return total

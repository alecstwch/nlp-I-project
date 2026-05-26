from dataclasses import dataclass


@dataclass(frozen=True)
class ACAParameters:
    """
    All tunable parameters of the Ant Colony Algorithm in one immutable object.

    frozen=True means that once created, no field can be changed.
    This enforces the invariant: parameters must not drift mid-simulation.

    """

    # -----------------------------------------------------------------------
    # Energy model (paper Table 2)
    # -----------------------------------------------------------------------

    Ea   : float = 16.0
    # Energy collected by an ant when it arrives on a node.
    # Range: 1-30.

    Emax : float = 56.0
    # Maximum energy an ant can carry.
    # Controls exploration radius: the larger Emax, the longer ants explore before returning.
    # When energy_carried reaches Emax, the ant must switch to return mode.
    # Range: 1-60.

    E0   : float = 30.0
    # Initial quantity of energy placed on every node at the start.
    # Range: 5-60.

    # -----------------------------------------------------------------------
    # Pheromone model
    # -----------------------------------------------------------------------

    delta : float = 0.9
    # Pheromone evaporation rate applied once per cycle.
    # Range: 0.0-1.0.

    theta : float = 1.0
    # Pheromone deposited by an ant when crossing an edge.
    # Fixed deposit amount.  Range: 0.1-5.0.

    # -----------------------------------------------------------------------
    # Ant lifecycle
    # -----------------------------------------------------------------------

    omega : int = 25
    # Lifespan of an ant in cycles.
    # When lifespan_remaining reaches 0, the ant dies at the start of the
    # next cycle and deposits its carried energy on the node where it dies.
    # Range: 1-30.

    # -----------------------------------------------------------------------
    # Odour model
    # -----------------------------------------------------------------------

    LV      : int   = 100
    # Maximum length of a plain node's odour vector.
    # The longer the vector, the longer the memory of past ant passages.
    # Range: 20-200.

    delta_V : float = 0.9
    # Fraction of its odour components an ant deposits on each plain node visit.
    # Higher delta_V => nodes acquire odour faster but also forget faster.
    # Range: 0.0-1.0.

    # -----------------------------------------------------------------------
    # Simulation
    # -----------------------------------------------------------------------

    cac : int = 200
    # Total number of cycles to run the simulation.
    # Range: 1-500.

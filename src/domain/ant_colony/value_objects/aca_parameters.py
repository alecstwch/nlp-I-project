from dataclasses import dataclass


@dataclass(frozen=True)
class ACAParameters:
    """Immutable ACA parameters; frozen to prevent mid-run changes."""

    # Energy model (paper Table 2)

    Ea   : float = 16.0
    # Energy collected by an ant when it arrives on a node. Range: 1-30.

    Emax : float = 56.0
    # Max energy an ant can carry; reaching it forces a switch to RETURN.

    E0   : float = 30.0
    # Initial quantity of energy placed on every node at the start. Range: 5-60.

    # Pheromone model

    delta : float = 0.9
    # Pheromone evaporation rate applied once per cycle. Range: 0.0-1.0.

    theta : float = 1.0
    # Fixed pheromone deposit per edge crossing. Range: 0.1-5.0.

    # Ant lifecycle

    omega : int = 25
    # Ant lifespan in cycles; on death, energy drops at current node.

    # Odour model

    LV      : int   = 100
    # Max length of a plain node's odour vector. Range: 20-200.

    delta_V : float = 0.9
    # Fraction of odour components deposited per node visit. Range: 0.0-1.0.

    # Simulation

    cac : int = 200
    # Total number of cycles to run the simulation. Range: 1-500.

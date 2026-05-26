from enum import Enum, auto


class AntMode(Enum):
    """
    An ant has exactly two behavioural modes.

    EXPLORATION
        The ant is searching for energy to carry back to its home nest.
        Movement formula:
          - Node evaluation - attracted to nodes with high energy
          - Edge evaluation - avoids edges with high pheromone (favours unexplored paths)
        Switch condition:
          - When E(ant) == Emax, the ant must switch to RETURN immediately
          - otherwise it switches to RETURN mode with probability proportional to energy carried

    RETURN
        The ant is heading back to its home nest, carrying collected energy.
        Movement formula:
          - Node evaluation - attracted to nodes whose odour resembles the ant's own odour
          - Edge evaluation - follows edges with high pheromone (retraces known paths)
    """

    EXPLORATION = auto()
    RETURN      = auto()

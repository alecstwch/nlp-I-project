from enum import Enum, auto


class AntMode(Enum):
    """Two modes: EXPLORATION (search for energy) and RETURN (head home)."""

    EXPLORATION = auto()
    RETURN      = auto()

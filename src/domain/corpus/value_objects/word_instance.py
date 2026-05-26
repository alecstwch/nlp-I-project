from __future__ import annotations

from dataclasses import dataclass

from src.domain.graph.value_objects.types import InstanceId, PosTag


@dataclass(frozen=True)
class WordInstance:
    """Immutable value object for one ambiguous word token."""

    instance_id  : InstanceId
    lemma        : str
    pos          : PosTag
    surface_form : str

from __future__ import annotations

from src.domain.graph.value_objects.types import OdourVector, MutableOdourVector


def ext_lesk_overlap(vec_a: OdourVector | MutableOdourVector,
                     vec_b: OdourVector | MutableOdourVector) -> int:
    """Count shared word indices between two sorted definition vectors."""
    overlap = 0
    i = j = 0
    a = vec_a
    b = vec_b
    len_a = len(a)
    len_b = len(b)
    while i < len_a and j < len_b:
        if a[i] == b[j]:
            overlap += 1
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return overlap

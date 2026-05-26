from __future__ import annotations

from src.domain.graph.value_objects.types import OdourVector, MutableOdourVector


def ext_lesk_overlap(vec_a: OdourVector | MutableOdourVector,
                     vec_b: OdourVector | MutableOdourVector) -> int:
    """
    Compute the number of common integer word-indices between two definition
    vectors.

    Both vectors must be sorted (ascending) for the O(m) merge-intersection
    to work correctly.  Nest definition vectors are always sorted (built that
    way in _LeskDictionaryBuilder).  Plain-node odour vectors are maintained
    in sorted order by the simulation's odour-deposit routine.

    Parameters
    ----------
    vec_a, vec_b
        Sorted sequences of non-negative integer word indices.
        Either tuple (OdourVector) or list (MutableOdourVector) is accepted.

    Returns
    -------
    int
        The number of indices that appear in both vectors.
        Returns 0 if either vector is empty.

    Complexity: O(len(vec_a) + len(vec_b))
    """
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

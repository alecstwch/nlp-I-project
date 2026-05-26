from __future__ import annotations

from dataclasses import dataclass

from src.domain.graph.value_objects.types import InstanceId, PosTag


@dataclass(frozen=True)
class WordInstance:
    """
    A single ambiguous word token that must be disambiguated.

    This is a value object: two WordInstances are equal if all fields
    are identical.  They are immutable after creation.

    Fields
    ------
    instance_id
        The SemEval identifier, e.g. "d001.s001.t003".
        This is the same string used as the NodeId of the corresponding
        WordNode in the WSD graph, and as the key in the answer file.

    lemma
        The dictionary form of the word, e.g. "refer".
        Used to look up synsets in WordNet.

    pos
        Part-of-speech tag: "n" (noun), "v" (verb), "a" (adjective),
        "r" (adverb).  Passed to WordNet to narrow the synset search.

    surface_form
        The actual token as it appears in the text, e.g. "referred".
        Stored for display purposes only; the algorithm uses `lemma`.
    """

    instance_id  : InstanceId
    lemma        : str
    pos          : PosTag
    surface_form : str

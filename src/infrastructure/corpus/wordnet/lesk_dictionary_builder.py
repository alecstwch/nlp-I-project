from __future__ import annotations

import re
from collections import defaultdict

from nltk.corpus import wordnet as wn
from nltk.corpus.reader.wordnet import Synset

from src.domain.corpus.entities.document import Document
from src.domain.lesk.value_objects.lesk_dictionary import LeskDictionary
from src.domain.graph.value_objects.types import WordIdx, SenseKey, OdourVector


# ---------------------------------------------------------------------------
# Public factory function
# ---------------------------------------------------------------------------

def build_lesk_dictionary(documents: list[Document]) -> LeskDictionary:
    """
    Build the integer-indexed ExtLesk dictionary from WordNet.

    Steps
    -----
    1. Collect every synset reachable from the words in the corpus.
    2. For each synset, gather its *expanded* definition: the bag-of-words
       union of the synset's own definition plus the definitions of all
       directly linked synsets (hypernyms, hyponyms, holonyms, meronyms,
       similar_tos, also_sees, attributes, entailments, causes) -- the
       ExtLesk expansion from Banerjee & Pedersen 2002.
    3. Tokenise every definition and assign a unique integer to each word.
    4. For each sense, sort its integer vector (enables O(m) intersection).

    Returns a LeskDictionary ready to be used throughout the simulation.
    """
    builder = _LeskDictionaryBuilder()
    return builder.build(documents)


# ---------------------------------------------------------------------------
# Internal builder -- keeps all mutable state out of the public API
# ---------------------------------------------------------------------------

_TOKEN_RE = re.compile(r"[a-z]+")


class _LeskDictionaryBuilder:
    def __init__(self) -> None:
        self._word_to_index: dict[str, WordIdx] = {}
        self._next_idx: int = 0

    # ------------------------------------------------------------------
    # Main build entry point
    # ------------------------------------------------------------------

    def build(self, documents: list[Document]) -> LeskDictionary:
        # Collect all synsets needed for the corpus instances.
        synsets_needed: set[str] = set()  # synset names
        for doc in documents:
            for inst in doc.all_instances():
                for syn in wn.synsets(inst.lemma, pos=inst.pos) or wn.synsets(inst.lemma):
                    synsets_needed.add(syn.name())

        # Build expanded definition for every relevant synset.
        sense_vectors: dict[SenseKey, OdourVector] = {}
        for syn_name in synsets_needed:
            syn = wn.synset(syn_name)
            for lemma in syn.lemmas():
                sk = lemma.key()
                if sk not in sense_vectors:
                    words = self._expanded_definition(syn)
                    vec = self._words_to_sorted_vector(words)
                    sense_vectors[sk] = vec

        return LeskDictionary(
            word_to_index=dict(self._word_to_index),
            sense_vectors=sense_vectors,
        )

    # ------------------------------------------------------------------
    # ExtLesk expansion
    # ------------------------------------------------------------------

    def _expanded_definition(self, syn: Synset) -> list[str]:
        """
        Collect the bag-of-words over the synset and all related synsets.

        Relations included (following Banerjee & Pedersen 2002):
          hypernyms, hyponyms, holonyms, meronyms,
          similar_tos, also_sees, attributes, entailments, causes,
          verb_groups, pertainyms (via lemma).
        """
        related: set[Synset] = {syn}

        def _add(synsets: list[Synset]) -> None:
            related.update(synsets)

        _add(syn.hypernyms())
        _add(syn.hyponyms())
        _add(syn.member_holonyms())
        _add(syn.substance_holonyms())
        _add(syn.part_holonyms())
        _add(syn.member_meronyms())
        _add(syn.substance_meronyms())
        _add(syn.part_meronyms())
        _add(syn.similar_tos())
        _add(syn.also_sees())
        _add(syn.attributes())
        _add(syn.entailments())
        _add(syn.causes())
        _add(syn.verb_groups())

        words: list[str] = []
        for s in related:
            words.extend(self._tokenise(s.definition() or ""))
            for example in s.examples():
                words.extend(self._tokenise(example))
            for lemma in s.lemmas():
                words.extend(self._tokenise(lemma.name()))
        return words

    # ------------------------------------------------------------------
    # Tokenisation and integer mapping
    # ------------------------------------------------------------------

    @staticmethod
    def _tokenise(text: str) -> list[str]:
        """Lower-case, alphabetic-only tokens (bag-of-words, no stopword removal)."""
        return _TOKEN_RE.findall(text.lower())

    def _word_to_int(self, word: str) -> WordIdx:
        if word not in self._word_to_index:
            self._word_to_index[word] = self._next_idx
            self._next_idx += 1
        return self._word_to_index[word]

    def _words_to_sorted_vector(self, words: list[str]) -> OdourVector:
        """
        Convert a list of word tokens to a sorted tuple of unique integers.

        Sorting enables O(m) set-intersection in the ExtLesk scorer.
        Deduplication: each word contributes at most once to the vector
        (bag-of-words with binary weights, matching the paper's description).
        """
        indices = sorted({self._word_to_int(w) for w in words})
        return tuple(indices)

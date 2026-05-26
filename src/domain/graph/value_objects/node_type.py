from enum import Enum


class NodeType(Enum):
    """Four levels of WSD graph nodes: TEXT, SENTENCE, WORD, and NEST."""

    TEXT     = "text"       # root of the graph
    SENTENCE = "sentence"   # child of TEXT
    WORD     = "word"       # child of SENTENCE
    NEST     = "nest"       # child of WORD

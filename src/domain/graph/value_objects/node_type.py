from enum import Enum


class NodeType(Enum):
    """
    Every node in the WSD environment graph belongs to one of these four levels.

        TextNode
        +-- SentenceNode(s)
            +-- WordNode(s)
                +-- NestNode(s)   - one per possible sense of the word

    TEXT, SENTENCE, and WORD are "plain nodes" - they carry energy and a
    mutable odour vector but do not produce ants.

    NEST is the special node type: it represents a single word sense, holds
    a fixed (immutable) odour vector equal to the ExtLesk definition vector
    of that sense, and is the only node type that produces ants.
    """

    TEXT     = "text"       # root of the graph
    SENTENCE = "sentence"   # child of TEXT
    WORD     = "word"       # child of SENTENCE
    NEST     = "nest"       # child of WORD

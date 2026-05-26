from __future__ import annotations

from typing import TypeAlias

# ---------------------------------------------------------------------------
# Primitive type aliases
# ---------------------------------------------------------------------------

NodeId    : TypeAlias = str   # unique node identifier  e.g. "d001.s001.t003"
SenseKey  : TypeAlias = str   # WordNet sense key       e.g. "refer%2:38:00::"
InstanceId: TypeAlias = str   # SemEval instance id - same string as a WordNode's NodeId
PosTag    : TypeAlias = str   # part-of-speech tag: "n" | "v" | "a" | "r"
WordIdx   : TypeAlias = int   # integer assigned to a word in the Lesk dictionary

# ---------------------------------------------------------------------------
# Odour vector types
#
# Two distinct type aliases make this contract visible at the type level:
#   - OdourVector        = tuple  => immutable  => used for nests and ants
#   - MutableOdourVector = list   => mutable    => used for plain nodes (max len = LV)
# ---------------------------------------------------------------------------

OdourVector        : TypeAlias = tuple[WordIdx, ...]  # fixed; nests and ants
MutableOdourVector : TypeAlias = list[WordIdx]        # mutable; plain nodes

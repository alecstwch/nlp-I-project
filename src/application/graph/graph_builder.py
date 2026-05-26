from __future__ import annotations

from nltk.corpus import wordnet as wn

from src.domain.corpus.entities.document import Document
from src.domain.graph.entities.edge import Edge
from src.domain.graph.entities.nest_node import NestNode
from src.domain.graph.entities.node import Node
from src.domain.graph.entities.word_node import WordNode
from src.domain.graph.entities.wsd_graph import WSDGraph
from src.domain.graph.value_objects.node_type import NodeType
from src.domain.graph.value_objects.types import OdourVector, SenseKey
from src.domain.lesk.value_objects.lesk_dictionary import LeskDictionary
from src.domain.ant_colony.value_objects.aca_parameters import ACAParameters


def build_graph(
    document: Document,
    lesk_dict: LeskDictionary,
    params: ACAParameters,
) -> WSDGraph:
    """
    Build a WSD environment graph for one document.

    Graph hierarchy
    ---------------
    TextNode (one per document)
    +-- SentenceNode (one per sentence)
        +-- WordNode (one per ambiguous word instance)
            +-- NestNode (one per WordNet sense)

    Each level is connected to the next by a structural Edge.
    All nodes start with energy = E0 (from params).
    NestNode.definition_vector is taken from the LeskDictionary.

    Parameters
    ----------
    document
        The parsed corpus document.
    lesk_dict
        Pre-built ExtLesk integer dictionary (read-only).
    params
        Simulation parameters (used only for E0 initialisation here).

    Returns
    -------
    WSDGraph
        Fully initialised graph ready for the ACA simulation.
    """
    graph = WSDGraph(text_id=document.doc_id)
    edge_counter = [0]  # mutable counter in closure

    def next_edge_id() -> str:
        edge_counter[0] += 1
        return f"e{edge_counter[0]:06d}"

    def add_edge(a: Node, b: Node) -> None:
        edge = Edge(
            edge_id=next_edge_id(),
            node_a=a,
            node_b=b,
            pheromone=0.0,
        )
        a.edges.append(edge)
        b.edges.append(edge)
        graph.edges.append(edge)

    # ------------------------------------------------------------------
    # Text node (root)
    # ------------------------------------------------------------------
    text_node = Node(
        node_id=document.doc_id,
        node_type=NodeType.TEXT,
        energy=params.E0,
    )
    graph.nodes[text_node.node_id] = text_node

    # ------------------------------------------------------------------
    # Sentence nodes
    # ------------------------------------------------------------------
    for sentence in document.sentences:
        sent_node = Node(
            node_id=sentence.sentence_id,
            node_type=NodeType.SENTENCE,
            energy=params.E0,
        )
        graph.nodes[sent_node.node_id] = sent_node
        add_edge(text_node, sent_node)

        # ------------------------------------------------------------------
        # Word nodes
        # ------------------------------------------------------------------
        for inst in sentence.instances:
            word_node = WordNode(
                node_id=inst.instance_id,
                node_type=NodeType.WORD,
                energy=params.E0,
                lemma=inst.lemma,
                pos=inst.pos,
                instance_id=inst.instance_id,
            )
            graph.nodes[word_node.node_id] = word_node
            graph.word_nodes.append(word_node)
            add_edge(sent_node, word_node)

            # ------------------------------------------------------------------
            # Nest nodes (one per WordNet sense)
            # ------------------------------------------------------------------
            synsets = wn.synsets(inst.lemma, pos=inst.pos) or wn.synsets(inst.lemma)
            if not synsets:
                # Fallback: create a single dummy nest so the word participates.
                synsets = wn.synsets(inst.lemma)

            for syn in synsets:
                # Find the lemma object that matches the instance's lemma.
                # This gives us the correct sense_key for this specific word.
                # One NestNode per synset (one sense per synset).
                matching_lemma = None
                for lobj in syn.lemmas():
                    if lobj.name().lower() == inst.lemma.lower():
                        matching_lemma = lobj
                        break
                # If no exact match, use the first lemma in the synset.
                if matching_lemma is None:
                    matching_lemma = syn.lemmas()[0]

                sense_key: SenseKey = matching_lemma.key()
                def_vec: OdourVector = lesk_dict.sense_vectors.get(sense_key, ())

                # Avoid duplicate sense keys for the same word node.
                if any(n.sense_key == sense_key for n in word_node.nests):
                    continue

                nest = NestNode(
                    node_id=f"{inst.instance_id}.{sense_key}",
                    node_type=NodeType.NEST,
                    energy=params.E0,
                    sense_key=sense_key,
                    lemma=inst.lemma,
                    pos=inst.pos,
                    definition_vector=def_vec,
                    word_node=word_node,
                )
                graph.nodes[nest.node_id] = nest
                graph.nests.append(nest)
                word_node.nests.append(nest)
                add_edge(word_node, nest)

    return graph

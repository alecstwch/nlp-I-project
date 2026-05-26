from __future__ import annotations

import re
from pathlib import Path

from src.domain.graph.value_objects.types import InstanceId, SenseKey


def write_answer_file(
    configuration: dict[InstanceId, SenseKey],
    doc_id: str,
    output_path: Path,
) -> None:
    """
    Write a WSD answer file in the SemEval 2007 format.

    Format (one line per instance):
        <doc_id> <instance_id> <sense_key>

    Example:
        d001 d001.s001.t001 editorial%1:10:00::

    Parameters
    ----------
    configuration
        Dict mapping instance_id => sense_key for all words in the document.
    doc_id
        The document identifier (e.g. "d001").
    output_path
        Where to write the answer file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fh:
        for instance_id in sorted(configuration):
            sense_key = configuration[instance_id]
            fh.write(f"{doc_id} {instance_id} {sense_key}\n")


def evaluate_configuration(
    predicted: dict[InstanceId, SenseKey],
    gold: dict[InstanceId, SenseKey],
    sense_clusters: dict[SenseKey, frozenset[SenseKey]] | None = None,
) -> dict[str, float]:
    """
    Compute Precision, Recall, and F1 for a predicted WSD configuration.

    This implements the coarse-grained evaluation used in SemEval 2007 Task 7:
    a prediction is correct if the predicted sense key is in the same
    coarse-grained cluster as the gold sense key.

    Parameters
    ----------
    predicted
        The WSD configuration to evaluate.
    gold
        The gold-standard sense assignments.
    sense_clusters
        Optional mapping from a canonical sense key to the set of equivalent
        (coarse-grained) sense keys.  If None, exact-match evaluation is used.

    Returns
    -------
    dict with keys: "precision", "recall", "f1", "correct", "attempted", "total"
    """
    total     = len(gold)
    attempted = len(predicted)
    correct   = 0

    for iid, pred_sk in predicted.items():
        gold_sk = gold.get(iid)
        if gold_sk is None:
            continue
        if sense_clusters is not None:
            # Coarse-grained: check if both keys belong to the same cluster.
            pred_cluster = sense_clusters.get(pred_sk, frozenset({pred_sk}))
            gold_cluster = sense_clusters.get(gold_sk, frozenset({gold_sk}))
            if pred_cluster & gold_cluster:
                correct += 1
        else:
            if pred_sk == gold_sk:
                correct += 1

    precision = correct / attempted if attempted > 0 else 0.0
    recall    = correct / total     if total     > 0 else 0.0
    f1 = (
        2.0 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    return {
        "precision": precision,
        "recall":    recall,
        "f1":        f1,
        "correct":   correct,
        "attempted": attempted,
        "total":     total,
    }


def load_sense_clusters(cluster_file: Path) -> dict[SenseKey, frozenset[SenseKey]]:
    """
    Load the SemEval coarse-grained sense clusters file.

    File format: each line contains one or more sense keys separated by spaces.
    All sense keys on the same line belong to the same coarse-grained cluster.

    Example line:
        A%1:23:01:: A%1:23:00::

    Returns a dict mapping every sense key to the frozenset of all sense keys
    in its cluster (including itself).
    """
    clusters: dict[SenseKey, frozenset[SenseKey]] = {}
    with cluster_file.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            keys = line.strip().split()
            if not keys:
                continue
            cluster = frozenset(keys)
            for sk in keys:
                clusters[sk] = cluster
    return clusters

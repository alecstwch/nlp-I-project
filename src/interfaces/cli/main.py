"""
ACA Word Sense Disambiguation -- main entry point.

Usage
-----
    python -m src.interfaces.cli.main [--cycles N] [--doc DOC_ID] [--runs K]

The script:
1. Loads the SemEval 2007 Task 7 corpus.
2. Builds the ExtLesk integer dictionary from WordNet.
3. For each requested document:
     a. Builds the WSD environment graph.
     b. Runs the ACA simulation (optionally K independent runs with majority vote).
     c. Writes the answer file to data/results/.
     d. Evaluates against the gold standard and prints P / R / F1.
"""
from __future__ import annotations

import argparse
import sys
import time
from collections import Counter
from pathlib import Path

# Ensure project root is on sys.path when run as a script.
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import nltk

from src.domain.ant_colony.entities.simulation_state import SimulationState
from src.domain.ant_colony.value_objects.aca_parameters import ACAParameters
from src.application.ant_colony.simulation_runner import run_simulation
from src.application.graph.graph_builder import build_graph
from src.infrastructure.corpus.semeval.semeval_corpus_repository import SemEvalCorpusRepository
from src.infrastructure.corpus.wordnet.lesk_dictionary_builder import build_lesk_dictionary
from src.infrastructure.persistence.answer_writer import (
    write_answer_file,
    evaluate_configuration,
    load_sense_clusters,
)

_SEMEVAL_DIR  = _PROJECT_ROOT / "data" / "raw" / "semeval2007"
_RESULTS_DIR  = _PROJECT_ROOT / "data" / "results"
_CLUSTER_FILE = _SEMEVAL_DIR / "scorer_and_gs" / "sense_clusters-21.senses"


# ---------------------------------------------------------------------------
# Majority vote helper
# ---------------------------------------------------------------------------

def _majority_vote(
    configurations: list[dict[str, str]]
) -> dict[str, str]:
    """
    For each instance, return the most frequently assigned sense across runs.
    Ties are broken by the sense from the last run.
    """
    if not configurations:
        return {}
    all_keys = set().union(*configurations)
    result: dict[str, str] = {}
    for iid in all_keys:
        votes = Counter(cfg[iid] for cfg in configurations if iid in cfg)
        result[iid] = votes.most_common(1)[0][0]
    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the Ant Colony WSD algorithm on SemEval 2007 Task 7."
    )
    parser.add_argument(
        "--cycles", type=int, default=200,
        help="Number of simulation cycles per run (default: 200)."
    )
    parser.add_argument(
        "--runs", type=int, default=1,
        help="Number of independent simulation runs (default: 1); "
             "if >1, majority-vote sense selection is applied."
    )
    parser.add_argument(
        "--doc", type=str, default=None,
        help="Process only this document id (e.g. d001).  "
             "Default: process all documents."
    )
    args = parser.parse_args()

    # ------------------------------------------------------------------
    # Download NLTK data if missing.
    # ------------------------------------------------------------------
    for resource in ("wordnet", "omw-1.4"):
        try:
            nltk.data.find(f"corpora/{resource}")
        except LookupError:
            print(f"[nltk] Downloading {resource} ...")
            nltk.download(resource, quiet=True)

    params = ACAParameters(cac=args.cycles)

    # ------------------------------------------------------------------
    # Load corpus.
    # ------------------------------------------------------------------
    print(f"Loading corpus from {_SEMEVAL_DIR} ...")
    repo = SemEvalCorpusRepository(corpus_dir=_SEMEVAL_DIR)
    documents = repo.load_documents()
    if args.doc:
        documents = [d for d in documents if d.doc_id == args.doc]
        if not documents:
            print(f"ERROR: document '{args.doc}' not found in corpus.")
            sys.exit(1)

    total_instances = sum(d.instance_count() for d in documents)
    print(f"Loaded {len(documents)} document(s), "
          f"{total_instances} ambiguous instances total.")

    # ------------------------------------------------------------------
    # Build Lesk dictionary (once for all documents).
    # ------------------------------------------------------------------
    print("Building ExtLesk integer dictionary from WordNet ...")
    t0 = time.perf_counter()
    lesk_dict = build_lesk_dictionary(documents)
    print(f"  Dictionary: {len(lesk_dict.word_to_index)} unique words, "
          f"{len(lesk_dict.sense_vectors)} sense vectors "
          f"(took {time.perf_counter() - t0:.1f}s).")

    # ------------------------------------------------------------------
    # Load sense clusters for coarse-grained evaluation.
    # ------------------------------------------------------------------
    sense_clusters = None
    if _CLUSTER_FILE.exists():
        sense_clusters = load_sense_clusters(_CLUSTER_FILE)
        print(f"Loaded {len(sense_clusters)} coarse-grained sense cluster entries.")

    # ------------------------------------------------------------------
    # Process each document.
    # ------------------------------------------------------------------
    _RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    aggregate: dict[str, list] = {k: [] for k in ("correct", "attempted", "total")}

    for doc in documents:
        print(f"\n=== Document {doc.doc_id} "
              f"({doc.instance_count()} instances, "
              f"{len(doc.sentences)} sentences) ===")

        # Build environment graph.
        t0 = time.perf_counter()
        graph = build_graph(doc, lesk_dict, params)
        print(f"  Graph: {len(graph.nodes)} nodes, "
              f"{len(graph.edges)} edges, "
              f"{len(graph.nests)} nests "
              f"(built in {time.perf_counter() - t0:.2f}s).")

        # Run simulation(s).
        run_configs: list[dict[str, str]] = []
        for run_idx in range(args.runs):
            # Rebuild graph for each run (fresh energy / odour state).
            if run_idx > 0:
                graph = build_graph(doc, lesk_dict, params)

            state = SimulationState(
                graph=graph,
                parameters=params,
                lesk_dict=lesk_dict,
            )
            t_run = time.perf_counter()
            state = run_simulation(state)
            elapsed = time.perf_counter() - t_run

            run_configs.append(state.best_configuration)
            if args.runs == 1:
                print(f"  Simulation complete in {elapsed:.2f}s "
                      f"(best score: {state.best_score:.1f}).")

        # Apply majority vote if multiple runs.
        if args.runs > 1:
            final_config = _majority_vote(run_configs)
            print(f"  {args.runs} runs complete -- majority vote applied.")
        else:
            final_config = run_configs[0]

        # Write answer file.
        answer_path = _RESULTS_DIR / f"{doc.doc_id}_answers.txt"
        write_answer_file(final_config, doc.doc_id, answer_path)
        print(f"  Answer file written to {answer_path}.")

        # Evaluate.
        if doc.gold_senses:
            metrics = evaluate_configuration(
                predicted=final_config,
                gold=doc.gold_senses,
                sense_clusters=sense_clusters,
            )
            print(
                f"  P={metrics['precision']:.4f}  "
                f"R={metrics['recall']:.4f}  "
                f"F1={metrics['f1']:.4f}  "
                f"({metrics['correct']}/{metrics['attempted']} attempted, "
                f"{metrics['total']} total)"
            )
            for k in ("correct", "attempted", "total"):
                aggregate[k].append(metrics[k])
        else:
            print("  No gold standard available -- skipping evaluation.")

    # ------------------------------------------------------------------
    # Aggregate metrics across all documents.
    # ------------------------------------------------------------------
    if len(documents) > 1 and aggregate["total"]:
        total_correct   = sum(aggregate["correct"])
        total_attempted = sum(aggregate["attempted"])
        total_gold      = sum(aggregate["total"])
        prec  = total_correct / total_attempted if total_attempted else 0.0
        rec   = total_correct / total_gold      if total_gold      else 0.0
        f1    = 2*prec*rec / (prec+rec) if (prec+rec) > 0 else 0.0
        print(f"\n=== Overall ===")
        print(
            f"  P={prec:.4f}  R={rec:.4f}  F1={f1:.4f}  "
            f"({total_correct}/{total_attempted} attempted, {total_gold} total)"
        )


if __name__ == "__main__":
    main()

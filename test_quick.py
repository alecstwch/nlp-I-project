import time, sys
sys.path.insert(0, '.')
from src.infrastructure.corpus.semeval.semeval_corpus_repository import SemEvalCorpusRepository
from src.infrastructure.corpus.wordnet.lesk_dictionary_builder import build_lesk_dictionary
from src.application.graph.graph_builder import build_graph
from src.application.ant_colony.simulation_runner import run_simulation
from src.domain.ant_colony.entities.simulation_state import SimulationState
from src.domain.ant_colony.value_objects.aca_parameters import ACAParameters
from src.infrastructure.persistence.answer_writer import evaluate_configuration, load_sense_clusters
from pathlib import Path

repo = SemEvalCorpusRepository(Path('data/raw/semeval2007'))
docs = repo.load_documents()
doc1 = docs[0]
print(f'Document {doc1.doc_id}: {doc1.instance_count()} instances, {len(doc1.gold_senses)} gold senses')

print('Building Lesk dictionary...')
t0 = time.perf_counter()
lesk_dict = build_lesk_dictionary([doc1])
print(f'{len(lesk_dict.word_to_index)} words, {len(lesk_dict.sense_vectors)} senses ({time.perf_counter()-t0:.1f}s)')

params = ACAParameters(cac=20)  # short test run
t0 = time.perf_counter()
graph = build_graph(doc1, lesk_dict, params)
print(f'Graph: {len(graph.nodes)} nodes, {len(graph.edges)} edges, {len(graph.nests)} nests ({time.perf_counter()-t0:.2f}s)')
print(f'Average polysemy: {len(graph.nests) / len(graph.word_nodes):.2f}')

print('Running simulation (20 cycles)...')
state = SimulationState(graph=graph, parameters=params, lesk_dict=lesk_dict)
t0 = time.perf_counter()
state = run_simulation(state)
elapsed = time.perf_counter() - t0
print(f'Done in {elapsed:.2f}s, best score={state.best_score:.1f}')
print(f'Configuration coverage: {len(state.best_configuration)} / {doc1.instance_count()} instances')

# Quick evaluation
cluster_file = Path('data/raw/semeval2007/scorer_and_gs/sense_clusters-21.senses')
clusters = load_sense_clusters(cluster_file) if cluster_file.exists() else None
metrics = evaluate_configuration(state.best_configuration, doc1.gold_senses, clusters)
print(f"P={metrics['precision']:.4f} R={metrics['recall']:.4f} F1={metrics['f1']:.4f} "
      f"({metrics['correct']}/{metrics['attempted']}/{metrics['total']})")

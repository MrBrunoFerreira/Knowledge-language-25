# knowledge_graph.py

import networkx as nx

def build_graph(triples: list[tuple]) -> nx.DiGraph:
    """
    Builds a directed graph (DiGraph) from a list of (subject, predicate, object) triples.
    """
    G = nx.DiGraph()

    for subj, pred, obj in triples:
        G.add_node(subj)
        G.add_node(obj)
        G.add_edge(subj, obj, label=pred)

    return G
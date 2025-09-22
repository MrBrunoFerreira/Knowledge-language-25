from rdflib import Graph, URIRef, Literal, Namespace, RDF
from rdflib.namespace import RDFS
from urllib.parse import quote

EX = Namespace("http://knowledgeGPT.uc/")

def build_rdf_graph(triples, entity_uris):
    g = Graph()
    g.bind("ex", EX)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)

    for subj, pred, obj in triples:
        s_uri = URIRef(entity_uris.get(subj, EX[quote(subj.replace(" ", "_"))]))
        p_uri = EX[quote(pred.replace(" ", "_"))]

        # Decide object: URI or literal
        if isinstance(obj, bool):
            o_node = Literal(obj)
        elif isinstance(obj, str) and obj in entity_uris:
            o_node = URIRef(entity_uris[obj])
        else:
            o_node = Literal(obj)

        # Add triple
        g.add((s_uri, p_uri, o_node))

        # Add rdfs:label for subject
        if isinstance(s_uri, URIRef):
            g.add((s_uri, RDFS.label, Literal(subj, lang="en")))

        # Add rdfs:label for object if it's an entity URI
        if isinstance(o_node, URIRef):
            g.add((o_node, RDFS.label, Literal(obj, lang="en")))

    return g
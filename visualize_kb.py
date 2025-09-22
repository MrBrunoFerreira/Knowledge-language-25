from pyvis.network import Network
import networkx as nx

def render_graph(graph: nx.DiGraph, output_file="graph.html", highlight_facts: list[str] = None):
    """
    Generates an interactive HTML visualization of the knowledge graph using Pyvis.
    Optionally highlights a list of facts (triples in sentence form).
    """
    net = Network(height="600px", width="100%", directed=True)
    net.barnes_hut()
    
    highlight_facts = set(highlight_facts or [])

    for node in graph.nodes:
        net.add_node(node, label=node)

    for source, target, data in graph.edges(data=True):
        label = data.get("label", "related_to")
        fact = f"{source} {label} {target}."

        if fact in highlight_facts:
            net.add_edge(source, target, label=label, color="green", width=3)
        else:
            net.add_edge(source, target, label=label)

    net.set_options("""
    const options = {
      "edges": {
        "arrows": {
          "to": {
            "enabled": true
          }
        }
      },
      "physics": {
        "enabled": true,
        "barnesHut": {
          "gravitationalConstant": -20000,
          "springLength": 100
        }
      }
    }
    """)

    net.save_graph(output_file)
from langgraph.graph import StateGraph, END
from tools.schemas import TransactionState


def build_graph(nodes: dict, edges: list[tuple[str, str]], entry_point: str):
    graph = StateGraph(TransactionState)

    for name, fn in nodes.items():
        graph.add_node(name, fn)

    graph.set_entry_point(entry_point)

    for src, dst in edges:
        target = END if dst == "END" else dst
        graph.add_edge(src, target)

    return graph.compile()
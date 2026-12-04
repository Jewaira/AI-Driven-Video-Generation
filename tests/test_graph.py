from src.agents.video_agent import create_video_agent

EXPECTED_NODES = {
    "curriculum", "dialogue", "dialogue_qa", "tts",
    "audio_qa", "image", "video", "final_qa",
}


def test_graph_compiles_with_all_steps():
    graph = create_video_agent().get_graph()
    node_names = set(graph.nodes)
    assert EXPECTED_NODES <= node_names


def test_steps_run_in_order():
    graph = create_video_agent().get_graph()
    edges = {(e.source, e.target) for e in graph.edges}
    order = ["__start__", "curriculum", "dialogue", "dialogue_qa", "tts",
             "audio_qa", "image", "video", "final_qa", "__end__"]
    for a, b in zip(order, order[1:]):
        assert (a, b) in edges

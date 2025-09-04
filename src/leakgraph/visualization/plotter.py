"""
Visualization Module

Handles plotting and exporting graphs.
"""

import matplotlib.pyplot as plt
import networkx as nx
from typing import Optional

class GraphVisualizer:
    """
    Visualizes the graph.
    """

    def plot_static(self, graph: nx.Graph, output_file: Optional[str] = None):
        pos = nx.spring_layout(graph)
        nx.draw(graph, pos, with_labels=True, node_color='lightblue', font_size=8)
        if output_file:
            plt.savefig(output_file)
        plt.show()

    # Future: Add interactive plots with Plotly

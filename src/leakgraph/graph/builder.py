"""
Graph Builder and Analyzer

This module builds the network graph and performs analysis.
Uses Factory Pattern for graph creation.
"""

import networkx as nx
from typing import List, Dict, Any
from ..core.correlation import CorrelationEngine, ExactMatchStrategy
from ..data.models import Identity

class GraphFactory:
    """
    Factory for creating graph instances.
    """

    @staticmethod
    def create_graph(graph_type: str = 'networkx') -> Any:
        if graph_type == 'networkx':
            return nx.Graph()
        # Future: Add other graph libraries
        raise ValueError(f"Unsupported graph type: {graph_type}")

class GraphBuilder:
    """
    Builds the graph from identities and correlations.
    Single Responsibility: Only builds graphs.
    """

    def __init__(self, graph_factory=GraphFactory):
        self.graph_factory = graph_factory

    def build(self, identities: List[Identity], correlations: List[Dict]) -> nx.Graph:
        graph = self.graph_factory.create_graph()
        
        # Add nodes
        for idx, identity in enumerate(identities):
            graph.add_node(idx, **identity.to_dict())
        
        # Add edges
        for corr in correlations:
            graph.add_edge(
                corr['identity1'],
                corr['identity2'],
                relation=corr['relation_type']
            )
        
        return graph

class GraphAnalyzer:
    """
    Analyzes the graph for insights.
    """

    def get_high_risk_nodes(self, graph: nx.Graph, threshold: int = 2) -> List[int]:
        degrees = dict(graph.degree())
        return [node for node, deg in degrees.items() if deg > threshold]

    def get_connected_components(self, graph: nx.Graph) -> List[List[int]]:
        return [list(component) for component in nx.connected_components(graph)]

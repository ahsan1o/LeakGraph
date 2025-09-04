"""
Main Entry Point

Orchestrates the entire process.
"""

from .data.models import DataIngestionService, Identity
from .core.correlation import CorrelationEngine, ExactMatchStrategy, FuzzyMatchStrategy, HybridMatchStrategy
from .graph.builder import GraphBuilder, GraphAnalyzer
from .visualization.plotter import GraphVisualizer
from .utils.config import ensure_dirs

def main():
    ensure_dirs()
    
    # Example usage
    service = DataIngestionService()
    identities = service.load_from_csv('data/sample_breaches.csv', 'Sample')
    
    engine = CorrelationEngine(HybridMatchStrategy())  # Use hybrid for better accuracy
    correlations = engine.process(identities)
    
    builder = GraphBuilder()
    graph = builder.build(identities, correlations)
    
    analyzer = GraphAnalyzer()
    high_risk = analyzer.get_high_risk_nodes(graph)
    print(f"High-risk identities: {high_risk}")
    
    visualizer = GraphVisualizer()
    visualizer.plot_static(graph, 'output/leak_graph.png')

if __name__ == "__main__":
    main()

"""
Web UI Application

Simple web interface using Streamlit.
"""

import streamlit as st
import networkx as nx
from data.models import DataIngestionService, Identity
from core.correlation import CorrelationEngine, ExactMatchStrategy
from graph.builder import GraphBuilder, GraphAnalyzer
from visualization.plotter import GraphVisualizer

st.title("LeakGraph - Data Breach Network Analyzer")

uploaded_file = st.file_uploader("Upload Breach Data (CSV)", type="csv")
if uploaded_file:
    service = DataIngestionService()
    identities = service.load_from_csv(uploaded_file, "Uploaded")
    
    engine = CorrelationEngine(ExactMatchStrategy())
    correlations = engine.process(identities)
    
    builder = GraphBuilder()
    graph = builder.build(identities, correlations)
    
    analyzer = GraphAnalyzer()
    high_risk = analyzer.get_high_risk_nodes(graph)
    
    st.write(f"Loaded {len(identities)} identities")
    st.write(f"High-risk nodes: {high_risk}")
    
    visualizer = GraphVisualizer()
    visualizer.plot_static(graph)

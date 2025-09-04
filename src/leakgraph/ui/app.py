"""
Web UI Application

Simple web interface using Streamlit.
"""

import streamlit as st
import networkx as nx
from leakgraph.data.models import DataIngestionService, Identity
from leakgraph.core.correlation import CorrelationEngine, ExactMatchStrategy, FuzzyMatchStrategy, HybridMatchStrategy
from leakgraph.graph.builder import GraphBuilder, GraphAnalyzer
from leakgraph.visualization.plotter import GraphVisualizer
import requests

st.title("LeakGraph - Data Breach Network Analyzer")

uploaded_file = st.file_uploader("Upload Breach Data (CSV)", type="csv")
if uploaded_file:
    service = DataIngestionService()
    identities = service.load_from_csv(uploaded_file, "Uploaded")
    
    engine = CorrelationEngine(HybridMatchStrategy())
    correlations = engine.process(identities)
    
    builder = GraphBuilder()
    graph = builder.build(identities, correlations)
    
    analyzer = GraphAnalyzer()
    high_risk = analyzer.get_high_risk_nodes(graph)
    
    st.write(f"Loaded {len(identities)} identities")
    st.write(f"High-risk nodes: {high_risk}")
    
    visualizer = GraphVisualizer()
    visualizer.plot_static(graph)

# Breach Check Section
st.header("Check Your Account in Breaches")
account = st.text_input("Enter email or username:")
api_choice = st.selectbox("Select API:", ["breachdirectory", "haveibeenpwned"])
if st.button("Check"):
    if account:
        if api_choice == "breachdirectory":
            url = f"https://breachdirectory.p.rapidapi.com/?func=auto&term={account}"
            headers = {
                "x-rapidapi-host": "breachdirectory.p.rapidapi.com",
                "x-rapidapi-key": "e6b0fe4121mshc941a227db7045dp193750jsnaa5cfdf7a7b4"
            }
        elif api_choice == "haveibeenpwned":
            url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{account}"
            headers = {"hibp-api-key": "your_hibp_api_key"}
        
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                if api_choice == "breachdirectory":
                    st.write(f"Result from BreachDirectory: {data}")
                elif api_choice == "haveibeenpwned":
                    if data:
                        st.write(f"Found in {len(data)} breaches:")
                        for breach in data:
                            st.write(f"- {breach['Name']}: {breach['BreachDate']}")
                    else:
                        st.write("No breaches found.")
            elif response.status_code == 404 and api_choice == "haveibeenpwned":
                st.write("No breaches found.")
            else:
                st.error("API request failed.")
        except Exception as e:
            st.error(f"Error: {str(e)}")
    else:
        st.warning("Please enter an account.")

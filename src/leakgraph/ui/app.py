"""
Web UI Application

Simple web interface using Streamlit.
"""

import streamlit as st
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt
from leakgraph.data.models import DataIngestionService, Identity
from leakgraph.core.correlation import CorrelationEngine, HybridMatchStrategy
from leakgraph.graph.builder import GraphBuilder, GraphAnalyzer
from leakgraph.visualization.plotter import GraphVisualizer
import requests
import io

st.set_page_config(page_title="LeakGraph", layout="wide")

st.title("🕸 LeakGraph - Data Breach Network Analyzer")

# Sidebar for navigation
st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Home", "Upload & Analyze", "Breach Check", "Graph Visualization"])

if page == "Home":
    st.markdown("""
    ## Welcome to LeakGraph
    Analyze data breaches and uncover hidden connections between identities.
    
    ### Features
    - Upload breach data (CSV)
    - Correlate identities with exact/fuzzy matching
    - Visualize networks and identify high-risk nodes
    - Check breaches via external APIs
    - Export results
    
    ### How to Use
    1. Go to "Upload & Analyze" to load data.
    2. Use "Breach Check" to query APIs.
    3. Explore graphs in "Graph Visualization".
    """)

elif page == "Upload & Analyze":
    st.header("Upload & Analyze Breach Data")
    
    uploaded_file = st.file_uploader("Upload Breach Data (CSV)", type="csv")
    if uploaded_file:
        service = DataIngestionService()
        identities = service.load_from_csv(uploaded_file, "Uploaded")
        
        st.write(f"Loaded {len(identities)} identities")
        
        # Display sample data
        df = pd.DataFrame([id.to_dict() for id in identities])
        st.dataframe(df.head(10))
        
        # Correlation options
        st.subheader("Correlation Settings")
        strategy = st.selectbox("Correlation Strategy", ["Exact", "Fuzzy", "Hybrid"])
        if strategy == "Fuzzy":
            threshold = st.slider("Similarity Threshold", 50, 100, 80)
            engine = CorrelationEngine(HybridMatchStrategy(threshold))
        else:
            engine = CorrelationEngine(HybridMatchStrategy())
        
        if st.button("Analyze"):
            correlations = engine.process(identities)
            st.write(f"Found {len(correlations)} correlations")
            
            builder = GraphBuilder()
            graph = builder.build(identities, correlations)
            
            analyzer = GraphAnalyzer()
            high_risk = analyzer.get_high_risk_nodes(graph)
            st.write(f"High-risk identities: {high_risk}")
            
            # Store in session state for other pages
            st.session_state['graph'] = graph
            st.session_state['identities'] = identities
            st.session_state['correlations'] = correlations
            
            st.success("Analysis complete! Go to Graph Visualization to explore.")

elif page == "Breach Check":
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
                        st.write("Result from BreachDirectory:")
                        st.json(data)
                    elif api_choice == "haveibeenpwned":
                        if data:
                            st.write(f"Found in {len(data)} breaches:")
                            for breach in data:
                                st.write(f"- **{breach['Name']}** ({breach['BreachDate']}): {breach.get('Description', 'No description')}")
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

elif page == "Graph Visualization":
    st.header("Graph Visualization")
    
    if 'graph' not in st.session_state:
        st.warning("Please upload and analyze data first.")
    else:
        graph = st.session_state['graph']
        identities = st.session_state['identities']
        
        # Filters
        st.subheader("Filters")
        col1, col2 = st.columns(2)
        with col1:
            breach_filter = st.multiselect("Filter by Breach Source", list(set(id.breach_source for id in identities if id.breach_source)))
        with col2:
            relation_filter = st.multiselect("Filter by Relation Type", list(set(nx.get_edge_attributes(graph, 'relation').values())))
        
        # Apply filters
        filtered_graph = graph.copy()
        if breach_filter:
            nodes_to_keep = [i for i, id in enumerate(identities) if id.breach_source in breach_filter]
            filtered_graph = filtered_graph.subgraph(nodes_to_keep).copy()
        if relation_filter:
            edges_to_remove = [(u, v) for u, v, d in filtered_graph.edges(data=True) if d['relation'] not in relation_filter]
            filtered_graph.remove_edges_from(edges_to_remove)
        
        # Visualization
        st.subheader("Network Graph")
        fig, ax = plt.subplots(figsize=(10, 8))
        pos = nx.spring_layout(filtered_graph)
        nx.draw(filtered_graph, pos, with_labels=True, node_color='lightblue', font_size=8, ax=ax)
        st.pyplot(fig)
        
        # Export options
        st.subheader("Export")
        if st.button("Download Graph as PNG"):
            buf = io.BytesIO()
            fig.savefig(buf, format='png')
            buf.seek(0)
            st.download_button("Download PNG", buf, "leak_graph.png", "image/png")
        
        if st.button("Download Graph as JSON"):
            graph_data = nx.node_link_data(filtered_graph)
            st.download_button("Download JSON", pd.Series(graph_data).to_json(), "leak_graph.json", "application/json")
        
        # Statistics
        st.subheader("Statistics")
        st.write(f"Nodes: {filtered_graph.number_of_nodes()}")
        st.write(f"Edges: {filtered_graph.number_of_edges()}")
        degrees = dict(filtered_graph.degree())
        if degrees:
            st.write(f"Average Degree: {sum(degrees.values()) / len(degrees):.2f}")
            st.write(f"Max Degree: {max(degrees.values())}")

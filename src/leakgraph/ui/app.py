"""
Web UI Application

Interactive dashboard for LeakGraph with clean, minimal design.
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

# Custom CSS for clean, minimal design (Apple-like) with light mode only
st.markdown("""
<style>
    .main-header {
        font-size: 3em;
        font-weight: bold;
        color: white;
        text-align: center;
        background: linear-gradient(45deg, #000, #333);
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .section-header {
        font-size: 2em;
        font-weight: bold;
        color: #000;
        margin-top: 30px;
    }
    .card {
        background: #fff;
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        color: #000;
    }
    .footer {
        text-align: center;
        font-size: 0.8em;
        color: #666;
        margin-top: 50px;
    }
    body {
        background-color: #f8f9fa;
        color: #000;
    }
    .stButton>button {
        background-color: #000;
        color: #fff;
        border-radius: 5px;
        font-weight: bold;
        transition: background-color 0.3s;
    }
    .stButton>button:hover {
        background-color: #333;
    }
    .stTextInput>div>div>input {
        border-radius: 5px;
        border: 1px solid #ccc;
        background-color: #fff !important;
        color: #000 !important;
        transition: border-color 0.3s;
    }
    .stTextInput>div>div>input:focus {
        border-color: #000;
    }
    .stRadio>div {
        color: #000 !important;
    }
    .stRadio label {
        color: #000 !important;
    }
    .stSelectbox>div>div {
        color: #000 !important;
    }
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #000 !important;
    }
    .stMarkdown p {
        color: #000 !important;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="LeakGraph", layout="wide", page_icon="🕸")

# Main Header with bold, oversized text
st.markdown('<div class="main-header">🕸 LeakGraph</div>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2em; color: #666;">Data Breach Network Analyzer</p>', unsafe_allow_html=True)

# Sidebar for navigation with improved design
st.sidebar.markdown("""
<div style="text-align: center; padding: 10px; color: black;">
    <h2>🕸 Navigation</h2>
</div>
""", unsafe_allow_html=True)
page = st.sidebar.radio("", ["🏠 Home", "📤 Upload & Analyze", "🔍 Breach Check", "📊 Graph Visualization"], help="Select a section to navigate.")

# Add some spacing and info
st.sidebar.markdown("---")
st.sidebar.markdown("**Tips:**")
st.sidebar.markdown("- Upload CSV files for analysis.")
st.sidebar.markdown("- Check breaches with external APIs.")
st.sidebar.markdown("- Visualize and export graphs.")

if page == "🏠 Home":
    st.markdown('<div class="section-header">Welcome to LeakGraph</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="card">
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
    </div>
    """, unsafe_allow_html=True)

elif page == "📤 Upload & Analyze":
    st.markdown('<div class="section-header">Upload & Analyze Breach Data</div>', unsafe_allow_html=True)
    
    with st.container():
        uploaded_file = st.file_uploader("Upload Breach Data (CSV)", type="csv")
        if uploaded_file:
            service = DataIngestionService()
            identities = service.load_from_csv(uploaded_file, "Uploaded")
            
            st.markdown(f'<p style="font-size: 1.5em; color: #000;">Loaded {len(identities)} identities</p>', unsafe_allow_html=True)
            
            # Display sample data in a card
            df = pd.DataFrame([id.to_dict() for id in identities])
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.dataframe(df.head(10))
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Correlation options
            st.markdown('<div class="section-header">Correlation Settings</div>', unsafe_allow_html=True)
            st.markdown("""
            Choose how to correlate identities:
            - **Exact**: Matches identical attributes (e.g., same password).
            - **Fuzzy**: Matches similar attributes (e.g., similar usernames) with a threshold.
            - **Hybrid**: Combines exact and fuzzy for best results.
            """)
            strategy = st.selectbox("Correlation Strategy", ["Exact", "Fuzzy", "Hybrid"], help="Select correlation method.")
            if strategy == "Fuzzy":
                threshold = st.slider("Similarity Threshold (0-100)", 50, 100, 80, help="Higher values require closer matches.")
                engine = CorrelationEngine(HybridMatchStrategy(threshold))
            else:
                engine = CorrelationEngine(HybridMatchStrategy())
            
            if st.button("Analyze", help="Process the data and find correlations."):
                with st.spinner("Analyzing data..."):
                    correlations = engine.process(identities)
                st.markdown(f'<p style="font-size: 1.2em; color: black;">Found {len(correlations)} correlations</p>', unsafe_allow_html=True)
                
                builder = GraphBuilder()
                graph = builder.build(identities, correlations)
                
                analyzer = GraphAnalyzer()
                high_risk = analyzer.get_high_risk_nodes(graph)
                st.markdown(f'<p style="font-size: 1.2em; color: black;">High-risk identities: {high_risk}</p>', unsafe_allow_html=True)
                
                # Store in session state
                st.session_state['graph'] = graph
                st.session_state['identities'] = identities
                st.session_state['correlations'] = correlations
                
                st.success("Analysis complete! Go to Graph Visualization to explore.")

elif page == "🔍 Breach Check":
    st.markdown('<div class="section-header">🔍 Check Your Account in Breaches</div>', unsafe_allow_html=True)
    
    with st.container():
        col1, col2 = st.columns([2, 1])
        with col1:
            account = st.text_input("Enter email or username:", placeholder="e.g., example@email.com")
        with col2:
            api_choice = st.selectbox("Select API:", ["breachdirectory", "haveibeenpwned"], help="Choose the breach database to query.")
        
        if st.button("🔎 Search", help="Click to check for breaches"):
            if account:
                with st.spinner("🔄 Searching for breaches... Please wait."):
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
                            st.success("✅ Search completed!")
                            
                            if api_choice == "breachdirectory":
                                st.markdown('<div class="card">', unsafe_allow_html=True)
                                st.markdown("### 📊 Result from BreachDirectory")
                                if "result" in data and data["result"]:
                                    for item in data["result"]:
                                        st.markdown(f"**Breach:** {item.get('title', 'Unknown')}")
                                        st.markdown(f"**Date:** {item.get('breachDate', 'N/A')}")
                                        st.markdown(f"**Description:** {item.get('description', 'No details')}")
                                        st.markdown("---")
                                else:
                                    st.markdown("**No breaches found.**")
                                st.markdown('</div>', unsafe_allow_html=True)
                            
                            elif api_choice == "haveibeenpwned":
                                st.markdown('<div class="card">', unsafe_allow_html=True)
                                st.markdown("### 📈 Breaches from HaveIBeenPwned")
                                if data:
                                    for breach in data:
                                        with st.expander(f"🚨 {breach['Name']} ({breach['BreachDate']})"):
                                            st.write(f"**Domain:** {breach.get('Domain', 'N/A')}")
                                            st.write(f"**Description:** {breach.get('Description', 'No description')}")
                                            st.write(f"**PwnCount:** {breach.get('PwnCount', 'N/A')}")
                                else:
                                    st.markdown("**No breaches found.**")
                                st.markdown('</div>', unsafe_allow_html=True)
                        
                        elif response.status_code == 404 and api_choice == "haveibeenpwned":
                            st.info("ℹ️ No breaches found for this account.")
                        else:
                            st.error("❌ API request failed. Please try again.")
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Please enter an account to search.")

elif page == "📊 Graph Visualization":
    st.markdown('<div class="section-header">Graph Visualization</div>', unsafe_allow_html=True)
    
    if 'graph' not in st.session_state:
        st.warning("Please upload and analyze data first.")
    else:
        graph = st.session_state['graph']
        identities = st.session_state['identities']
        
        # Filters in a card
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Filters")
        st.markdown("Filter the graph by breach source or relation type to focus on specific data.")
        col1, col2 = st.columns(2)
        with col1:
            breach_filter = st.multiselect("Filter by Breach Source", list(set(id.breach_source for id in identities if id.breach_source)), help="Select sources to include.")
        with col2:
            relation_filter = st.multiselect("Filter by Relation Type", list(set(nx.get_edge_attributes(graph, 'relation').values())), help="Select relation types to include.")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Apply filters
        filtered_graph = graph.copy()
        if breach_filter:
            nodes_to_keep = [i for i, id in enumerate(identities) if id.breach_source in breach_filter]
            filtered_graph = filtered_graph.subgraph(nodes_to_keep).copy()
        if relation_filter:
            edges_to_remove = [(u, v) for u, v, d in filtered_graph.edges(data=True) if d['relation'] not in relation_filter]
            filtered_graph.remove_edges_from(edges_to_remove)
        
        # Visualization in a card
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Interactive Network Graph")
        st.markdown("Hover over nodes for details. Zoom and pan to explore.")
        visualizer = GraphVisualizer()
        try:
            fig = visualizer.plot_interactive(filtered_graph)
            st.plotly_chart(fig, use_container_width=True)
        except AttributeError:
            st.error("Graph visualization module error. Please check the code.")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Export options
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Export")
        st.markdown("Download the graph as PNG or JSON for further analysis.")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Download Graph as PNG", help="Save as image."):
                import io
                import matplotlib.pyplot as plt
                pos = nx.spring_layout(filtered_graph)
                plt.figure(figsize=(10, 8))
                nx.draw(filtered_graph, pos, with_labels=True, node_color='lightblue', font_size=8)
                buf = io.BytesIO()
                plt.savefig(buf, format='png')
                buf.seek(0)
                st.download_button("Download PNG", buf, "leak_graph.png", "image/png")
        with col2:
            if st.button("Download Graph as JSON", help="Save as data file."):
                graph_data = nx.node_link_data(filtered_graph)
                st.download_button("Download JSON", pd.Series(graph_data).to_json(), "leak_graph.json", "application/json")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Statistics
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Statistics")
        st.markdown("Key metrics of the graph.")
        st.markdown(f"**Nodes:** {filtered_graph.number_of_nodes()} (Identities)")
        st.markdown(f"**Edges:** {filtered_graph.number_of_edges()} (Connections)")
        degrees = dict(filtered_graph.degree())
        if degrees:
            st.markdown(f"**Average Degree:** {sum(degrees.values()) / len(degrees):.2f} (Avg connections per node)")
            st.markdown(f"**Max Degree:** {max(degrees.values())} (Most connected node)")
        st.markdown('</div>', unsafe_allow_html=True)

# Footer with developer info
st.markdown("""
<div class="footer">
    Developed by <strong>Ahsan Malik</strong> | GitHub: <a href="https://github.com/ahsan1o" target="_blank">ahsan1o</a>
</div>
""", unsafe_allow_html=True)

"""
API Endpoints

Provides REST API for querying the graph.
"""

from fastapi import FastAPI, HTTPException
from typing import List
import networkx as nx

app = FastAPI(title="LeakGraph API")

# Placeholder for graph storage (in production, use a database)
graph_store: Optional[nx.Graph] = None

@app.post("/load-data")
def load_data(identities: List[Dict], correlations: List[Dict]):
    # Load and build graph
    from ..graph.builder import GraphBuilder
    from ..data.models import Identity
    from ..core.correlation import ExactMatchStrategy, CorrelationEngine
    
    id_objs = [Identity(**id_dict) for id_dict in identities]
    engine = CorrelationEngine(ExactMatchStrategy())
    corr = engine.process(id_objs)
    builder = GraphBuilder()
    global graph_store
    graph_store = builder.build(id_objs, corr)
    return {"message": "Graph loaded"}

@app.get("/high-risk")
def get_high_risk():
    if not graph_store:
        raise HTTPException(status_code=404, detail="Graph not loaded")
    from ..graph.builder import GraphAnalyzer
    analyzer = GraphAnalyzer()
    return {"high_risk_nodes": analyzer.get_high_risk_nodes(graph_store)}

# Future: Add more endpoints

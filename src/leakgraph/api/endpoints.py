"""
API Endpoints

Provides REST API for querying the graph and external breach data.
"""

from fastapi import FastAPI, HTTPException
from typing import List, Dict, Optional
import networkx as nx
import requests

app = FastAPI(title="LeakGraph API")

# Placeholder for graph storage (in production, use a database)
graph_store: Optional[nx.Graph] = None

@app.post("/load-data")
def load_data(identities: List[Dict], correlations: List[Dict]):
    # Load and build graph
    from leakgraph.graph.builder import GraphBuilder
    from leakgraph.data.models import Identity
    from leakgraph.core.correlation import ExactMatchStrategy, CorrelationEngine, HybridMatchStrategy
    
    id_objs = [Identity(**id_dict) for id_dict in identities]
    engine = CorrelationEngine(HybridMatchStrategy())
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

@app.get("/check-breach/{account}")
def check_breach(account: str, api: str = "breachdirectory"):
    """
    Check if an account appears in breaches using selected API.
    Options: breachdirectory, haveibeenpwned
    """
    if api == "breachdirectory":
        return check_breachdirectory(account)
    elif api == "haveibeenpwned":
        return check_haveibeenpwned(account)
    else:
        raise HTTPException(status_code=400, detail="Invalid API")

def check_breachdirectory(account: str):
    url = f"https://breachdirectory.p.rapidapi.com/?func=auto&term={account}"
    headers = {
        "x-rapidapi-host": "breachdirectory.p.rapidapi.com",
        "x-rapidapi-key": "e6b0fe4121mshc941a227db7045dp193750jsnaa5cfdf7a7b4"  # Replace with your key
    }
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            return {"account": account, "api": "breachdirectory", "result": data}
        else:
            raise HTTPException(status_code=response.status_code, detail="API request failed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def check_haveibeenpwned(account: str):
    url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{account}"
    headers = {"hibp-api-key": "your_hibp_api_key"}  # Replace with HIBP key if needed
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            return {"account": account, "api": "haveibeenpwned", "breaches": data}
        elif response.status_code == 404:
            return {"account": account, "api": "haveibeenpwned", "breaches": []}
        else:
            raise HTTPException(status_code=response.status_code, detail="API request failed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Future: Add more endpoints

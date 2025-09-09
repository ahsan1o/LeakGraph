#!/usr/bin/env python3
"""
LeakGraph: Mapping Hidden Connections in Data Breaches

This script ingests breach data, correlates identities based on shared attributes
(emails, usernames, passwords, etc.), and builds a network graph to visualize
relationships across leaks.
"""

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from typing import List, Dict, Set
import os

class LeakGraph:
    def __init__(self):
        self.graph = nx.Graph()
        self.identities = {}  # Maps identity ID to attributes
        self.breaches = {}    # Maps breach name to list of identities

    def load_breach_data(self, file_path: str, breach_name: str):
        """
        Load breach data from a CSV file.
        Expected columns: email, username, password, recovery_phone, etc.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Breach data file not found: {file_path}")

        df = pd.read_csv(file_path)
        identities = []
        for _, row in df.iterrows():
            identity = {
                'email': row.get('email'),
                'username': row.get('username'),
                'password': row.get('password'),
                'recovery_phone': row.get('recovery_phone'),
                'breach': breach_name
            }
            identities.append(identity)
            self.identities[len(self.identities)] = identity

        self.breaches[breach_name] = identities
        print(f"Loaded {len(identities)} identities from {breach_name}")

    def correlate_identities(self):
        """
        Correlate identities based on shared attributes.
        Adds edges to the graph for connections.
        """
        # Add nodes
        for idx, identity in self.identities.items():
            self.graph.add_node(idx, **identity)

        # Find correlations
        for i, id1 in self.identities.items():
            for j, id2 in self.identities.items():
                if i >= j:  # Avoid duplicate checks
                    continue
                if self._are_related(id1, id2):
                    self.graph.add_edge(i, j, relation=self._get_relation_type(id1, id2))

    def _are_related(self, id1: Dict, id2: Dict) -> bool:
        """
        Check if two identities are related based on shared attributes.
        """
        shared_attrs = []
        if id1.get('email') and id1['email'] == id2.get('email'):
            shared_attrs.append('email')
        if id1.get('password') and id1['password'] == id2.get('password'):
            shared_attrs.append('password')
        if id1.get('recovery_phone') and id1['recovery_phone'] == id2.get('recovery_phone'):
            shared_attrs.append('recovery_phone')
        # Add more correlation logic as needed
        return len(shared_attrs) > 0

    def _get_relation_type(self, id1: Dict, id2: Dict) -> str:
        """
        Determine the type of relation between two identities.
        """
        if id1.get('password') == id2.get('password'):
            return 'shared_password'
        if id1.get('email') == id2.get('email'):
            return 'shared_email'
        return 'other'

    def visualize_graph(self, output_file: str = 'leak_graph.png'):
        """
        Visualize the graph and save to file.
        """
        pos = nx.spring_layout(self.graph)
        nx.draw(self.graph, pos, with_labels=True, node_color='lightblue', font_size=8)
        plt.savefig(output_file)
        plt.show()
        print(f"Graph saved to {output_file}")

    def get_high_risk_identities(self) -> List[int]:
        """
        Identify high-risk identities (e.g., those with many connections).
        """
        degrees = dict(self.graph.degree())
        sorted_degrees = sorted(degrees.items(), key=lambda x: x[1], reverse=True)
        return [node for node, deg in sorted_degrees if deg > 2]  # Threshold for high risk

if __name__ == "__main__":
    lg = LeakGraph()

    # Example: Load sample breach data (replace with real files)
    # lg.load_breach_data('data/facebook_breach.csv', 'Facebook')
    # lg.load_breach_data('data/netflix_breach.csv', 'Netflix')
    # lg.load_breach_data('data/forum_breach.csv', 'OldForum')

    # For demo, add some sample data
    lg.identities = {
        0: {'email': 'ahsan.malik@gmail.com', 'password': 'password123', 'breach': 'Facebook'},
        1: {'username': 'ahsan_abbas', 'password': 'password123', 'breach': 'Netflix'},
        2: {'username': 'abbas93', 'email': 'ahsan.malik@gmail.com', 'breach': 'OldForum'}
    }
    for idx, identity in lg.identities.items():
        lg.graph.add_node(idx, **identity)

    lg.correlate_identities()
    lg.visualize_graph()
    high_risk = lg.get_high_risk_identities()
    print(f"High-risk identities: {high_risk}")

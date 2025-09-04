"""
Correlation Engine

This module implements the core business logic for correlating identities.
Uses Strategy Pattern for different correlation methods.
"""

from typing import List, Dict, Protocol, Optional
from leakgraph.data.models import Identity
from abc import ABC, abstractmethod
from fuzzywuzzy import fuzz

class CorrelationStrategy(ABC):
    """
    Strategy interface for correlation methods.
    Interface Segregation: Clients implement only needed methods.
    """

    @abstractmethod
    def correlate(self, identities: List[Identity]) -> List[Dict]:
        pass

class ExactMatchStrategy(CorrelationStrategy):
    """
    Correlates based on exact matches of attributes.
    """

    def correlate(self, identities: List[Identity]) -> List[Dict]:
        correlations = []
        for i, id1 in enumerate(identities):
            for j, id2 in enumerate(identities):
                if i >= j:
                    continue
                relation = self._find_relation(id1, id2)
                if relation:
                    correlations.append({
                        'identity1': i,
                        'identity2': j,
                        'relation_type': relation
                    })
        return correlations

    def _find_relation(self, id1: Identity, id2: Identity) -> Optional[str]:
        if id1.password and id1.password == id2.password:
            return 'shared_password'
        if id1.email and id1.email == id2.email:
            return 'shared_email'
        if id1.recovery_phone and id1.recovery_phone == id2.recovery_phone:
            return 'shared_recovery_phone'
        if id1.ip_address and id1.ip_address == id2.ip_address:
            return 'shared_ip'
        return None

class FuzzyMatchStrategy(CorrelationStrategy):
    """
    Correlates based on fuzzy matches of attributes (e.g., similar usernames).
    """

    def __init__(self, threshold: int = 80):
        self.threshold = threshold  # Similarity score threshold (0-100)

    def correlate(self, identities: List[Identity]) -> List[Dict]:
        correlations = []
        for i, id1 in enumerate(identities):
            for j, id2 in enumerate(identities):
                if i >= j:
                    continue
                relation = self._find_fuzzy_relation(id1, id2)
                if relation:
                    correlations.append({
                        'identity1': i,
                        'identity2': j,
                        'relation_type': relation
                    })
        return correlations

    def _find_fuzzy_relation(self, id1: Identity, id2: Identity) -> Optional[str]:
        if id1.username and id2.username and isinstance(id1.username, str) and isinstance(id2.username, str):
            score = fuzz.ratio(id1.username, id2.username)
            if score >= self.threshold:
                return f'fuzzy_username_{score}'
        if id1.email and id2.email and isinstance(id1.email, str) and isinstance(id2.email, str):
            score = fuzz.ratio(id1.email, id2.email)
            if score >= self.threshold:
                return f'fuzzy_email_{score}'
        if id1.ip_address and id2.ip_address and isinstance(id1.ip_address, str) and isinstance(id2.ip_address, str):
            score = fuzz.ratio(id1.ip_address, id2.ip_address)
            if score >= self.threshold:
                return f'fuzzy_ip_{score}'
        return None

class HybridMatchStrategy(CorrelationStrategy):
    """
    Combines exact and fuzzy matching for better accuracy.
    """

    def __init__(self, fuzzy_threshold: int = 80):
        self.exact_strategy = ExactMatchStrategy()
        self.fuzzy_strategy = FuzzyMatchStrategy(fuzzy_threshold)

    def correlate(self, identities: List[Identity]) -> List[Dict]:
        correlations = []
        exact_corrs = self.exact_strategy.correlate(identities)
        fuzzy_corrs = self.fuzzy_strategy.correlate(identities)
        # Merge and deduplicate
        seen = set()
        for corr in exact_corrs + fuzzy_corrs:
            key = (corr['identity1'], corr['identity2'])
            if key not in seen:
                correlations.append(corr)
                seen.add(key)
        return correlations

class CorrelationEngine:
    """
    Main engine for correlation.
    Dependency Inversion: Depends on abstraction (CorrelationStrategy).
    """

    def __init__(self, strategy: CorrelationStrategy):
        self.strategy = strategy

    def set_strategy(self, strategy: CorrelationStrategy):
        self.strategy = strategy

    def process(self, identities: List[Identity]) -> List[Dict]:
        return self.strategy.correlate(identities)

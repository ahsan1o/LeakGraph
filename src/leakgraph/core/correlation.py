"""
Correlation Engine

This module implements the core business logic for correlating identities.
Uses Strategy Pattern for different correlation methods.
"""

from typing import List, Dict, Protocol, Optional
from ..data.models import Identity
from abc import ABC, abstractmethod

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
        return None

class FuzzyMatchStrategy(CorrelationStrategy):
    """
    Placeholder for fuzzy matching (e.g., similar usernames).
    """

    def correlate(self, identities: List[Identity]) -> List[Dict]:
        # Implement fuzzy logic here
        return []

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

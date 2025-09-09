"""
Data Models and Ingestion Module

This module handles data structures for identities and breach data,
as well as ingestion from various sources.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
import pandas as pd
import os
import io

@dataclass
class Identity:
    """
    Represents an identity from a breach.
    Follows Single Responsibility: Only holds data.
    """
    email: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    recovery_phone: Optional[str] = None
    ip_address: Optional[str] = None  # New attribute
    breach_source: Optional[str] = None

    def to_dict(self) -> Dict:
        return {
            'email': self.email,
            'username': self.username,
            'password': self.password,
            'recovery_phone': self.recovery_phone,
            'ip_address': self.ip_address,
            'breach_source': self.breach_source
        }

class DataIngestionService:
    """
    Service for ingesting breach data.
    Open-Closed: Can extend for new formats without modifying core.
    """

    def load_from_csv(self, file_path_or_uploaded, breach_name: str) -> List[Identity]:
        """
        Load identities from a CSV file path or Streamlit UploadedFile.
        """
        if isinstance(file_path_or_uploaded, str):
            if not os.path.exists(file_path_or_uploaded):
                raise FileNotFoundError(f"File not found: {file_path_or_uploaded}")
            df = pd.read_csv(file_path_or_uploaded)
        else:  # Streamlit UploadedFile
            df = pd.read_csv(io.BytesIO(file_path_or_uploaded.read()))
        
        identities = []
        for _, row in df.iterrows():
            identity = Identity(
                email=row.get('email'),
                username=row.get('username'),
                password=row.get('password'),
                recovery_phone=row.get('recovery_phone'),
                ip_address=row.get('ip_address'),
                breach_source=breach_name
            )
            identities.append(identity)
        return identities

    # Future: Add load_from_api, load_from_json, etc.

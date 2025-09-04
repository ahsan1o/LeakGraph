"""
Utilities and Configuration
"""

import os
from typing import Dict

class Config:
    """
    Configuration class.
    """

    DATA_DIR = os.path.join(os.path.dirname(__file__), '../../data')
    OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../../output')

def ensure_dirs():
    os.makedirs(Config.DATA_DIR, exist_ok=True)
    os.makedirs(Config.OUTPUT_DIR, exist_ok=True)

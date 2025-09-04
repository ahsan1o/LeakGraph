"""
Setup script for packaging.
"""

from setuptools import setup, find_packages

setup(
    name="leakgraph",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "pandas",
        "networkx",
        "matplotlib",
        "fastapi",
        "uvicorn",
        "streamlit",
        "scikit-learn",  # For future ML features
    ],
)

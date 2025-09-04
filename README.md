# LeakGraph

LeakGraph is an OSINT and cybersecurity analysis tool that maps hidden connections in data breaches. Unlike traditional tools that treat breaches in isolation, LeakGraph builds a network graph of identities to reveal correlations across multiple leaks, such as shared passwords, emails, or recovery information.

## Features

- **Data Ingestion**: Load breach data from CSV files (supports email, username, password, recovery_phone, ip_address).
- **Identity Correlation**: Detect relationships using exact matches, fuzzy matches (e.g., similar usernames), or hybrid strategies.
- **Graph Visualization**: Generate static and interactive graphs of breach connections.
- **Risk Analysis**: Identify high-risk identities with many connections.
- **API Integration**: Check breaches via BreachDirectory or HaveIBeenPwned APIs.
- **Modular Architecture**: Built with SOLID principles and design patterns for extensibility.
- **Web UI**: Simple Streamlit app for uploading data, querying APIs, and visualizing graphs.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/ahsan1o/LeakGraph.git
   cd LeakGraph
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

   Or install in editable mode:
   ```bash
   pip install -e .
   ```

## Usage

### Command Line
Run the main script to process sample data:
```bash
python -m leakgraph.main
```

This will:
- Load sample breach data from `data/sample_breaches.csv`
- Correlate identities
- Build a graph
- Identify high-risk nodes
- Save a visualization to `output/leak_graph.png`

### Web UI
Launch the Streamlit app:
```bash
streamlit run src/leakgraph/ui/app.py
```

Upload a CSV file and view the graph interactively.

### API
Start the FastAPI server:
```bash
uvicorn leakgraph.api.endpoints:app --reload
```

Endpoints:
- `POST /load-data`: Load identities and correlations.
- `GET /high-risk`: Get high-risk nodes.

## API Integration

LeakGraph integrates with free APIs for real-time breach checks. Users can switch between them.

- **BreachDirectory (via RapidAPI)**: Free tier available. Uses the provided key; sign up at [RapidAPI](https://rapidapi.com/breachdirectory/api/breachdirectory) for your own.
- **HaveIBeenPwned**: Free for personal use (rate-limited). Get API key at [haveibeenpwned.com](https://haveibeenpwned.com/API/Key).

Replace API keys in `src/leakgraph/api/endpoints.py` and `src/leakgraph/ui/app.py`.

### Usage
- **API Endpoint**: `GET /check-breach/{account}?api=breachdirectory` (or `haveibeenpwned`)
- **Web UI**: Select API and enter account to check breaches.

## Project Structure

```
src/leakgraph/
├── data/          # Data models and ingestion
├── core/          # Business logic (correlation)
├── graph/         # Graph building and analysis
├── visualization/ # Plotting and exports
├── api/           # REST API endpoints
├── ui/            # Web UI (Streamlit)
├── utils/         # Configuration and helpers
└── main.py        # Entry point
data/              # Sample datasets
output/            # Generated files
tests/             # Unit tests
```

## Architecture Principles

- **SOLID**: Single Responsibility, Open-Closed, Liskov Substitution, Interface Segregation, Dependency Inversion.
- **Design Patterns**: Strategy (for correlation), Factory (for graphs).
- **Layered**: Data, Business, Presentation layers.

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Make changes and add tests.
4. Submit a pull request.

## License

MIT License - see LICENSE file.

## Disclaimer

This tool is for educational and ethical cybersecurity research only. Do not use for illegal activities. Handle data responsibly and comply with privacy laws.
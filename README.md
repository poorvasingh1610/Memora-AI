# Memora AI
### Conflict-Aware Long-Term AI Memory

Memora AI is an AI-powered memory management system designed to store, organize, track and retrieve evolving information while identifying contradictions between new and previously stored facts.

Unlike conventional systems that simply overwrite old information, Memora AI maintains temporal history, tracks information sources, evaluates evidence reliability and flags uncertain conflicts for human review.

## Problem Statement

AI systems and knowledge repositories often struggle to maintain consistent long-term information. When new information contradicts previously stored facts, blindly overwriting existing data can lead to loss of context, unreliable answers and incorrect decisions.

Memora AI addresses this challenge through conflict-aware memory management, source provenance and temporal tracking.

## Key Features

- **AI-Powered Fact Extraction:** Extracts structured information from natural-language text using an LLM.
- **Conflict Detection:** Identifies contradictions between newly extracted facts and existing memories.
- **Duplicate Detection:** Recognizes repeated information and records corroborating sources.
- **Temporal Memory:** Maintains historical and current versions of facts.
- **Source Provenance:** Tracks the source and supporting evidence associated with stored information.
- **Confidence Scoring:** Calculates heuristic confidence scores using source reliability, corroboration and conflict-related factors.
- **Human-in-the-Loop Resolution:** Flags uncertain conflicts and allows users to manually resolve them.
- **Contextual Memory Retrieval:** Retrieves current facts, historical information and facts applicable to a specified date.
- **Memory Graph:** Visualizes relationships between entities, attributes and stored facts.
- **Evaluation Dashboard:** Displays memory statistics, source coverage, confidence distributions and record-level information.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM | Llama 3.2 (3B) through Ollama |
| Database | SQLite |
| Data Processing | Python |
| Graph Visualization | NetworkX and Plotly |
| Document Processing | PyPDF |
| Data Analysis | Pandas |

## System Architecture

Memora AI follows a modular architecture:

1. **Input Layer:** Accepts information through the application interface.
2. **Extraction Layer:** Uses an LLM to extract structured facts from the input.
3. **Memory Layer:** Stores facts, sources, evidence and temporal information in SQLite.
4. **Conflict Engine:** Compares new facts with existing memories and determines whether to insert, duplicate, replace, modify, coexist, reject or flag them.
5. **Confidence Engine:** Calculates heuristic confidence scores based on evidence and source reliability.
6. **Resolution Layer:** Supports human decisions for unresolved conflicts.
7. **Retrieval Layer:** Retrieves current, historical and date-specific information.
8. **Visualization Layer:** Displays memory statistics, conflict information, evaluation results and knowledge graph relationships.

## How It Works

A typical Memora AI workflow:

1. A user submits new information.
2. The LLM extracts structured facts, including entity, attribute and value.
3. The system checks whether related information already exists.
4. The conflict engine evaluates the new information against existing memories.
5. Depending on the evidence, the system stores, updates, preserves, rejects or flags the new information.
6. Source details and temporal information are maintained.
7. Users can retrieve current facts, review historical changes or resolve conflicts manually.

## Project Structure

```text
Memora-AI/
│
├── app.py
├── config.py
├── ui_kit.py
├── requirements.txt
├── .gitignore
│
├── core/
│   ├── confidence.py
│   ├── conflict_engine.py
│   ├── database.py
│   ├── demo.py
│   ├── extractor.py
│   ├── llm.py
│   ├── pipeline.py
│   ├── resolution.py
│   └── retrieval.py
│
├── views/
│   ├── overview.py
│   ├── add_memory.py
│   ├── memory_explorer.py
│   ├── chat.py
│   ├── conflict_centre.py
│   ├── memory_graph.py
│   └── evaluation.py
│
├── tests/
│   ├── test_database.py
│   ├── test_conflict_engine.py
│   ├── test_extractor.py
│   ├── test_pipeline.py
│   ├── test_resolution.py
│   └── test_retrieval.py
│
└── .streamlit/
    └── config.toml
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Ollama installed locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/Memora-AI.git
cd Memora-AI
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Ollama

Start the Ollama service and download the required model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running before using the application.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Testing

The project includes standalone test scripts covering:

- Database operations
- Conflict detection
- Manual conflict resolution
- Memory retrieval
- End-to-end pipeline execution
- LLM-based fact extraction

Run the tests from the project root on Windows:

```bash
python -m tests.test_database
python -m tests.test_conflict_engine
python -m tests.test_resolution
python -m tests.test_retrieval
python -m tests.test_pipeline
python -m tests.test_extractor
```

Ollama must be running for the extraction test.

## Evaluation

The application includes an evaluation dashboard that displays:

- Total stored memories
- Current and historical memory distribution
- Conflict and duplicate statuses
- Source and evidence coverage
- Heuristic confidence score distribution
- Source-wise memory distribution

The standalone test scenarios also validate different memory decisions, temporal retrieval and conflict resolution.

**Note:** The confidence score is a heuristic evidence score, not a statistically calibrated probability. The current retrieval implementation uses lexical matching rather than a fully integrated semantic vector-search pipeline. The dashboard's coverage metrics should not be interpreted as model accuracy.

## Limitations and Future Scope

Potential improvements include:

- Semantic retrieval using vector embeddings.
- Benchmark-based evaluation with precision, recall and F1-score.
- Confidence-score calibration.
- Improved entity resolution and fact validation.
- Larger-scale performance and concurrency testing.
- Support for additional document formats and memory sources.

## Project Goal

Memora AI aims to make AI memory more reliable, transparent and context-aware by preserving information history, tracking evidence and handling contradictions instead of silently overwriting knowledge.

---

**Memora AI — Remembering information is easy. Remembering what is reliable is the challenge.**
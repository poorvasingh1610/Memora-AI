
# Memora AI — System Architecture

## Architecture Overview

The following diagram illustrates the flow of information through Memora AI, from user input and LLM-based fact extraction to conflict detection, persistent storage, retrieval and visualization.

```mermaid
flowchart TD
    A["User Input<br/>Text / Documents"] --> B["Streamlit Application"]

    B --> C["Memory Pipeline"]
    C --> D["Text Chunking"]
    D --> E["LLM Fact Extractor<br/>Ollama · Llama 3.2 3B"]

    E --> F["Structured Facts<br/>Entity · Attribute · Value"]

    F --> G["Conflict Engine"]

    G --> H{"Memory Decision"}

    H -->|New fact| I["Insert"]
    H -->|Same value| J["Duplicate / Corroborate"]
    H -->|Newer reliable fact| K["Replace / Modify"]
    H -->|Older information| L["Coexist"]
    H -->|Unreliable information| M["Reject"]
    H -->|Uncertain contradiction| N["Flag for Review"]

    I --> O["SQLite Memory Database"]
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O

    P["Confidence Engine"] -.-> G
    Q["Source Provenance"] -.-> O

    O --> R["Memory Retrieval"]
    R --> S["AI Memory Chat"]
    R --> T["Current / Historical / As-of Queries"]

    N --> U["Human-in-the-Loop Resolution"]
    U --> O

    O --> V["Visualization Layer"]
    V --> W["Memory Explorer"]
    V --> X["Memory Graph"]
    V --> Y["Evaluation Dashboard"]
    V --> Z["Overview & Conflict Centre"]
```

## Core Components

| Component | Responsibility |
|---|---|
| Streamlit Application | User interface and interaction |
| Memory Pipeline | Coordinates input processing |
| LLM Fact Extractor | Converts natural language into structured facts |
| Conflict Engine | Determines how new facts relate to existing memories |
| Confidence Engine | Calculates heuristic confidence scores |
| Source Provenance | Tracks source and supporting evidence |
| SQLite Database | Persists memories, sources and conflicts |
| Memory Retrieval | Retrieves current and historical information |
| Resolution Module | Supports manual conflict resolution |
| Visualization Layer | Displays memory records, graph and evaluation metrics |

## Data Flow

1. Users submit information through the application.
2. The pipeline processes the input and prepares text for extraction.
3. Ollama extracts structured facts using the configured LLM.
4. The conflict engine compares new facts with existing memories.
5. The system makes a memory decision based on the available evidence and source reliability.
6. Memory records, sources and conflict information are stored in SQLite.
7. Uncertain conflicts can be reviewed and resolved by a human.
8. The retrieval layer answers queries using stored memory.
9. The visualization layer presents memory history, relationships and evaluation statistics.

## Design Principle

Memora AI follows a conflict-aware memory management approach: new information should not automatically overwrite existing knowledge. Instead, the system evaluates evidence, preserves temporal history and requests human intervention when the available information is insufficient to establish a reliable decision.

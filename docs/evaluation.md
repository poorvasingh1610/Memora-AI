# Memora AI — Testing and Evaluation Report

## 1. Evaluation Overview

Memora AI was evaluated through standalone test scripts and end-to-end scenarios designed to validate its memory management, conflict detection, temporal retrieval, source tracking and LLM-based fact extraction capabilities.

The evaluation focuses on functional correctness and decision-making behaviour rather than claiming an unmeasured model accuracy score.

## 2. Testing Environment

| Component | Configuration |
|---|---|
| Programming Language | Python 3.12.5 |
| LLM Runtime | Ollama |
| Language Model | Llama 3.2 3B |
| Database | SQLite |
| Application Framework | Streamlit |
| Test Framework | Standalone Python assertion scripts |

## 3. Test Coverage

Six standalone test scripts were executed successfully.

| Test Module | Functionality Evaluated | Result |
|---|---|---|
| test_database.py | Database operations and memory storage | Passed |
| test_conflict_engine.py | Memory decisions and conflict detection | Passed |
| test_resolution.py | Manual conflict resolution | Passed |
| test_retrieval.py | Current, historical and date-specific retrieval | Passed |
| test_pipeline.py | End-to-end memory processing pipeline | Passed |
| test_extractor.py | LLM-based structured fact extraction | Passed |

**Overall result: 6 out of 6 standalone test scripts completed successfully.**

Note: These are standalone assertion scripts, not pytest-discovered test functions. Running `python -m pytest tests/ -v` collected zero tests.

## 4. Functional Evaluation Scenarios

### Scenario 1: New Information Insertion

**Input:** Server A is running Python 3.10.

**Expected behaviour:** Store the new fact when no existing memory is available.

**Observed result:** The system inserted the fact successfully.

### Scenario 2: Newer Information Replaces Older Information

**Input:** Server A was upgraded to Python 3.12.

**Expected behaviour:** Replace the current value while preserving the previous value as historical information.

**Observed result:** Python 3.12 became current, while Python 3.10 was retained as historical information.

### Scenario 3: Duplicate Detection

**Input:** An Ops email independently reports that Server A uses Python 3.12.

**Expected behaviour:** Identify the repeated value and record corroborating evidence rather than creating an unnecessary conflicting memory.

**Observed result:** The system identified the duplicate and recorded corroboration.

### Scenario 4: Conflicting Information

**Input:** A less reliable Legacy Wiki source reports Python 3.11.

**Expected behaviour:** Flag the contradiction when the available evidence cannot confidently establish which value is correct.

**Observed result:** The system flagged the conflict for manual review instead of silently overwriting the existing value.

### Scenario 5: Historical Retrieval

**Query:** What Python version did Server A use in January 2026?

**Expected behaviour:** Return the version valid during the requested period.

**Observed result:** The system returned Python 3.10 with its source and validity period.

### Scenario 6: Unknown Entity Retrieval

**Query:** Which Python version does Server Z use?

**Expected behaviour:** Avoid generating unsupported information when no matching memory exists.

**Observed result:** The system returned a not-found response.

### Scenario 7: Unresolved Conflict Retrieval

**Query:** Which Python version does Server A currently use?

**Expected behaviour:** Communicate uncertainty when contradictory information remains unresolved.

**Observed result:** The retrieval layer reported both Python 3.12 and Python 3.11, along with their sources and confidence scores, rather than presenting an unsupported definitive answer.

## 5. Evaluation Dashboard Metrics

The application includes an evaluation dashboard that provides visibility into:

- Total stored memories.
- Current, historical, duplicate and conflicted records.
- Source coverage.
- Evidence coverage.
- Date coverage.
- Heuristic confidence score distribution.
- Source-wise memory distribution.

These metrics describe the stored memory records and their evidence completeness. They should not be interpreted as independent measures of extraction accuracy.

## 6. Key Observations

The executed scenarios demonstrate that:

1. New facts can be extracted and stored.
2. Newer information can supersede older information without losing history.
3. Repeated information can be identified and used as corroborating evidence.
4. Contradictory information can be flagged for human review.
5. Historical and date-specific information can be retrieved.
6. Unknown entities can be handled without inventing answers.
7. Unresolved contradictions can be communicated transparently.

## 7. Current Limitations

- Retrieval currently uses lexical matching rather than a fully integrated semantic vector-search pipeline.
- Confidence scores are heuristic evidence scores and are not statistically calibrated probabilities.
- The current test scenarios do not constitute a large-scale benchmark.
- Independent precision, recall, F1-score and latency benchmarks have not yet been established.
- Scalability and concurrent-user performance have not been independently benchmarked.

## 8. Conclusion

The functional evaluation demonstrates that Memora AI implements its central conflict-aware memory workflow, including structured fact extraction, conflict detection, temporal history, source provenance, manual resolution and retrieval.

The results support the functionality of the prototype across the tested scenarios. Further benchmark-based evaluation and scalability testing would be required to establish performance under larger and more diverse workloads.
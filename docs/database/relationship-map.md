# Database Relationship Map

## Overview
The AI Timesheet Inference database uses a simplified single-table architecture designed for efficient logging and querying of inference results. There are no formal foreign key relationships, but logical relationships exist through batch identifiers and temporal grouping.

---

## Entity Relationship Diagram

```mermaid
erDiagram
    INFERENCE_RESULTS {
        INTEGER id PK
        DATETIME timestamp
        TEXT sentence
        TEXT answer
        TEXT reason
        TEXT mode
        REAL score
        TEXT batch_id
        REAL entropy_value
        BOOLEAN name_detected
        TEXT detected_name
        BOOLEAN deep_thinking
        INTEGER processing_time_ms
        TEXT language
        DATE created_date
    }

    DAILY_STATS {
        DATE date PK
        INTEGER total_inferences
        INTEGER accepted_count
        INTEGER rejected_count
        INTEGER bert_count
        INTEGER llm_count
        REAL avg_score
        REAL avg_processing_time_ms
    }

    MODEL_PERFORMANCE {
        TEXT mode PK
        TEXT answer PK
        INTEGER count
        REAL avg_score
        REAL min_score
        REAL max_score
        REAL avg_processing_time_ms
    }

    INFERENCE_RESULTS ||--o{ DAILY_STATS : "aggregates to"
    INFERENCE_RESULTS ||--o{ MODEL_PERFORMANCE : "summarizes to"
    INFERENCE_RESULTS }o--|| INFERENCE_RESULTS : "groups by batch_id"
```

---

## Relationships Description

### 1. Batch Grouping (Self-Referential Logical Relationship)

**Type**: One-to-Many (Logical)

**Description**: Multiple inference records can be grouped together through a shared `batch_id` UUID. This represents a batch processing request where multiple sentences are classified together.

**Implementation**:
- Field: `batch_id` (TEXT, nullable)
- Generated via: `uuid.uuid4()` in `db_manager.py`
- No formal foreign key constraint

**Cardinality**:
- One batch can contain many inference results (1:N)
- Individual results can exist without a batch_id (NULL)

**Query Pattern**:
```sql
SELECT * FROM inference_results
WHERE batch_id = 'specific-uuid'
ORDER BY timestamp;
```

**Use Cases**:
- Retrieving all results from a single API batch request
- Analyzing batch processing performance
- Auditing related classifications

---

### 2. Daily Statistics Aggregation (Table to View)

**Type**: One-to-Many Aggregation

**Description**: The `daily_stats` view aggregates multiple inference records grouped by date, providing pre-calculated daily metrics.

**Implementation**:
- Source: `inference_results` table
- Target: `daily_stats` view
- Grouping: `DATE(timestamp)`

**Aggregations**:
- COUNT(*) → total_inferences
- SUM(CASE) → accepted_count, rejected_count
- SUM(CASE) → bert_count, llm_count
- AVG(score) → avg_score
- AVG(processing_time_ms) → avg_processing_time_ms

**Cardinality**:
- One date has many inference results (1:N)
- Each inference contributes to exactly one date's statistics

**Use Cases**:
- Dashboard trend visualization
- Daily performance reporting
- Historical analysis

---

### 3. Model Performance Aggregation (Table to View)

**Type**: Many-to-One Aggregation

**Description**: The `model_performance` view groups inference results by model type (BERT/LLM) and classification result (accepted/rejected), calculating performance metrics.

**Implementation**:
- Source: `inference_results` table
- Target: `model_performance` view
- Grouping: `mode, answer`

**Aggregations**:
- COUNT(*) → count
- AVG(score) → avg_score
- MIN(score) → min_score
- MAX(score) → max_score
- AVG(processing_time_ms) → avg_processing_time_ms

**Cardinality**:
- Many inference results contribute to one performance metric (N:1)
- Results in 4 performance records (BERT×accepted, BERT×rejected, LLM×accepted, LLM×rejected)

**Use Cases**:
- Comparing BERT vs LLM accuracy
- Monitoring confidence score distributions
- Performance benchmarking

---

## Logical Data Flow

```mermaid
graph TD
    A[API Request] --> B{Single or Batch?}
    B -->|Single| C[log_inference]
    B -->|Batch| D[log_batch_inferences]
    D --> E[Generate batch_id]
    E --> C
    C --> F[INSERT INTO inference_results]
    F --> G[inference_results table]
    G --> H[daily_stats view]
    G --> I[model_performance view]
    H --> J[Dashboard Charts]
    I --> K[Performance Monitoring]
    G --> L[Export Utilities]
    L --> M[CSV/JSON/BERT Training Data]
```

---

## Data Access Patterns

### Write Operations

1. **Single Inference Logging**
   - Method: `InferenceDB.log_inference()`
   - File: `db_manager.py:56-81`
   - Frequency: High (every API request)
   - Batch: No

2. **Batch Inference Logging**
   - Method: `InferenceDB.log_batch_inferences()`
   - File: `db_manager.py:83-109`
   - Frequency: Medium (batch API requests)
   - Generates shared `batch_id` for all records

### Read Operations

1. **Recent Results Query**
   - Method: `InferenceDB.get_recent_results()`
   - File: `db_manager.py:111-120`
   - Query: `ORDER BY timestamp DESC LIMIT ?`
   - Index Used: `idx_timestamp`

2. **Daily Statistics Query**
   - Method: `InferenceDB.get_daily_stats()`
   - File: `db_manager.py:122-131`
   - Query: Uses `daily_stats` view
   - Filter: Last N days

3. **Model Performance Query**
   - Method: `InferenceDB.get_model_performance()`
   - File: `db_manager.py:176-181`
   - Query: Uses `model_performance` view
   - No parameters

4. **Training Data Export**
   - Method: `InferenceDB.export_for_training()`
   - File: `db_manager.py:133-164`
   - Query: Filtered by date range and answer type
   - Indexes Used: `idx_created_date`, `idx_answer_mode`

---

## Referential Integrity

### No Foreign Keys
The schema intentionally avoids foreign key constraints for the following reasons:

1. **Simplicity**: Single-table design reduces complexity
2. **Performance**: No FK validation overhead on inserts
3. **Flexibility**: Batch IDs can be NULL for individual requests
4. **SQLite Limitations**: Foreign keys require manual enabling

### Data Integrity Mechanisms

1. **Check Constraints**
   - `answer IN ('accepted', 'rejected')`
   - `mode IN ('BERT', 'LLM')`

2. **NOT NULL Constraints**
   - Core fields: `sentence`, `answer`, `mode`, `timestamp`

3. **Application-Level Validation**
   - UUID validation in `log_batch_inferences()`
   - Type checking via Python type hints
   - Pydantic models in API layer

---

## Query Optimization

### Indexed Columns
All indexes support common query patterns:

1. **Time-based queries**: `idx_timestamp`
2. **Batch lookups**: `idx_batch_id`
3. **Filtered statistics**: `idx_answer_mode`
4. **Date-range reports**: `idx_created_date`

### View Performance
Views use pre-aggregation to avoid expensive joins:
- `daily_stats`: Materialize date-based aggregations
- `model_performance`: Materialize mode/answer aggregations

---

## Scalability Considerations

### Current Design (Single Table)
- **Pros**: Simple, fast writes, no join overhead
- **Cons**: No normalization, potential data duplication in `reason` field

### Future Enhancements
If the schema grows, consider:

1. **Separate `rejection_reasons` table**
   - Normalize common rejection reasons
   - Reference via foreign key

2. **Separate `batches` table**
   - Store batch-level metadata
   - Proper FK relationship to `inference_results`

3. **Partitioning by date**
   - SQLite ATTACH for date-based partitions
   - Archive old data to separate files

---

## Related Documentation
- See [database-schema.md](./database-schema.md) for detailed table schemas
- See [query-patterns.md](./query-patterns.md) for common query examples
- See [migration-log.md](./migration-log.md) for schema evolution history

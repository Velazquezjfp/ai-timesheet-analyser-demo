# Database Query Patterns

## Overview
This document catalogs all database query patterns used throughout the AI Timesheet Inference codebase, organized by operation type and usage context.

---

## Query Pattern Categories

- [INSERT Operations](#insert-operations)
- [SELECT Operations](#select-operations)
- [Aggregation Queries](#aggregation-queries)
- [Export Queries](#export-queries)
- [Maintenance Operations](#maintenance-operations)
- [Dashboard Queries](#dashboard-queries)

---

## INSERT Operations

### 1. Single Inference Insert

**Location**: `db_manager.py:74-81`

**Method**: `InferenceDB.log_inference()`

**Frequency**: Very High (every API request)

**Query**:
```sql
INSERT INTO inference_results
(sentence, answer, reason, mode, score, batch_id, entropy_value,
 name_detected, detected_name, deep_thinking, processing_time_ms, language)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
```

**Parameters**:
- `sentence` (TEXT): Input text to classify
- `answer` (TEXT): 'accepted' or 'rejected'
- `reason` (TEXT): Explanation for decision
- `mode` (TEXT): 'BERT' or 'LLM'
- `score` (REAL): Confidence score
- `batch_id` (TEXT): UUID for batch processing
- `entropy_value` (REAL): Uncertainty measure
- `name_detected` (BOOLEAN): Name detection flag
- `detected_name` (TEXT): Detected name
- `deep_thinking` (BOOLEAN): LLM deep thinking flag
- `processing_time_ms` (INTEGER): Processing duration
- `language` (TEXT): Detected language

**Returns**: `lastrowid` (INTEGER) - ID of inserted record

**Example Usage**:
```python
record_id = db.log_inference(
    sentence="Working on project documentation",
    answer="accepted",
    reason="",
    mode="BERT",
    score=0.95,
    batch_id=None,
    entropy_value=0.05,
    name_detected=False,
    detected_name=None,
    deep_thinking=False,
    processing_time_ms=150,
    language="en"
)
```

**API Endpoints Using This**:
- `POST /predict` (main.py:101)

---

### 2. Batch Inference Insert

**Location**: `db_manager.py:83-109`

**Method**: `InferenceDB.log_batch_inferences()`

**Frequency**: Medium (batch API requests)

**Implementation**:
Calls `log_inference()` multiple times with shared `batch_id`.

**Batch ID Generation**:
```python
batch_id = str(uuid.uuid4())
```

**Example Usage**:
```python
results = [
    {"sentence": "Task 1", "answer": "accepted", "reason": "", "mode": "BERT", "score": 0.92},
    {"sentence": "Task 2", "answer": "rejected", "reason": "Contains personal name", "mode": "LLM"}
]
record_ids = db.log_batch_inferences(results, batch_id="550e8400-e29b-41d4-a716-446655440000")
```

**API Endpoints Using This**:
- `POST /predict` with batch request (main.py:191)

---

## SELECT Operations

### 3. Recent Results Query

**Location**: `db_manager.py:115-119`

**Method**: `InferenceDB.get_recent_results()`

**Frequency**: High (monitoring, dashboard)

**Query**:
```sql
SELECT * FROM inference_results
ORDER BY timestamp DESC
LIMIT ?
```

**Parameters**:
- `limit` (INTEGER): Maximum records to return (default: 100)

**Index Used**: `idx_timestamp`

**Returns**: List of dictionaries with all columns

**Example Usage**:
```python
recent = db.get_recent_results(limit=50)
for record in recent:
    print(f"{record['timestamp']}: {record['sentence']} -> {record['answer']}")
```

**API Endpoints Using This**:
- `GET /stats/recent` (main.py:283)
- `GET /health` (main.py:334)
- Dashboard: `DashboardDB.get_recent_inferences()` (dashboard.py:61-66)

---

### 4. Batch Lookup Query

**Location**: Used implicitly, not a dedicated method

**Frequency**: Low (batch result retrieval)

**Query Pattern**:
```sql
SELECT * FROM inference_results
WHERE batch_id = ?
ORDER BY timestamp;
```

**Index Used**: `idx_batch_id`

**Use Case**: Retrieve all results from a specific batch request

---

### 5. Date-Filtered Query

**Location**: `db_manager.py:140-164`

**Method**: `InferenceDB.export_for_training()`

**Frequency**: Low (data exports)

**Query**:
```sql
SELECT sentence, answer, mode, score, timestamp, reason
FROM inference_results
WHERE 1=1
  AND DATE(timestamp) >= ?
  AND DATE(timestamp) <= ?
  AND answer = ?
ORDER BY timestamp
```

**Parameters**:
- `start_date` (TEXT): Start date 'YYYY-MM-DD' (optional)
- `end_date` (TEXT): End date 'YYYY-MM-DD' (optional)
- `answer_filter` (TEXT): 'accepted' or 'rejected' (optional)

**Index Used**: `idx_created_date`, `idx_answer_mode`

**Returns**: Simplified record set for training

**Example Usage**:
```python
training_data = db.export_for_training(
    start_date='2025-01-01',
    end_date='2025-01-31',
    answer_filter='rejected'
)
```

**API Endpoints Using This**:
- `POST /export/training-data` (main.py:311)

---

## Aggregation Queries

### 6. Daily Statistics Query

**Location**: `db_manager.py:126-130`

**Method**: `InferenceDB.get_daily_stats()`

**Frequency**: Medium (dashboard, reports)

**Query**:
```sql
SELECT * FROM daily_stats
WHERE date >= date('now', '-' || ? || ' days')
ORDER BY date DESC
```

**View Definition** (db_schema.sql:29-41):
```sql
CREATE VIEW daily_stats AS
SELECT
    DATE(timestamp) as date,
    COUNT(*) as total_inferences,
    SUM(CASE WHEN answer = 'accepted' THEN 1 ELSE 0 END) as accepted_count,
    SUM(CASE WHEN answer = 'rejected' THEN 1 ELSE 0 END) as rejected_count,
    SUM(CASE WHEN mode = 'BERT' THEN 1 ELSE 0 END) as bert_count,
    SUM(CASE WHEN mode = 'LLM' THEN 1 ELSE 0 END) as llm_count,
    AVG(score) as avg_score,
    AVG(processing_time_ms) as avg_processing_time_ms
FROM inference_results
GROUP BY DATE(timestamp)
ORDER BY date DESC
```

**Parameters**:
- `days` (INTEGER): Number of days to retrieve (default: 30)

**Returns**: Daily aggregated statistics

**Example Usage**:
```python
stats = db.get_daily_stats(days=7)
for day in stats:
    print(f"{day['date']}: {day['total_inferences']} inferences, "
          f"{day['accepted_count']} accepted")
```

**API Endpoints Using This**:
- `GET /stats/daily` (main.py:292)
- Dashboard: `DashboardDB.get_daily_stats()` (dashboard.py:73-86)

---

### 7. Model Performance Query

**Location**: `db_manager.py:176-181`

**Method**: `InferenceDB.get_model_performance()`

**Frequency**: Low (performance monitoring)

**Query**:
```sql
SELECT * FROM model_performance
```

**View Definition** (db_schema.sql:44-54):
```sql
CREATE VIEW model_performance AS
SELECT
    mode,
    answer,
    COUNT(*) as count,
    AVG(score) as avg_score,
    MIN(score) as min_score,
    MAX(score) as max_score,
    AVG(processing_time_ms) as avg_processing_time_ms
FROM inference_results
GROUP BY mode, answer
```

**Returns**: Performance metrics grouped by mode and answer

**Example Usage**:
```python
performance = db.get_model_performance()
for metric in performance:
    print(f"{metric['mode']} - {metric['answer']}: "
          f"{metric['count']} records, avg score: {metric['avg_score']:.3f}")
```

**API Endpoints Using This**:
- `GET /stats/performance` (main.py:301)

---

## Export Queries

### 8. JSON Export Query

**Location**: `db_manager.py:166-174`

**Method**: `InferenceDB.export_to_json()`

**Frequency**: Low (manual exports)

**Query**: Uses `export_for_training()` query (see #5)

**File Output**: Writes JSON file to shared data directory

**Example Usage**:
```python
filepath = db.export_to_json(
    filename='training_data_2025_01.json',
    start_date='2025-01-01',
    end_date='2025-01-31'
)
```

**API Endpoints Using This**:
- `POST /export/training-data` (main.py:311)

---

### 9. CSV Export Query

**Location**: `export_utils.py:15-26`

**Function**: `export_to_csv()`

**Frequency**: Low (manual exports)

**Query**: Uses `export_for_training()` method

**Processing**: Converts to pandas DataFrame, exports to CSV

**Example Usage**:
```python
export_to_csv(db, 'output.csv', start_date='2025-01-01', answer_filter='rejected')
```

---

### 10. BERT Training Format Export

**Location**: `export_utils.py:29-53`

**Function**: `export_for_bert_training()`

**Frequency**: Low (model retraining)

**Query**: Uses `export_for_training()` method

**Transformation**:
```python
{
    'sentence': record['sentence'],
    'label': 1 if record['answer'] == 'accepted' else 0,
    'score': record.get('score'),
    'mode': record['mode'],
    'timestamp': record['timestamp']
}
```

**Output Format**: JSON with binary labels (0=rejected, 1=accepted)

---

## Dashboard Queries

### 11. Dashboard Daily Stats (Custom Implementation)

**Location**: `dashboard.py:73-86`

**Method**: `DashboardDB.get_daily_stats()`

**Frequency**: High (dashboard refresh)

**Query**:
```sql
SELECT
    DATE(timestamp) as date,
    COUNT(*) as total_inferences,
    SUM(CASE WHEN answer = 'accepted' THEN 1 ELSE 0 END) as accepted,
    SUM(CASE WHEN answer = 'rejected' THEN 1 ELSE 0 END) as rejected,
    AVG(CASE WHEN score IS NOT NULL THEN score END) as avg_bert_score,
    SUM(CASE WHEN mode = 'BERT' THEN 1 ELSE 0 END) as bert_count,
    SUM(CASE WHEN mode = 'LLM' THEN 1 ELSE 0 END) as llm_count
FROM inference_results
WHERE timestamp >= datetime('now', '-' || ? || ' days')
GROUP BY DATE(timestamp)
ORDER BY date DESC
```

**Note**: Similar to `daily_stats` view but with inline calculation

---

### 12. Rejection Reasons Query

**Location**: `dashboard.py:91-99`

**Method**: `DashboardDB.get_rejection_reasons()`

**Frequency**: Medium (dashboard charts)

**Query**:
```sql
SELECT reason, COUNT(*) as count
FROM inference_results
WHERE answer = 'rejected' AND reason != ''
GROUP BY reason
ORDER BY count DESC
LIMIT ?
```

**Parameters**:
- `limit` (INTEGER): Maximum unique reasons to return (default: 50)

**Returns**: Top rejection reasons with counts

**Use Case**: Identify most common rejection patterns

---

### 13. Mode Distribution Query

**Location**: `dashboard.py:104-109`

**Method**: `DashboardDB.get_mode_distribution()`

**Frequency**: Medium (dashboard charts)

**Query**:
```sql
SELECT mode, COUNT(*) as count
FROM inference_results
GROUP BY mode
```

**Returns**: Dictionary `{'BERT': count, 'LLM': count}`

**Use Case**: Show BERT vs LLM usage pie chart

---

### 14. Score Distribution Query

**Location**: `dashboard.py:114-123`

**Method**: `DashboardDB.get_score_distribution()`

**Frequency**: Medium (dashboard charts)

**Query**:
```sql
SELECT
    ROUND(score, 1) as score_bucket,
    COUNT(*) as count
FROM inference_results
WHERE score IS NOT NULL AND mode = 'BERT'
GROUP BY ROUND(score, 1)
ORDER BY score_bucket
```

**Returns**: Score buckets (0.0, 0.1, 0.2, ..., 1.0) with counts

**Use Case**: Confidence score distribution histogram

---

### 15. Dashboard Export Query

**Location**: `dashboard.py:125-147`

**Method**: `DashboardDB.export_data()`

**Frequency**: Low (user-initiated exports)

**Query**:
```sql
SELECT * FROM inference_results
WHERE 1=1
  AND timestamp >= ?
  AND timestamp <= ?
  AND answer = ?
ORDER BY timestamp DESC
```

**Parameters**: Similar to `export_for_training()` but selects all columns

**Supports**: JSON and CSV export formats

---

## Maintenance Operations

### 16. Cleanup Old Records

**Location**: `db_manager.py:183-190`

**Method**: `InferenceDB.cleanup_old_records()`

**Frequency**: Manual/scheduled (not automated)

**Query**:
```sql
DELETE FROM inference_results
WHERE timestamp < datetime('now', '-' || ? || ' days')
```

**Parameters**:
- `days_to_keep` (INTEGER): Retention period in days (default: 365)

**Returns**: Number of deleted records (rowcount)

**Example Usage**:
```python
deleted = db.cleanup_old_records(days_to_keep=180)
print(f"Deleted {deleted} old records")
```

**Warning**: Permanent deletion, ensure backups exist

---

### 17. Health Check Query

**Location**: `main.py:334`, `dashboard.py:255`

**Frequency**: High (health monitoring)

**Query**:
```sql
SELECT COUNT(*) FROM inference_results
```

**Returns**: Total record count

**Use Case**: Verify database connectivity and table existence

---

## Query Performance Analysis

### Index Usage Summary

| Query Pattern | Primary Index | Fallback Index | Estimated Cost |
|---------------|---------------|----------------|----------------|
| Recent results (ORDER BY timestamp) | idx_timestamp | - | O(log n + k) |
| Batch lookup (WHERE batch_id) | idx_batch_id | - | O(log n + k) |
| Date range (WHERE created_date) | idx_created_date | - | O(log n + k) |
| Answer/mode filter | idx_answer_mode | - | O(log n + k) |
| Daily stats view | idx_timestamp | - | O(n) aggregation |
| Model performance view | idx_answer_mode | - | O(n) aggregation |

**Legend**: n = total records, k = result set size

### Optimization Notes

1. **View Materialization**: Consider materialized views for `daily_stats` if dataset exceeds 1M records
2. **Covering Indexes**: Current indexes are non-covering; consider including frequently selected columns
3. **Partition Pruning**: Date-based partitioning could improve historical query performance
4. **Query Caching**: Dashboard queries could benefit from Redis caching layer

---

## Common Query Patterns by Use Case

### Real-time Monitoring
```python
# Check recent activity
recent = db.get_recent_results(limit=10)

# Check system health
performance = db.get_model_performance()
```

### Historical Analysis
```python
# Weekly trends
stats = db.get_daily_stats(days=7)

# Monthly export
data = db.export_for_training(start_date='2025-01-01', end_date='2025-01-31')
```

### Model Retraining
```python
# Export rejected cases for analysis
rejected_data = db.export_for_training(answer_filter='rejected')

# Export in BERT format
export_for_bert_training(db, 'bert_training.json', start_date='2025-01-01')
```

### Batch Analysis
```python
# Find all results from a batch
results = db.get_recent_results(limit=10000)
batch_results = [r for r in results if r['batch_id'] == target_batch_id]
```

---

## Anti-Patterns to Avoid

### 1. Unbounded Queries
```sql
-- BAD: No LIMIT
SELECT * FROM inference_results ORDER BY timestamp DESC

-- GOOD: Use LIMIT
SELECT * FROM inference_results ORDER BY timestamp DESC LIMIT 1000
```

### 2. Full Table Scans
```sql
-- BAD: No index, full scan
SELECT * FROM inference_results WHERE language = 'en'

-- GOOD: Use indexed columns
SELECT * FROM inference_results WHERE created_date >= '2025-01-01'
```

### 3. Inefficient Aggregations
```sql
-- BAD: Re-calculating stats every time
SELECT DATE(timestamp), COUNT(*) FROM inference_results GROUP BY DATE(timestamp)

-- GOOD: Use pre-aggregated view
SELECT * FROM daily_stats
```

---

## Related Documentation
- See [database-schema.md](./database-schema.md) for table structure details
- See [relationship-map.md](./relationship-map.md) for data relationships
- See [migration-log.md](./migration-log.md) for schema change history

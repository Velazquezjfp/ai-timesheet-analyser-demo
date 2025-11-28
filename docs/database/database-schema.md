# Database Schema Documentation

## Overview
The AI Timesheet Inference API uses SQLite as its database system for storing inference results, performance metrics, and analytics data. The database is file-based and stored at `shared/data/inference_results.db`, allowing it to be shared between the inference API and dashboard services.

## Database Engine
- **Type**: SQLite
- **Location**: `shared/data/inference_results.db` (configured via `DATABASE_PATH` environment variable)
- **Access**: Read-write for API, read-only for dashboard
- **Persistence**: File-based storage on shared Docker volume

---

## Tables

### inference_results

The primary table storing all AI inference classification results with comprehensive metadata.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique identifier for each inference record |
| timestamp | DATETIME | DEFAULT CURRENT_TIMESTAMP | Time when inference was performed |
| sentence | TEXT | NOT NULL | The input text that was classified |
| answer | TEXT | NOT NULL, CHECK (answer IN ('accepted', 'rejected')) | Classification result |
| reason | TEXT | NULL | Explanation for the classification decision |
| mode | TEXT | NOT NULL, CHECK (mode IN ('BERT', 'LLM')) | Which model performed the classification |
| score | REAL | NULL | Confidence score (0.0-1.0) from BERT model |
| batch_id | TEXT | NULL | UUID linking related batch processing requests |
| entropy_value | REAL | NULL | Entropy measure for uncertainty detection |
| name_detected | BOOLEAN | DEFAULT FALSE | Whether a person name was detected |
| detected_name | TEXT | NULL | The actual person name detected (if any) |
| deep_thinking | BOOLEAN | DEFAULT FALSE | Whether LLM deep thinking was triggered |
| processing_time_ms | INTEGER | NULL | Processing duration in milliseconds |
| language | TEXT | NULL | Detected language code (e.g., 'en', 'de') |
| created_date | DATE | DEFAULT (DATE('now')) | Date portion of timestamp for partitioning |

#### Indexes

- `idx_timestamp` ON `inference_results(timestamp)` - Optimizes time-based queries
- `idx_batch_id` ON `inference_results(batch_id)` - Optimizes batch lookup queries
- `idx_answer_mode` ON `inference_results(answer, mode)` - Optimizes filtering by classification result and model
- `idx_created_date` ON `inference_results(created_date)` - Optimizes date-range queries

---

## Views

### daily_stats

Pre-aggregated view for daily statistics reporting.

| Column | Type | Description |
|--------|------|-------------|
| date | DATE | Date of the statistics |
| total_inferences | INTEGER | Total number of inferences performed |
| accepted_count | INTEGER | Number of accepted classifications |
| rejected_count | INTEGER | Number of rejected classifications |
| bert_count | INTEGER | Number of inferences handled by BERT |
| llm_count | INTEGER | Number of inferences handled by LLM |
| avg_score | REAL | Average BERT confidence score |
| avg_processing_time_ms | REAL | Average processing time in milliseconds |

**Query**: Groups inference results by date and calculates aggregated metrics.

**Usage**: Used by dashboard for trend analysis and API `/stats/daily` endpoint.

---

### model_performance

Aggregated view for analyzing model performance by mode and classification result.

| Column | Type | Description |
|--------|------|-------------|
| mode | TEXT | Model type (BERT or LLM) |
| answer | TEXT | Classification result (accepted or rejected) |
| count | INTEGER | Number of records |
| avg_score | REAL | Average confidence score |
| min_score | REAL | Minimum confidence score |
| max_score | REAL | Maximum confidence score |
| avg_processing_time_ms | REAL | Average processing time |

**Query**: Groups by mode and answer, calculating score statistics.

**Usage**: Used for model performance monitoring via API `/stats/performance` endpoint.

---

## Data Types and Constraints

### Check Constraints

1. **answer CHECK constraint**: Ensures only valid values ('accepted' or 'rejected')
2. **mode CHECK constraint**: Ensures only valid values ('BERT' or 'LLM')

### Default Values

- `timestamp`: Automatically set to current timestamp on insert
- `created_date`: Automatically set to current date on insert
- `name_detected`: Defaults to FALSE
- `deep_thinking`: Defaults to FALSE

### Nullable Fields

The following fields can be NULL as they're optional or conditional:
- `reason`: May be empty for accepted classifications
- `score`: Only present for BERT classifications
- `batch_id`: Only present for batch requests
- `entropy_value`: Only calculated for BERT classifications
- `detected_name`: Only present when names are detected
- `processing_time_ms`: Optional performance metric
- `language`: May not always be detected

---

## Storage Considerations

### Data Retention
- No automatic cleanup by default
- `cleanup_old_records()` method available to remove records older than specified days
- Recommended retention: 365 days

### Expected Growth
- Approximately 100-500 bytes per record
- For 1000 inferences/day: ~36.5 MB/year (uncompressed)
- SQLite handles millions of records efficiently

### Backup Strategy
- File-based: simple file copy of `inference_results.db`
- Recommended: daily automated backups
- Export utilities available for archival (JSON, CSV formats)

---

## Schema Version
**Version**: 1.0
**Last Updated**: 2025-10-01
**Changes**: Initial schema documentation

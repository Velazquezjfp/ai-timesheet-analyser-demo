# AI Inference Results Database Setup

This document describes the database solution for tracking AI inference results from your FastAPI service.

## Overview

The database solution provides:
- **SQLite database** for storing all inference results with minimal dependencies
- **Automatic logging** of every inference with metadata
- **Batch processing support** with batch_id tracking
- **Export functionality** for historical data and model training
- **Performance monitoring** with built-in statistics and views

## Database Schema

### Main Table: `inference_results`
- `id`: Auto-incrementing primary key
- `timestamp`: Automatic timestamp for each inference
- `sentence`: Input sentence/text
- `answer`: Result (accepted/rejected)
- `reason`: Explanation/rejection reason
- `mode`: Processing mode (BERT/LLM)
- `score`: Confidence score from BERT
- `batch_id`: Groups related batch requests
- `entropy_value`: Decision uncertainty measure
- `name_detected`: Boolean flag for name detection
- `detected_name`: Detected name if any
- `deep_thinking`: Boolean flag for LLM usage trigger
- `processing_time_ms`: Processing time in milliseconds
- `language`: Detected input language
- `created_date`: Date for partitioning

### Views for Analytics
- `daily_stats`: Daily aggregated statistics
- `model_performance`: Performance metrics by mode and answer type

## Quick Setup

### 1. Initialize Database
```bash
python init_database.py
```

### 2. Start FastAPI with Database Logging
Your existing service now automatically logs all inferences to SQLite.

```bash
uvicorn main:app --reload --port 3005
```

## New API Endpoints

### Statistics Endpoints
- `GET /stats/recent?limit=100` - Recent inference results
- `GET /stats/daily?days=30` - Daily statistics
- `GET /stats/performance` - Model performance metrics
- `GET /health` - Health check including database status

### Export Endpoint
- `POST /export/training-data` - Export data for model training

Example:
```json
POST /export/training-data
{
  "start_date": "2025-01-01",
  "end_date": "2025-02-01",
  "answer_filter": "rejected",
  "filename": "rejected_samples.json"
}
```

## Export Utilities

### Command Line Export Tool
```bash
# Export recent data as JSON
python export_utils.py --format json --output recent_data.json --days 7

# Export for BERT training
python export_utils.py --format bert --output bert_training.json --start-date 2025-01-01

# Export CSV for analysis
python export_utils.py --format csv --output analysis.csv --days 30

# Generate performance analysis report
python export_utils.py --format analysis --output performance_report.json --days 90
```

### Available Export Formats
1. **JSON**: Raw data for general analysis
2. **CSV**: Tabular format for spreadsheet analysis
3. **BERT**: Formatted for BERT fine-tuning (sentence, label pairs)
4. **Analysis**: Comprehensive performance report with statistics

## Database Maintenance

### View Database Contents
```python
from db_manager import InferenceDB
db = InferenceDB()

# Recent results
recent = db.get_recent_results(10)

# Daily statistics
stats = db.get_daily_stats(7)

# Performance metrics
performance = db.get_model_performance()
```

### Cleanup Old Records
```python
# Keep only last year of data
deleted_count = db.cleanup_old_records(365)
print(f"Deleted {deleted_count} old records")
```

## Integration with Existing Code

### Minimal Changes Made to main.py
1. Added import for database manager
2. Added processing time measurement
3. Enhanced metadata collection in `process_single_sentence()`
4. Added database logging in `/predict` endpoint with error handling
5. Added new API endpoints for data access

### Error Handling
- Database errors don't break the inference service
- Errors are logged to the existing log file
- Service continues to operate even if database is unavailable

## File Structure

```
├── main.py                    # Enhanced FastAPI service
├── db_manager.py              # Database operations class
├── db_schema.sql              # Database schema definition
├── init_database.py           # Database initialization script
├── export_utils.py            # Command-line export utility
├── inference_results.db       # SQLite database (created after init)
└── DATABASE_SETUP.md          # This documentation
```

## Performance Considerations

- **SQLite** is used for simplicity and minimal dependencies
- **Asynchronous logging** to avoid blocking inference requests
- **Indexes** on frequently queried columns (timestamp, batch_id, answer/mode)
- **Views** for pre-computed statistics
- **Batch operations** for efficient multi-record inserts

## Migration from Existing Logs

If you have existing logs in `logs.txt`, you can parse and import them:

```python
# Example migration script (customize based on your log format)
import re
from datetime import datetime
from db_manager import InferenceDB

db = InferenceDB()

with open('logs.txt', 'r') as f:
    for line in f:
        # Parse your existing log format and extract:
        # timestamp, sentence, result, etc.
        # Then use db.log_inference() to import
        pass
```

## Next Steps

1. **Monitor Usage**: Use `/stats/daily` to track system usage patterns
2. **Model Training**: Export historical data with `export_utils.py` for model improvement
3. **Performance Analysis**: Use `/stats/performance` to identify model accuracy trends
4. **Data Quality**: Monitor rejection reasons to identify common issues
5. **Scaling**: If volume grows significantly, consider migrating to PostgreSQL or similar

The database solution is designed to be minimal, reliable, and focused on your specific needs while providing a foundation for future analytics and model improvements.
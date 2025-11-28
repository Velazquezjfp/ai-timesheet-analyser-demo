# Database Documentation

This directory contains comprehensive documentation for the AI Timesheet Inference database.

## Documentation Files

### Core Schema Documentation

- **[database-schema.md](./database-schema.md)** - Complete database schema reference
  - Table structures with all columns, types, and constraints
  - Index definitions and usage
  - View definitions
  - Data types and validation rules
  - Storage considerations and recommendations

- **[schema.sql](./schema.sql)** - Machine-readable DDL statements
  - Complete CREATE TABLE statements
  - Index definitions
  - View definitions
  - Executable schema creation script

### Relationships and Patterns

- **[relationship-map.md](./relationship-map.md)** - Entity relationships and data flow
  - ER diagrams (Mermaid format)
  - Logical relationship descriptions
  - Batch grouping patterns
  - View aggregation relationships
  - Data access patterns

- **[query-patterns.md](./query-patterns.md)** - Common database query patterns
  - INSERT operations
  - SELECT operations
  - Aggregation queries
  - Export queries
  - Dashboard queries
  - Performance analysis and optimization notes

### Change Management

- **[migration-log.md](./migration-log.md)** - Schema change history
  - Chronological migration records
  - Version tracking
  - Migration procedures
  - Rollback instructions
  - Emergency recovery procedures

### Metadata

- **[.last-sync.json](./.last-sync.json)** - Sync metadata (internal use)
  - Last git commit hash
  - Tracked file paths
  - Sync timestamp
  - Documentation version

---

## Quick Start

### Understanding the Database

1. Start with **[database-schema.md](./database-schema.md)** to understand table structures
2. Review **[relationship-map.md](./relationship-map.md)** to see how data flows
3. Check **[query-patterns.md](./query-patterns.md)** for usage examples

### Making Schema Changes

1. Review **[migration-log.md](./migration-log.md)** for migration procedures
2. Create migration script following naming conventions
3. Test on backup database first
4. Document the migration in migration-log.md
5. Update other documentation files as needed

### Querying the Database

1. Find your use case in **[query-patterns.md](./query-patterns.md)**
2. Check index usage for performance
3. Use provided Python methods from `db_manager.py` when possible

---

## Database Overview

### Engine
- **Type**: SQLite 3.31.0+
- **Location**: `shared/data/inference_results.db`
- **Access Pattern**: Write from API, read from dashboard

### Primary Table
- **inference_results** - Stores all AI inference classification results with metadata

### Supporting Views
- **daily_stats** - Pre-aggregated daily statistics
- **model_performance** - Model performance metrics

### Key Indexes
- `idx_timestamp` - Time-based queries
- `idx_batch_id` - Batch lookups
- `idx_answer_mode` - Classification filtering
- `idx_created_date` - Date-range queries

---

## Architecture Highlights

### Single-Table Design
The database uses a denormalized single-table architecture for:
- Simplified querying
- High write performance
- Reduced join complexity
- Efficient SQLite usage

### Batch Processing Support
Records can be grouped via `batch_id` UUID for:
- Batch API request tracking
- Related result retrieval
- Batch performance analysis

### Temporal Tracking
Multiple time fields for different purposes:
- `timestamp` - Exact inference time (DATETIME)
- `created_date` - Date partition key (DATE)

### Model Metadata
Tracks comprehensive classification metadata:
- Model type (BERT vs LLM)
- Confidence scores
- Processing time
- Language detection
- Name detection flags

---

## Common Operations

### Logging an Inference

```python
from db_manager import InferenceDB

db = InferenceDB()
record_id = db.log_inference(
    sentence="Working on project documentation",
    answer="accepted",
    reason="",
    mode="BERT",
    score=0.95,
    processing_time_ms=150,
    language="en"
)
```

### Querying Recent Results

```python
recent = db.get_recent_results(limit=100)
for record in recent:
    print(f"{record['timestamp']}: {record['answer']}")
```

### Getting Statistics

```python
# Daily statistics
stats = db.get_daily_stats(days=30)

# Model performance
performance = db.get_model_performance()
```

### Exporting Data

```python
# JSON export
filepath = db.export_to_json(
    filename='export.json',
    start_date='2025-01-01',
    end_date='2025-01-31'
)

# Training data export
training_data = db.export_for_training(answer_filter='rejected')
```

---

## File Locations

### Database Files
```
shared/data/inference_results.db    # Main database file
shared/data/*.json                   # Exported data files
```

### Source Files
```
db_schema.sql                        # Schema definition
db_manager.py                        # Database manager class
init_database.py                     # Initialization script
export_utils.py                      # Export utilities
```

### Documentation Files
```
docs/database/
├── README.md                        # This file
├── database-schema.md               # Schema reference
├── schema.sql                       # DDL statements
├── relationship-map.md              # Relationships & ER diagrams
├── query-patterns.md                # Query examples
├── migration-log.md                 # Change history
└── .last-sync.json                  # Sync metadata
```

---

## API Endpoints Using Database

### Statistics Endpoints
- `GET /stats/recent?limit=100` - Recent inference results
- `GET /stats/daily?days=30` - Daily aggregated statistics
- `GET /stats/performance` - Model performance metrics

### Export Endpoints
- `POST /export/training-data` - Export data for model training

### Health Check
- `GET /health` - Database connectivity check

### Dashboard Endpoints
- `/api/stats` - Comprehensive dashboard statistics
- `/api/export` - Data export (JSON/CSV)

---

## Performance Considerations

### Write Performance
- Inserts: ~1-2ms per record
- Batch inserts: Shared transaction overhead
- Index overhead: ~4 indexes maintained

### Read Performance
- Recent results (indexed): <10ms
- Daily stats (view): 50-100ms for 30 days
- Full table scans: Avoid, use indexes

### Optimization Tips
1. Use appropriate indexes for queries
2. Leverage views for aggregations
3. Add LIMIT to unbounded queries
4. Use date filters on `created_date`
5. Consider view materialization for large datasets

---

## Backup and Recovery

### Backup Strategy
```bash
# Daily automated backup
sqlite3 inference_results.db ".backup backup_$(date +%Y%m%d).db"
```

### Recovery from Backup
```bash
# Restore from backup
cp backups/inference_results_YYYYMMDD.db inference_results.db
```

### Integrity Check
```bash
sqlite3 inference_results.db "PRAGMA integrity_check;"
```

---

## Troubleshooting

### Database Locked Error
- Cause: Multiple writers or long-running read
- Solution: Ensure proper connection closing, use WAL mode

### Slow Queries
- Check: Missing index or full table scan
- Solution: Review query-patterns.md for indexed alternatives

### Missing Views
- Cause: Schema not initialized
- Solution: Run `python init_database.py`

### Disk Space Issues
- Cause: Database growth over time
- Solution: Run cleanup or archive old records

---

## Related Documentation

### Project Documentation
- `../DATABASE_SETUP.md` - Initial database setup instructions
- `../DEPLOYMENT.md` - Production deployment procedures
- `../README.md` - Main project README

### Code Files
- `db_manager.py` - Database manager implementation
- `tests/test_database.py` - Database unit tests
- `tests/test_inference_api.py` - Integration tests

---

## Documentation Maintenance

This documentation is maintained by the Bone Database Documenter agent.

### Update Process
1. Code changes trigger documentation review
2. Agent detects modified database-related files
3. Documentation updated to match code changes
4. Sync metadata recorded in `.last-sync.json`

### Manual Updates
If you manually update the schema:
1. Update `db_schema.sql`
2. Update `database-schema.md`
3. Add migration entry to `migration-log.md`
4. Update query patterns if needed
5. Update `.last-sync.json` with new commit hash

### Sync Command
```bash
# Re-sync documentation with latest code
# (Agent command - internal use)
```

---

## Schema Version

**Current Version**: 1.0
**Last Updated**: 2025-10-01
**Last Commit**: `35f7a248cf795896f913a2118e7d5bf871f9835f`

---

## Questions and Support

For database-related questions:
1. Check this documentation first
2. Review source code in `db_manager.py`
3. Check test files for usage examples
4. See main project README for contact information

---

## License

This documentation is part of the AI Timesheet Inference project.

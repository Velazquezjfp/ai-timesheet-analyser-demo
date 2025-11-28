# Database Migration Log

## Overview
This document tracks all database schema changes, migrations, and structural modifications to the AI Timesheet Inference database. Migrations are listed in reverse chronological order (newest first).

---

## Migration History

### Version 1.0 - Initial Schema (2025-10-01)

**Status**: Current

**Type**: Initial Creation

**Commit**: `35f7a248cf795896f913a2118e7d5bf871f9835f`

**Description**:
Initial database schema creation for AI timesheet inference results tracking. Implements complete single-table architecture with supporting views and indexes.

#### Changes

**Tables Created**:
- `inference_results` - Primary table for storing all inference classification results

**Indexes Created**:
- `idx_timestamp` - Time-based query optimization
- `idx_batch_id` - Batch lookup optimization
- `idx_answer_mode` - Classification filtering optimization
- `idx_created_date` - Date-range query optimization

**Views Created**:
- `daily_stats` - Pre-aggregated daily statistics
- `model_performance` - Model performance metrics by mode and answer

#### Schema Structure

**inference_results Table**:
```sql
CREATE TABLE IF NOT EXISTS inference_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    sentence TEXT NOT NULL,
    answer TEXT NOT NULL CHECK (answer IN ('accepted', 'rejected')),
    reason TEXT,
    mode TEXT NOT NULL CHECK (mode IN ('BERT', 'LLM')),
    score REAL,
    batch_id TEXT,
    entropy_value REAL,
    name_detected BOOLEAN DEFAULT FALSE,
    detected_name TEXT,
    deep_thinking BOOLEAN DEFAULT FALSE,
    processing_time_ms INTEGER,
    language TEXT,
    created_date DATE DEFAULT (DATE('now'))
);
```

#### Columns

| Column | Type | Purpose |
|--------|------|---------|
| id | INTEGER PRIMARY KEY | Unique record identifier |
| timestamp | DATETIME | Inference execution time |
| sentence | TEXT | Input text classified |
| answer | TEXT | Classification result (accepted/rejected) |
| reason | TEXT | Explanation for classification |
| mode | TEXT | Model used (BERT/LLM) |
| score | REAL | BERT confidence score (0.0-1.0) |
| batch_id | TEXT | UUID for batch processing |
| entropy_value | REAL | Uncertainty measure |
| name_detected | BOOLEAN | Person name detection flag |
| detected_name | TEXT | Detected person name |
| deep_thinking | BOOLEAN | LLM deep analysis flag |
| processing_time_ms | INTEGER | Processing duration |
| language | TEXT | Detected language code |
| created_date | DATE | Date partition key |

#### Rationale

**Single-Table Design**:
- Simplifies querying and reduces join complexity
- Optimizes for write-heavy workload (every API request logs)
- SQLite performs well with denormalized structures

**Check Constraints**:
- Ensures data integrity at database level
- Prevents invalid enum values for `answer` and `mode`

**Indexes**:
- Cover common access patterns identified from code analysis
- Balance query performance with insert overhead

**Views**:
- Pre-aggregate frequently accessed statistics
- Reduce computation for dashboard and reporting

#### Migration Script

**File**: `db_schema.sql`

**Idempotency**: Uses `CREATE TABLE IF NOT EXISTS` and `CREATE INDEX IF NOT EXISTS`

**Execution**:
```bash
# Automatic execution via db_manager.py
python init_database.py

# Manual execution
sqlite3 inference_results.db < db_schema.sql
```

#### Backward Compatibility
N/A - Initial schema

#### Data Migration
N/A - No existing data

#### Rollback Procedure
```sql
-- Drop all objects
DROP VIEW IF EXISTS model_performance;
DROP VIEW IF EXISTS daily_stats;
DROP INDEX IF EXISTS idx_created_date;
DROP INDEX IF EXISTS idx_answer_mode;
DROP INDEX IF EXISTS idx_batch_id;
DROP INDEX IF EXISTS idx_timestamp;
DROP TABLE IF EXISTS inference_results;
```

#### Testing
- Unit tests: `tests/test_database.py`
- Integration tests: `tests/test_inference_api.py`
- Verified operations:
  - Schema creation
  - Record insertion
  - Index usage
  - View queries

#### Performance Impact
- **Insert Performance**: ~1-2ms per record (unindexed)
- **Query Performance**: <10ms for recent results (indexed)
- **View Performance**: ~50-100ms for daily_stats (30 days)

#### Known Issues
None

#### Future Considerations
1. **Materialized Views**: If dataset exceeds 1M records, consider materializing `daily_stats`
2. **Partitioning**: For long-term storage, consider date-based partitioning
3. **Normalization**: If `reason` field shows high duplication, consider separate lookup table

---

## Schema Version Tracking

| Version | Date | Status | Database Files |
|---------|------|--------|----------------|
| 1.0 | 2025-10-01 | Current | inference_results.db |

---

## Migration Planning

### Proposed Changes (Future)

None currently planned. Future migrations will be documented here before implementation.

### Migration Best Practices

1. **Always use transactions**:
```python
with sqlite3.connect(db_path) as conn:
    conn.execute("BEGIN")
    try:
        # Migration statements
        conn.execute("ALTER TABLE ...")
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise
```

2. **Test migrations on backup**:
```bash
cp inference_results.db inference_results.db.backup
# Test migration on backup first
```

3. **Document rollback procedures**:
Every migration must include rollback SQL

4. **Version metadata**:
Consider adding `schema_version` table for automated tracking

5. **Data validation**:
Run integrity checks after migration
```sql
PRAGMA integrity_check;
PRAGMA foreign_key_check;
```

---

## Migration Utilities

### Database Backup

**Recommended Schedule**: Daily automated backups

**Backup Script**:
```bash
#!/bin/bash
# backup_database.sh
DATE=$(date +%Y%m%d_%H%M%S)
DB_PATH="./shared/data/inference_results.db"
BACKUP_DIR="./backups"

mkdir -p $BACKUP_DIR
sqlite3 $DB_PATH ".backup '$BACKUP_DIR/inference_results_$DATE.db'"
gzip "$BACKUP_DIR/inference_results_$DATE.db"

# Keep last 30 days of backups
find $BACKUP_DIR -name "inference_results_*.db.gz" -mtime +30 -delete
```

### Schema Verification

**Check Current Schema**:
```bash
sqlite3 inference_results.db ".schema"
```

**Check Indexes**:
```bash
sqlite3 inference_results.db "SELECT name, sql FROM sqlite_master WHERE type='index';"
```

**Check Views**:
```bash
sqlite3 inference_results.db "SELECT name, sql FROM sqlite_master WHERE type='view';"
```

### Data Export Before Migration

**Full Export**:
```python
from db_manager import InferenceDB

db = InferenceDB('inference_results.db')
filepath = db.export_to_json('pre_migration_backup.json')
print(f"Exported to {filepath}")
```

**CSV Export**:
```bash
python export_utils.py --format csv --output pre_migration_backup.csv --db-path inference_results.db
```

---

## Schema Evolution Guidelines

### When to Create a Migration

1. **Adding Columns**: New data fields required by application
2. **Modifying Constraints**: Changing CHECK constraints or adding NOT NULL
3. **Adding Indexes**: New query patterns require optimization
4. **Creating Views**: New reporting requirements
5. **Data Transformation**: Existing data needs restructuring

### When NOT to Create a Migration

1. **Application-Level Changes**: Logic changes without schema impact
2. **Configuration Changes**: Environment variables, file paths
3. **Documentation Updates**: README, comments, docs

### Migration Naming Convention

```
V{version}_{YYYYMMDD}_{description}.sql
```

Examples:
- `V1.1_20250115_add_user_feedback_column.sql`
- `V1.2_20250201_create_feedback_reasons_table.sql`
- `V2.0_20250301_partition_by_month.sql`

---

## Compatibility Matrix

| Schema Version | API Version | Dashboard Version | Minimum SQLite Version |
|----------------|-------------|-------------------|------------------------|
| 1.0 | 1.0+ | 1.0+ | 3.31.0 |

---

## Emergency Procedures

### Corrupted Database Recovery

1. **Check integrity**:
```bash
sqlite3 inference_results.db "PRAGMA integrity_check;"
```

2. **Recover from backup**:
```bash
cp backups/inference_results_YYYYMMDD_HHMMSS.db.gz ./
gunzip inference_results_YYYYMMDD_HHMMSS.db.gz
mv inference_results_YYYYMMDD_HHMMSS.db inference_results.db
```

3. **Export and reimport**:
```bash
sqlite3 corrupted.db ".dump" | sqlite3 recovered.db
```

### Failed Migration Recovery

1. **Stop all services**:
```bash
docker-compose down
```

2. **Restore from backup**:
```bash
cp inference_results.db.backup inference_results.db
```

3. **Verify schema**:
```bash
sqlite3 inference_results.db ".schema"
```

4. **Restart services**:
```bash
docker-compose up -d
```

---

## Change Request Process

### Proposing Schema Changes

1. Create issue with `[DB Schema]` prefix
2. Document:
   - Reason for change
   - Affected tables/columns
   - Backward compatibility impact
   - Performance implications
   - Migration script draft

3. Review with team
4. Create migration script
5. Test on backup database
6. Document in this log
7. Execute migration

### Approval Requirements

- **Non-breaking changes**: Technical lead approval
- **Breaking changes**: Full team review
- **Data transformations**: Data validation plan required

---

## Related Documentation
- See [database-schema.md](./database-schema.md) for current schema details
- See [query-patterns.md](./query-patterns.md) for query performance impact
- See [relationship-map.md](./relationship-map.md) for relationship changes

---

## Appendix: SQLite Version Notes

**Current Target**: SQLite 3.31.0+

**Key Features Used**:
- `AUTOINCREMENT` keyword
- `CHECK` constraints
- `DEFAULT` expressions with functions
- Views with aggregations
- Indexes on expressions

**Not Used** (available in 3.35.0+):
- `RETURNING` clause
- Generated columns
- Materialized views (SQLite doesn't support)

---

## Questions & Contact

For questions about database migrations, contact:
- Database Administrator: [contact info]
- See `DEPLOYMENT.md` for production deployment procedures
- See `DATABASE_SETUP.md` for initial setup instructions

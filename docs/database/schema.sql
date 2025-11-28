-- ============================================================================
-- AI Inference Results Database Schema
-- SQLite database for tracking all inference results
-- ============================================================================
-- Version: 1.0
-- Last Updated: 2025-10-01
-- Description: Complete schema for AI timesheet inference results tracking
-- ============================================================================

-- ============================================================================
-- TABLES
-- ============================================================================

-- Primary table for storing all inference classification results
CREATE TABLE IF NOT EXISTS inference_results (
    -- Primary key
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    -- Temporal information
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_date DATE DEFAULT (DATE('now')) NOT NULL,

    -- Core inference data
    sentence TEXT NOT NULL,
    answer TEXT NOT NULL CHECK (answer IN ('accepted', 'rejected')),
    reason TEXT,
    mode TEXT NOT NULL CHECK (mode IN ('BERT', 'LLM')),

    -- Model metadata
    score REAL,                    -- BERT confidence score (0.0-1.0)
    entropy_value REAL,            -- Uncertainty measure

    -- Batch processing
    batch_id TEXT,                 -- UUID for batch requests

    -- Name detection
    name_detected BOOLEAN DEFAULT FALSE NOT NULL,
    detected_name TEXT,

    -- Processing metadata
    deep_thinking BOOLEAN DEFAULT FALSE NOT NULL,
    processing_time_ms INTEGER,
    language TEXT                  -- Detected language code (en, de, etc.)
);

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Time-based query optimization
CREATE INDEX IF NOT EXISTS idx_timestamp
ON inference_results(timestamp);

-- Batch lookup optimization
CREATE INDEX IF NOT EXISTS idx_batch_id
ON inference_results(batch_id);

-- Classification filtering optimization
CREATE INDEX IF NOT EXISTS idx_answer_mode
ON inference_results(answer, mode);

-- Date-range query optimization
CREATE INDEX IF NOT EXISTS idx_created_date
ON inference_results(created_date);

-- ============================================================================
-- VIEWS
-- ============================================================================

-- Daily statistics aggregation view
-- Provides pre-calculated metrics grouped by date
CREATE VIEW IF NOT EXISTS daily_stats AS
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
ORDER BY date DESC;

-- Model performance analysis view
-- Provides aggregated performance metrics by mode and answer
CREATE VIEW IF NOT EXISTS model_performance AS
SELECT
    mode,
    answer,
    COUNT(*) as count,
    AVG(score) as avg_score,
    MIN(score) as min_score,
    MAX(score) as max_score,
    AVG(processing_time_ms) as avg_processing_time_ms
FROM inference_results
GROUP BY mode, answer;

-- ============================================================================
-- SCHEMA NOTES
-- ============================================================================
--
-- 1. SQLite-specific features used:
--    - AUTOINCREMENT for id generation
--    - CHECK constraints for enum-like validation
--    - DATE() function for date extraction
--    - BOOLEAN stored as INTEGER (0/1)
--
-- 2. Performance considerations:
--    - Indexes cover common query patterns
--    - Views pre-aggregate frequently accessed statistics
--    - created_date denormalization for faster date filtering
--
-- 3. Data integrity:
--    - CHECK constraints ensure valid answer and mode values
--    - NOT NULL on critical fields prevents incomplete records
--    - Foreign key relationships not used (single-table design)
--
-- ============================================================================

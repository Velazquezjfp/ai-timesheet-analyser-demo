-- AI Inference Results Database Schema
-- SQLite database for tracking all inference results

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

-- Index for efficient queries on common search patterns
CREATE INDEX IF NOT EXISTS idx_timestamp ON inference_results(timestamp);
CREATE INDEX IF NOT EXISTS idx_batch_id ON inference_results(batch_id);
CREATE INDEX IF NOT EXISTS idx_answer_mode ON inference_results(answer, mode);
CREATE INDEX IF NOT EXISTS idx_created_date ON inference_results(created_date);

-- View for daily statistics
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

-- View for model performance analysis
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
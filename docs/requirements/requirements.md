# Project Requirements

## Functional Requirements

### F-001: Change dashboard header color from purple to blue

**Status:** proposed

**Description:**
Modify the dashboard header background gradient from purple (#667eea to #764ba2) to blue RGB(0,180,231). The header element currently uses a linear gradient in dashboard.css at line 25. The new background should be a solid blue color RGB(0,180,231) which translates to hex #00B4E7. This change affects the header section containing the title "AI Inference Dashboard" and subtitle "Real-time analytics for activity classification" in dashboard.html.

**Changes Required:**
- CSS: dashboard/static/dashboard.css header background property (line 25)
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/static/dashboard.css
  - Change from: `background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);`
  - Change to: `background: #00B4E7;` or `background: rgb(0, 180, 231);`
- No database changes required
- No API changes required

**Test Cases:**
- TC-F-001-01: Open dashboard at http://localhost:8001, verify header background displays solid blue RGB(0,180,231)
- TC-F-001-02: Verify header text remains white and readable against blue background
- TC-F-001-03: Test on mobile viewport (max-width: 768px), verify blue header displays correctly
- TC-F-001-04: Verify no gradient is visible, only solid blue color
- TC-F-001-05: Inspect CSS in browser DevTools, confirm background property is rgb(0, 180, 231) or #00B4E7
- TC-F-001-06: Clear browser cache and reload, verify blue color persists

**Created:** 2025-10-01T12:00:00Z

---

### F-002: Fix total inferences count calculation on dashboard

**Status:** proposed

**Description:**
The dashboard summary card "Total Inferences" displays incorrect count (showing 100 when actual BERT count is 250+ and LLM count is 182+). Investigation shows the issue is in dashboard.py api_stats endpoint at line 176, which uses `len(recent)` where `recent` is limited to 100 records by `get_recent_inferences(100)` call at line 169. The total should query the entire inference_results table COUNT(*), not just the recent 100 records. The fix requires adding a new database method to DashboardDB class to get total count from inference_results table and updating the summary calculation in api_stats endpoint.

**Changes Required:**
- Database Method: Add get_total_count() method to DashboardDB class in dashboard/src/dashboard.py
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/src/dashboard.py
  - Query: `SELECT COUNT(*) as total FROM inference_results`
- API: Modify api_stats endpoint (line 164-211) to use total count from database
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/src/dashboard.py
  - Replace: `total_inferences = len(recent) if recent else 0` (line 176)
  - With: `total_inferences = db.get_total_count()`
- Frontend: No changes required (dashboard.js already displays total_inferences from API)
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/static/dashboard.js

**Test Cases:**
- TC-F-002-01: Insert 500 test records (300 BERT accepted, 150 BERT rejected, 50 LLM rejected), verify dashboard shows "Total Inferences: 500"
- TC-F-002-02: Verify "BERT vs LLM" card shows correct ratio (450 / 50) when 500 total records exist
- TC-F-002-03: With empty database (0 records), verify dashboard shows "Total Inferences: 0" without errors
- TC-F-002-04: Insert 1 record, verify count increments to 1 immediately after refresh
- TC-F-002-05: Verify acceptance rate calculation uses correct total: (accepted_count / total_inferences * 100)
- TC-F-002-06: Test with exactly 100 records, verify count shows 100 (edge case where bug would be hidden)
- TC-F-002-07: Query GET /api/stats endpoint directly, verify response JSON contains correct total_inferences value

**Created:** 2025-10-01T12:15:00Z

---

### F-003: Implement batch processing with internal summaries for AI insights

**Status:** proposed

**Description:**
The AIInsightsGenerator class in dashboard/src/ai_insights.py currently processes all database records at once when generating insights, which risks exceeding Gemini API token limits for large datasets. Implement a batch processing strategy that: 1) Retrieves records in batches of 500 from inference_results table using LIMIT/OFFSET, 2) Generates intermediate summary for each batch using Gemini API with condensed prompt, 3) Stores batch summaries in temporary list, 4) After all batches processed, creates final verdict by sending all batch summaries to Gemini for consolidated analysis. Modify generate_pattern_analysis() and generate_quality_assessment() methods to use this strategy. Add new private methods: _process_batch_summary(batch_data) and _generate_final_verdict(batch_summaries).

**Changes Required:**
- Module: dashboard/src/ai_insights.py AIInsightsGenerator class
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/src/ai_insights.py
  - Add method: _fetch_records_in_batches(batch_size=500) -> Generator yielding batches
  - Add method: _process_batch_summary(batch_data: List[Dict]) -> str returning condensed summary
  - Add method: _generate_final_verdict(batch_summaries: List[str]) -> str for final analysis
  - Modify: generate_pattern_analysis() to use batch processing (line 126-175)
  - Modify: generate_quality_assessment() to use batch processing (line 177-226)
- Database: No schema changes, uses existing inference_results table queries
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db
- Configuration: Add BATCH_SIZE constant (default 500) to ai_insights.py

**Test Cases:**
- TC-F-003-01: Insert 1500 records, verify AIInsightsGenerator processes in 3 batches of 500 each
- TC-F-003-02: With 1500 records, verify final verdict includes insights from all 3 batches
- TC-F-003-03: With 250 records (less than batch size), verify single batch processing works correctly
- TC-F-003-04: Mock Gemini API to count requests, verify N batches = N+1 API calls (N batch summaries + 1 final verdict)
- TC-F-003-05: Verify batch summaries are cached properly to avoid redundant processing
- TC-F-003-06: Test with 5000 records, verify process completes without token limit errors
- TC-F-003-07: Verify final verdict prompt contains all batch summaries with proper formatting
- TC-F-003-08: Test edge case with exactly 500 records, verify single batch processing
- TC-F-003-09: Verify dashboard displays final insights correctly after batch processing completes

**Created:** 2025-10-01T12:30:00Z

---

### F-004: Add database reset endpoint with safety code

**Status:** proposed

**Description:**
Create new POST endpoint /admin/reset-database in main inference API (main.py) that erases all records from the inference_results table. Endpoint must require JSON body with field "safety_code" STRING matching value "270195" exactly. If code matches, execute DELETE FROM inference_results and return success message with count of deleted records. If code is missing or incorrect, return 403 Forbidden with error message. Add corresponding button in dashboard UI (dashboard.html) that prompts user for safety code using JavaScript prompt() before making POST request to endpoint. Button should be styled with red warning color and placed in a new "Admin Actions" section at bottom of dashboard.

**Changes Required:**
- API Endpoint: Add POST /admin/reset-database to main.py
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/main.py
  - Location: After line 344 (after /health endpoint)
  - Request body: {"safety_code": "270195"}
  - Response 200: {"message": "Database reset successful", "deleted_records": INTEGER}
  - Response 403: {"detail": "Invalid or missing safety code"}
  - Response 500: {"detail": "Database error: ..."}
- Database Method: Add reset_database(safety_code: str) -> int to InferenceDB class
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/db_manager.py
  - Location: After cleanup_old_records method (line 190)
  - Validates safety_code == "270195"
  - Executes: DELETE FROM inference_results
  - Returns: rowcount of deleted records
- Frontend HTML: Add "Admin Actions" section to dashboard.html
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/templates/dashboard.html
  - Location: After insights-container (line 113)
  - Add button with id="reset-database-btn" styled with red background
- Frontend JS: Add resetDatabase() function to dashboard.js
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/static/dashboard.js
  - Location: After exportData function (line 385)
  - Prompts user for safety code, makes POST request to /admin/reset-database
  - Shows confirmation dialog with deleted count on success

**Test Cases:**
- TC-F-004-01: POST /admin/reset-database with correct code "270195", verify all records deleted and response returns deleted count
- TC-F-004-02: POST /admin/reset-database with incorrect code "123456", verify 403 Forbidden returned
- TC-F-004-03: POST /admin/reset-database without safety_code field, verify 403 Forbidden returned
- TC-F-004-04: POST with empty safety_code "", verify 403 Forbidden returned
- TC-F-004-05: Insert 100 records, reset database, verify database has 0 records and response shows "deleted_records": 100
- TC-F-004-06: Click reset button in dashboard, enter wrong code in prompt, verify error message displayed
- TC-F-004-07: Click reset button in dashboard, enter correct code "270195", verify success confirmation shown with count
- TC-F-004-08: After successful reset, refresh dashboard and verify all counters show 0
- TC-F-004-09: Test SQL injection attempt with safety_code: "270195'; DROP TABLE inference_results;--", verify rejected safely
- TC-F-004-10: Verify endpoint requires POST method (GET returns 405 Method Not Allowed)

**Created:** 2025-10-01T12:45:00Z

---

### F-005: Add test mode parameter to inference API

**Status:** proposed

**Description:**
Modify the /predict endpoint in main.py to accept optional "test" parameter BOOLEAN in both Sentence and BatchSentences Pydantic models. Default value is false. When test=true, the inference processing executes normally (BERT classification, LLM analysis if needed) but skips database logging by bypassing db.log_inference() and db.log_batch_inferences() calls. When test=false or omitted, behavior remains unchanged (save to database). This allows testing inference logic without polluting production database. Add test parameter to process_single_sentence() function signature and pass through from endpoint handler. Update API documentation in endpoints.md to describe test parameter usage.

**Changes Required:**
- Data Model: Modify Sentence Pydantic model in main.py (line 28-36)
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/main.py
  - Add field: `test: bool = False` after llm field
- Data Model: Modify BatchSentences Pydantic model in main.py (line 38-40)
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/main.py
  - Add field: `test: bool = False` after llm field
- Function Signature: Modify process_single_sentence() in main.py (line 171-273)
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/main.py
  - Change signature: `def process_single_sentence(test_sentence: str, llm_enabled: bool = True, test_mode: bool = False) -> dict`
- API Endpoint: Modify POST /predict endpoint in main.py (line 50-119)
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/main.py
  - Batch request: Pass request.test to process_single_sentence (line 67)
  - Batch request: Wrap db.log_batch_inferences in if not request.test (line 87-90)
  - Single request: Pass request.test to process_single_sentence (line 96)
  - Single request: Wrap db.log_inference in if not request.test (line 100-115)
- Documentation: Update endpoints.md POST /predict section
  - Source: /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/docs/apis/endpoints.md
  - Add test parameter to request body documentation (line 44-80)

**Test Cases:**
- TC-F-005-01: POST /predict with {"sentence": "Test activity", "test": true}, verify response returns classification without saving to database
- TC-F-005-02: POST /predict with {"sentence": "Test activity", "test": false}, verify response returns classification AND saves to database
- TC-F-005-03: POST /predict with {"sentence": "Test activity"} (test omitted), verify defaults to test=false and saves to database
- TC-F-005-04: Check database count before test=true request, send request, verify count unchanged after request
- TC-F-005-05: Batch request with {"sentences": ["A", "B"], "test": true}, verify 0 records saved to database
- TC-F-005-06: Batch request with {"sentences": ["A", "B"], "test": false}, verify 2 records saved with same batch_id
- TC-F-005-07: Send test=true request, verify response format identical to test=false (same fields: answer, reason, mode, score)
- TC-F-005-08: Test with LLM-triggered case (uncertain BERT prediction), verify LLM processing occurs but no database save when test=true
- TC-F-005-09: Performance test: 100 requests with test=true, verify faster execution than test=false (no DB overhead)

**Created:** 2025-10-01T13:00:00Z

---

## Non-Functional Requirements

---

## Data Requirements

---

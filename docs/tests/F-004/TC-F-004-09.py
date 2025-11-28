"""
Test Case: TC-F-004-09
Requirement: F-004 - Add database reset endpoint with safety code
Description: Test SQL injection attempt with safety_code: "270195'; DROP TABLE inference_results;--", verify rejected safely
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_004_09():
    """Test SQL injection attempt is rejected safely"""

    api_endpoint = "http://localhost:8000/admin/reset-database"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    # SQL injection payload
    malicious_code = "270195'; DROP TABLE inference_results;--"

    # Send malicious request
    response = requests.post(
        api_endpoint,
        json={"safety_code": malicious_code},
        timeout=10
    )

    # Should be rejected (403 Forbidden) because code doesn't match exactly "270195"
    assert response.status_code == 403, \
        f"Expected 403 Forbidden for SQL injection attempt, got {response.status_code}"

    data = response.json()
    assert "Invalid or missing safety code" in data.get("detail", ""), \
        "Should reject SQL injection attempt with invalid code error"

    # Verify database table still exists
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='inference_results'")
        table_exists = cursor.fetchone() is not None
        assert table_exists, "inference_results table should still exist after SQL injection attempt"

        print("Success: SQL injection attempt rejected, table still exists")

    finally:
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_004_09()
        print("TC-F-004-09: PASSED")
    except AssertionError as e:
        print(f"TC-F-004-09: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-004-09: ERROR - {e}")

"""
Test Case: TC-F-005-04
Requirement: F-005 - Add test mode parameter to inference API
Description: Check database count before test=true request, send request, verify count unchanged after request
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_005_04():
    """Verify database count remains unchanged with test=true"""

    api_endpoint = "http://localhost:8000/predict"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Count before
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        count_before = cursor.fetchone()[0]
        print(f"Database count before test=true request: {count_before}")

        # Send test=true request
        response = requests.post(
            api_endpoint,
            json={"sentence": "TC-F-005-04 test mode no save", "test": True},
            timeout=10
        )

        assert response.status_code == 200, f"Request failed: {response.status_code}"

        # Count after
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        count_after = cursor.fetchone()[0]
        print(f"Database count after test=true request: {count_after}")

        # Verify unchanged
        assert count_after == count_before, \
            f"Count changed from {count_before} to {count_after} (should remain unchanged with test=true)"

        print("Success: Database count unchanged with test=true")

    finally:
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_005_04()
        print("TC-F-005-04: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-04: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-04: ERROR - {e}")

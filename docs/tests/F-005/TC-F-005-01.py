"""
Test Case: TC-F-005-01
Requirement: F-005 - Add test mode parameter to inference API
Description: POST /predict with {"sentence": "Test activity", "test": true}, verify response returns classification without saving to database
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_005_01():
    """Test inference with test=true does not save to database"""

    api_endpoint = "http://localhost:8000/predict"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Get initial count
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        initial_count = cursor.fetchone()[0]
        print(f"Initial database count: {initial_count}")

        # Send inference request with test=true
        response = requests.post(
            api_endpoint,
            json={"sentence": "Test activity TC-F-005-01", "test": True},
            timeout=10
        )

        # Verify response is successful
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()

        # Verify response contains classification
        assert "answer" in data, "Response missing 'answer' field"
        assert "reason" in data, "Response missing 'reason' field"
        assert data["answer"] in ["accepted", "rejected"], \
            f"Invalid answer value: {data['answer']}"

        print(f"Classification result: {data['answer']}")

        # Verify database count unchanged
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        final_count = cursor.fetchone()[0]

        assert final_count == initial_count, \
            f"Database count changed from {initial_count} to {final_count} (should remain unchanged)"

        print("Success: Classification returned without database save")

    finally:
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_005_01()
        print("TC-F-005-01: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-01: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-01: ERROR - {e}")

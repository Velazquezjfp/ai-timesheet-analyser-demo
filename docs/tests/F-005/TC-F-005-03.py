"""
Test Case: TC-F-005-03
Requirement: F-005 - Add test mode parameter to inference API
Description: POST /predict with {"sentence": "Test activity"} (test omitted), verify defaults to test=false and saves to database
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_005_03():
    """Test inference without test parameter defaults to test=false (saves to DB)"""

    api_endpoint = "http://localhost:8000/predict"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Get initial count
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        initial_count = cursor.fetchone()[0]
        print(f"Initial database count: {initial_count}")

        # Send inference request WITHOUT test parameter
        test_sentence = "Test activity TC-F-005-03 default behavior"
        response = requests.post(
            api_endpoint,
            json={"sentence": test_sentence},  # No "test" field
            timeout=10
        )

        # Verify response is successful
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "answer" in data, "Response missing 'answer' field"
        print(f"Classification result: {data['answer']}")

        # Verify database count increased by 1 (default behavior: save to DB)
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        final_count = cursor.fetchone()[0]

        assert final_count == initial_count + 1, \
            f"Expected count {initial_count + 1}, got {final_count} (default should save to DB)"

        print("Success: Default behavior (test omitted) saves to database")

    finally:
        # Cleanup
        cursor.execute("DELETE FROM inference_results WHERE sentence LIKE 'Test activity TC-F-005-03%'")
        conn.commit()
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_005_03()
        print("TC-F-005-03: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-03: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-03: ERROR - {e}")

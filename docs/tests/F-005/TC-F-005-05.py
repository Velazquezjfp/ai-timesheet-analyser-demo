"""
Test Case: TC-F-005-05
Requirement: F-005 - Add test mode parameter to inference API
Description: Batch request with {"sentences": ["A", "B"], "test": true}, verify 0 records saved to database
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_005_05():
    """Test batch inference with test=true does not save to database"""

    api_endpoint = "http://localhost:8000/predict"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Get initial count
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        initial_count = cursor.fetchone()[0]
        print(f"Initial database count: {initial_count}")

        # Send batch inference request with test=true
        response = requests.post(
            api_endpoint,
            json={
                "sentences": [
                    "TC-F-005-05 batch sentence A",
                    "TC-F-005-05 batch sentence B"
                ],
                "test": True
            },
            timeout=10
        )

        # Verify response is successful
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()

        # Verify batch response structure
        assert "results" in data, "Response missing 'results' field"
        assert len(data["results"]) == 2, f"Expected 2 results, got {len(data['results'])}"

        for result in data["results"]:
            assert "answer" in result, "Result missing 'answer' field"
            print(f"Batch result: {result['answer']}")

        # Verify database count unchanged (0 records saved)
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        final_count = cursor.fetchone()[0]

        assert final_count == initial_count, \
            f"Database count changed from {initial_count} to {final_count} (should remain unchanged)"

        print("Success: Batch inference with test=true did not save records")

    finally:
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_005_05()
        print("TC-F-005-05: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-05: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-05: ERROR - {e}")

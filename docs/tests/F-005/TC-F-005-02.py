"""
Test Case: TC-F-005-02
Requirement: F-005 - Add test mode parameter to inference API
Description: POST /predict with {"sentence": "Test activity", "test": false}, verify response returns classification AND saves to database
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_005_02():
    """Test inference with test=false saves to database"""

    api_endpoint = "http://localhost:8000/predict"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Get initial count
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        initial_count = cursor.fetchone()[0]
        print(f"Initial database count: {initial_count}")

        # Send inference request with test=false
        test_sentence = "Test activity TC-F-005-02 save to db"
        response = requests.post(
            api_endpoint,
            json={"sentence": test_sentence, "test": False},
            timeout=10
        )

        # Verify response is successful
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "answer" in data, "Response missing 'answer' field"
        print(f"Classification result: {data['answer']}")

        # Verify database count increased by 1
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        final_count = cursor.fetchone()[0]

        assert final_count == initial_count + 1, \
            f"Expected count {initial_count + 1}, got {final_count}"

        # Verify the record exists in database
        cursor.execute(
            "SELECT sentence FROM inference_results WHERE sentence = ? ORDER BY timestamp DESC LIMIT 1",
            (test_sentence,)
        )
        saved_record = cursor.fetchone()
        assert saved_record is not None, "Record not found in database"
        assert saved_record[0] == test_sentence, "Sentence mismatch in database"

        print("Success: Classification returned AND saved to database")

    finally:
        # Cleanup
        cursor.execute("DELETE FROM inference_results WHERE sentence LIKE 'Test activity TC-F-005-02%'")
        conn.commit()
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_005_02()
        print("TC-F-005-02: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-02: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-02: ERROR - {e}")

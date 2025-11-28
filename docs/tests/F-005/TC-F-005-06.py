"""
Test Case: TC-F-005-06
Requirement: F-005 - Add test mode parameter to inference API
Description: Batch request with {"sentences": ["A", "B"], "test": false}, verify 2 records saved with same batch_id
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_005_06():
    """Test batch inference with test=false saves records with same batch_id"""

    api_endpoint = "http://localhost:8000/predict"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Get initial count
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        initial_count = cursor.fetchone()[0]
        print(f"Initial database count: {initial_count}")

        # Send batch inference request with test=false
        response = requests.post(
            api_endpoint,
            json={
                "sentences": [
                    "TC-F-005-06 batch A save",
                    "TC-F-005-06 batch B save"
                ],
                "test": False
            },
            timeout=10
        )

        # Verify response is successful
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "results" in data, "Response missing 'results' field"
        assert len(data["results"]) == 2, f"Expected 2 results, got {len(data['results'])}"

        # Verify database count increased by 2
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        final_count = cursor.fetchone()[0]

        assert final_count == initial_count + 2, \
            f"Expected count {initial_count + 2}, got {final_count}"

        # Verify both records have the same batch_id
        cursor.execute("""
            SELECT batch_id, sentence FROM inference_results
            WHERE sentence LIKE 'TC-F-005-06 batch%'
            ORDER BY timestamp DESC
            LIMIT 2
        """)
        records = cursor.fetchall()

        assert len(records) == 2, f"Expected 2 records, found {len(records)}"

        batch_id_1 = records[0][0]
        batch_id_2 = records[1][0]

        assert batch_id_1 is not None, "batch_id should not be NULL"
        assert batch_id_1 == batch_id_2, \
            f"Batch records should have same batch_id: {batch_id_1} != {batch_id_2}"

        print(f"Success: 2 records saved with same batch_id: {batch_id_1}")

    finally:
        # Cleanup
        cursor.execute("DELETE FROM inference_results WHERE sentence LIKE 'TC-F-005-06 batch%'")
        conn.commit()
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_005_06()
        print("TC-F-005-06: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-06: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-06: ERROR - {e}")

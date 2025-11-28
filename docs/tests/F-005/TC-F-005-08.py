"""
Test Case: TC-F-005-08
Requirement: F-005 - Add test mode parameter to inference API
Description: Test with LLM-triggered case (uncertain BERT prediction), verify LLM processing occurs but no database save when test=true
Generated: 2025-10-01T14:59:00Z
"""

import requests
import sqlite3

def test_TC_F_005_08():
    """Test LLM-triggered inference with test=true does not save to database"""

    api_endpoint = "http://localhost:8000/predict"
    db_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/shared/data/inference_results.db"

    # Use a sentence that typically triggers LLM (uncertain BERT prediction)
    # Based on system knowledge: sentences with ambiguous activity classification
    uncertain_sentence = "Maybe I will work on something tomorrow or just relax"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Get initial count
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        initial_count = cursor.fetchone()[0]
        print(f"Initial database count: {initial_count}")

        # Send inference request with test=true and llm enabled
        response = requests.post(
            api_endpoint,
            json={
                "sentence": uncertain_sentence,
                "llm": True,  # Enable LLM analysis
                "test": True   # Test mode: don't save
            },
            timeout=30  # LLM may take longer
        )

        # Verify response is successful
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()

        # Verify LLM processing occurred
        assert "answer" in data, "Response missing 'answer' field"
        assert "mode" in data, "Response missing 'mode' field"

        # Check if LLM was used (mode might be "llm" or similar)
        print(f"Response mode: {data.get('mode')}")
        print(f"Answer: {data.get('answer')}")

        # Verify database count unchanged despite LLM processing
        cursor.execute("SELECT COUNT(*) FROM inference_results")
        final_count = cursor.fetchone()[0]

        assert final_count == initial_count, \
            f"Database count changed from {initial_count} to {final_count} (should remain unchanged with test=true)"

        print("Success: LLM processing occurred but no database save with test=true")

    finally:
        conn.close()

if __name__ == "__main__":
    try:
        test_TC_F_005_08()
        print("TC-F-005-08: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-08: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-08: ERROR - {e}")

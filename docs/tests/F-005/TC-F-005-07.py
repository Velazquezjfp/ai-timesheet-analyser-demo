"""
Test Case: TC-F-005-07
Requirement: F-005 - Add test mode parameter to inference API
Description: Send test=true request, verify response format identical to test=false (same fields: answer, reason, mode, score)
Generated: 2025-10-01T14:59:00Z
"""

import requests

def test_TC_F_005_07():
    """Verify response format identical between test=true and test=false"""

    api_endpoint = "http://localhost:8000/predict"
    test_sentence = "TC-F-005-07 format comparison"

    # Send request with test=true
    response_test = requests.post(
        api_endpoint,
        json={"sentence": test_sentence, "test": True},
        timeout=10
    )

    assert response_test.status_code == 200, f"test=true request failed: {response_test.status_code}"
    data_test = response_test.json()

    # Send request with test=false
    response_prod = requests.post(
        api_endpoint,
        json={"sentence": test_sentence, "test": False},
        timeout=10
    )

    assert response_prod.status_code == 200, f"test=false request failed: {response_prod.status_code}"
    data_prod = response_prod.json()

    # Verify both have same fields
    expected_fields = ["answer", "reason", "mode"]  # Based on requirement

    for field in expected_fields:
        assert field in data_test, f"test=true response missing '{field}' field"
        assert field in data_prod, f"test=false response missing '{field}' field"

    # Verify field types match
    assert type(data_test["answer"]) == type(data_prod["answer"]), "answer field type mismatch"
    assert type(data_test["reason"]) == type(data_prod["reason"]), "reason field type mismatch"
    assert type(data_test["mode"]) == type(data_prod["mode"]), "mode field type mismatch"

    # Verify both have same keys
    assert set(data_test.keys()) == set(data_prod.keys()), \
        f"Response keys differ: test={set(data_test.keys())} vs prod={set(data_prod.keys())}"

    print("Success: Response format identical between test=true and test=false")
    print(f"Response fields: {list(data_test.keys())}")

if __name__ == "__main__":
    try:
        test_TC_F_005_07()
        print("TC-F-005-07: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-07: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-07: ERROR - {e}")

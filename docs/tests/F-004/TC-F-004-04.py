"""
Test Case: TC-F-004-04
Requirement: F-004 - Add database reset endpoint with safety code
Description: POST with empty safety_code "", verify 403 Forbidden returned
Generated: 2025-10-01T14:59:00Z
"""

import requests

def test_TC_F_004_04():
    """Test database reset with empty safety_code string"""

    api_endpoint = "http://localhost:8000/admin/reset-database"

    # Send reset request with EMPTY safety_code
    response = requests.post(
        api_endpoint,
        json={"safety_code": ""},
        timeout=10
    )

    # Verify response
    assert response.status_code == 403, f"Expected 403 Forbidden, got {response.status_code}"

    data = response.json()
    assert "detail" in data, "Response missing 'detail' field"
    assert "Invalid or missing safety code" in data["detail"], \
        f"Unexpected error message: {data['detail']}"

    print("Success: Empty safety_code rejected with 403 Forbidden")

if __name__ == "__main__":
    try:
        test_TC_F_004_04()
        print("TC-F-004-04: PASSED")
    except AssertionError as e:
        print(f"TC-F-004-04: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-004-04: ERROR - {e}")

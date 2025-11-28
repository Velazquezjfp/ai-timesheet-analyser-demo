"""
Test Case: TC-F-004-02
Requirement: F-004 - Add database reset endpoint with safety code
Description: POST /admin/reset-database with incorrect code "123456", verify 403 Forbidden returned
Generated: 2025-10-01T14:59:00Z
"""

import requests

def test_TC_F_004_02():
    """Test database reset with incorrect safety code"""

    api_endpoint = "http://localhost:8000/admin/reset-database"

    # Send reset request with INCORRECT safety code
    response = requests.post(
        api_endpoint,
        json={"safety_code": "123456"},
        timeout=10
    )

    # Verify response
    assert response.status_code == 403, f"Expected 403 Forbidden, got {response.status_code}"

    data = response.json()
    assert "detail" in data, "Response missing 'detail' field"
    assert "Invalid or missing safety code" in data["detail"], \
        f"Unexpected error message: {data['detail']}"

    print("Success: Incorrect code rejected with 403 Forbidden")

if __name__ == "__main__":
    try:
        test_TC_F_004_02()
        print("TC-F-004-02: PASSED")
    except AssertionError as e:
        print(f"TC-F-004-02: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-004-02: ERROR - {e}")

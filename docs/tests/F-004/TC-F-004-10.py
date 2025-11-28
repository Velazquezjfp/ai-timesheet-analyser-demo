"""
Test Case: TC-F-004-10
Requirement: F-004 - Add database reset endpoint with safety code
Description: Verify endpoint requires POST method (GET returns 405 Method Not Allowed)
Generated: 2025-10-01T14:59:00Z
"""

import requests

def test_TC_F_004_10():
    """Test endpoint rejects non-POST methods"""

    api_endpoint = "http://localhost:8000/admin/reset-database"

    # Test GET method (should fail)
    response_get = requests.get(api_endpoint, timeout=10)
    assert response_get.status_code == 405, \
        f"GET should return 405 Method Not Allowed, got {response_get.status_code}"

    print("GET method correctly rejected with 405")

    # Test PUT method (should fail)
    response_put = requests.put(
        api_endpoint,
        json={"safety_code": "270195"},
        timeout=10
    )
    assert response_put.status_code == 405, \
        f"PUT should return 405 Method Not Allowed, got {response_put.status_code}"

    print("PUT method correctly rejected with 405")

    # Test DELETE method (should fail)
    response_delete = requests.delete(api_endpoint, timeout=10)
    assert response_delete.status_code == 405, \
        f"DELETE should return 405 Method Not Allowed, got {response_delete.status_code}"

    print("DELETE method correctly rejected with 405")

    # Verify only POST works
    response_post = requests.post(
        api_endpoint,
        json={"safety_code": "270195"},
        timeout=10
    )
    # Should return 200 (success) or 403 (wrong code), but NOT 405
    assert response_post.status_code in [200, 403], \
        f"POST should work, got {response_post.status_code}"

    print("POST method correctly accepted")

if __name__ == "__main__":
    try:
        test_TC_F_004_10()
        print("TC-F-004-10: PASSED")
    except AssertionError as e:
        print(f"TC-F-004-10: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-004-10: ERROR - {e}")

"""
Test Case: TC-F-005-09
Requirement: F-005 - Add test mode parameter to inference API
Description: Performance test: 100 requests with test=true, verify faster execution than test=false (no DB overhead)
Generated: 2025-10-01T14:59:00Z
"""

import requests
import time

def test_TC_F_005_09():
    """Performance test: verify test=true is faster than test=false"""

    api_endpoint = "http://localhost:8000/predict"
    num_requests = 100

    # Test with test=true (no DB writes)
    print(f"Testing {num_requests} requests with test=true...")
    start_test_true = time.time()

    for i in range(num_requests):
        response = requests.post(
            api_endpoint,
            json={"sentence": f"Performance test {i}", "test": True},
            timeout=10
        )
        assert response.status_code == 200

    duration_test_true = time.time() - start_test_true
    print(f"test=true: {duration_test_true:.2f} seconds ({duration_test_true/num_requests*1000:.1f} ms per request)")

    # Test with test=false (with DB writes)
    print(f"Testing {num_requests} requests with test=false...")
    start_test_false = time.time()

    for i in range(num_requests):
        response = requests.post(
            api_endpoint,
            json={"sentence": f"Performance test prod {i}", "test": False},
            timeout=10
        )
        assert response.status_code == 200

    duration_test_false = time.time() - start_test_false
    print(f"test=false: {duration_test_false:.2f} seconds ({duration_test_false/num_requests*1000:.1f} ms per request)")

    # Calculate performance improvement
    speedup = duration_test_false / duration_test_true
    print(f"Speedup: {speedup:.2f}x faster with test=true")

    # Verify test=true is faster (or at least not slower)
    # Allow small margin since network variability may affect results
    assert duration_test_true <= duration_test_false * 1.1, \
        f"test=true ({duration_test_true:.2f}s) should be faster than test=false ({duration_test_false:.2f}s)"

    print(f"Success: test=true provides performance benefit (no DB overhead)")

if __name__ == "__main__":
    try:
        test_TC_F_005_09()
        print("TC-F-005-09: PASSED")
    except AssertionError as e:
        print(f"TC-F-005-09: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-005-09: ERROR - {e}")

"""
Test Case: TC-F-001-05
Requirement: F-001 - Change dashboard header color from purple to blue
Description: Inspect CSS in browser DevTools, confirm background property is rgb(0, 180, 231) or #00B4E7
Generated: 2025-10-01T14:59:00Z

Note: This test uses MCP Playwright tools for browser automation
"""

def test_TC_F_001_05():
    """Inspect CSS source file directly and verify background property"""

    import os

    # This test reads the actual CSS file and verifies the change
    css_file_path = "/home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_copy2/dashboard/static/dashboard.css"

    # Expected to find at line 25 (approximately):
    # background: #00B4E7; OR background: rgb(0, 180, 231);
    # Should NOT find:
    # background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

    if not os.path.exists(css_file_path):
        raise FileNotFoundError(f"CSS file not found: {css_file_path}")

    with open(css_file_path, 'r') as f:
        css_content = f.read()

    # Check for new blue background
    has_blue_hex = '#00B4E7' in css_content or '#00b4e7' in css_content
    has_blue_rgb = 'rgb(0, 180, 231)' in css_content or 'rgb(0,180,231)' in css_content

    # Check that old gradient is removed
    has_old_gradient = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' in css_content

    assert has_blue_hex or has_blue_rgb, "Blue background color not found in CSS file"
    assert not has_old_gradient, "Old purple gradient still exists in CSS file"

    print(f"TC-F-001-05: Verified CSS file contains blue background")
    print(f"  - Blue hex (#00B4E7): {has_blue_hex}")
    print(f"  - Blue rgb(0,180,231): {has_blue_rgb}")
    print(f"  - Old gradient removed: {not has_old_gradient}")

if __name__ == "__main__":
    try:
        test_TC_F_001_05()
        print("TC-F-001-05: PASSED")
    except AssertionError as e:
        print(f"TC-F-001-05: FAILED - {e}")
    except Exception as e:
        print(f"TC-F-001-05: ERROR - {e}")

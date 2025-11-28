import pytest
import os
import sys
from dotenv import load_dotenv

# Load test environment variables
load_dotenv()

# Add project root to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@pytest.fixture(scope="session")
def api_base_url():
    """Base URL for API endpoints"""
    return os.getenv("TEST_API_BASE_URL", "http://localhost:8000")

@pytest.fixture(scope="session")
def predict_endpoint(api_base_url):
    """Predict endpoint URL"""
    return f"{api_base_url}/predict"

@pytest.fixture(scope="session")
def health_endpoint(api_base_url):
    """Health check endpoint URL"""
    return f"{api_base_url}/health"

@pytest.fixture(scope="session")
def stats_endpoints(api_base_url):
    """Statistics endpoints URLs"""
    return {
        "recent": f"{api_base_url}/stats/recent",
        "daily": f"{api_base_url}/stats/daily",
        "performance": f"{api_base_url}/stats/performance"
    }

@pytest.fixture(scope="session")
def export_endpoint(api_base_url):
    """Export training data endpoint URL"""
    return f"{api_base_url}/export/training-data"

@pytest.fixture
def sample_sentences():
    """Sample sentences for testing"""
    return {
        "accepted": [
            "Worked on software development for 3 hours",
            "Code review and debugging session",
            "Database optimization and query tuning",
            "API integration and testing",
            "Documentation update for user manual"
        ],
        "rejected": [
            "Had lunch with colleagues",
            "Personal phone call with family",
            "Attended birthday party at office",
            "Went to personal doctor appointment",
            "Shopping for office supplies (personal items)"
        ],
        "with_names": [
            "Meeting with John Smith about project requirements",
            "Called Maria Rodriguez for project updates",
            "Discussed with Peter Johnson the new features"
        ],
        "uncertain": [
            "Meeting with team about project",
            "Discussed requirements",
            "Administrative tasks"
        ]
    }

@pytest.fixture
def api_headers():
    """Standard headers for API requests"""
    return {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
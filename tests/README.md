# AI Timesheet API Test Suite

Comprehensive automated testing suite for the AI Timesheet Compliance Checker API.

## Overview

This test suite provides comprehensive coverage for the AI Timesheet Inference API, including:

- **API Endpoint Testing**: Full coverage of all inference endpoints
- **Data Validation**: Input validation and response structure verification
- **Performance Testing**: Response time and load testing
- **Edge Case Testing**: Error handling and boundary conditions
- **Integration Testing**: End-to-end workflow validation
- **Report Generation**: HTML, JSON, and coverage reports

## Test Structure

```
tests/
├── README.md              # This file
├── requirements.txt       # Test dependencies
├── pytest.ini           # Pytest configuration
├── conftest.py           # Test fixtures and configuration
├── run_tests.py          # Main test runner script
├── test_inference_api.py # Main test suite
└── test_utils.py         # Helper utilities and test data
```

## Prerequisites

1. **API Server Running**: The API must be running and accessible
2. **Environment Variables**: Configure test endpoints in `.env` file
3. **Python Dependencies**: Install test requirements

## Environment Configuration

### Required Environment Variables

Add these variables to your `.env` file in the project root:

```bash
# Test Environment Configuration
TEST_API_BASE_URL = "http://localhost:8000"
```

### Optional Environment Variables

```bash
# For different environments
TEST_API_BASE_URL = "http://staging.example.com:8000"  # Staging
TEST_API_BASE_URL = "https://api.production.com"       # Production
```

## Installation

1. **Install test dependencies**:
   ```bash
   cd tests
   pip install -r requirements.txt
   ```

2. **Verify API is running**:
   ```bash
   curl http://localhost:8000/health
   ```

3. **Configure environment variables** in `.env` file

## Running Tests

### Quick Start

```bash
# Run all tests with automated setup
python tests/run_tests.py
```

### Manual Test Execution

```bash
# Run all tests
pytest tests/

# Run specific test class
pytest tests/test_inference_api.py::TestInferenceAPI

# Run with verbose output
pytest -v tests/

# Run and generate reports
pytest tests/ --html=tests_results/report.html --json-report --json-report-file=tests_results/report.json
```

### Test Suite Options

```bash
# Run specific test suites
python tests/run_tests.py --suite api          # API endpoint tests
python tests/run_tests.py --suite stats        # Statistics endpoint tests
python tests/run_tests.py --suite edge         # Edge case tests
python tests/run_tests.py --suite performance  # Performance tests

# Skip health check (useful for CI/CD)
python tests/run_tests.py --no-health-check

# Install dependencies only
python tests/run_tests.py --install-deps
```

## Test Categories

### 1. API Endpoint Tests (`TestInferenceAPI`)

- **Single Sentence Prediction**: Test individual sentence analysis
- **Batch Processing**: Test multiple sentences at once
- **LLM Mode Control**: Test with LLM enabled/disabled
- **Name Detection**: Test rejection of sentences with person names
- **Response Validation**: Verify response structure and data types

### 2. Statistics Tests (`TestStatisticsEndpoints`)

- **Recent Stats**: Test `/stats/recent` endpoint
- **Daily Stats**: Test `/stats/daily` endpoint  
- **Performance Stats**: Test `/stats/performance` endpoint

### 3. Export Tests (`TestExportEndpoint`)

- **Training Data Export**: Test data export functionality

### 4. Edge Case Tests (`TestEdgeCases`)

- **Multilingual Support**: Test different languages
- **Special Characters**: Test unicode and symbols
- **Mixed Content Batches**: Test complex batch scenarios
- **Error Handling**: Test malformed requests

## Test Data

The test suite includes comprehensive test data:

- **Accepted Activities**: Typical work-related tasks
- **Rejected Activities**: Non-work activities
- **Names Detection**: Activities containing person names
- **Uncertain Cases**: Activities requiring LLM analysis
- **Multilingual**: German, Spanish, French test cases
- **Special Characters**: Unicode, symbols, emojis

## Generated Reports

Tests generate multiple types of reports in `tests_results/`:

### HTML Report (`report.html`)
- Interactive web-based test results
- Detailed failure information
- Screenshots and logs

### JSON Report (`report.json`)
- Machine-readable test results
- Integration with CI/CD systems
- Detailed test metadata

### Coverage Reports
- **HTML Coverage** (`coverage_html/index.html`): Interactive coverage report
- **XML Coverage** (`coverage.xml`): Machine-readable coverage data

### Test Summary (`test_summary.json`)
- High-level test execution summary
- Pass rates and performance metrics
- Timestamp and environment information

## Performance Testing

The test suite includes performance validation:

- **Response Time**: Ensures API responds within acceptable timeframes
- **Concurrent Requests**: Tests handling of simultaneous requests
- **Load Testing**: Validates performance under batch processing

## CI/CD Integration

### GitHub Actions Example

```yaml
name: API Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Start API Server
        run: |
          pip install -r requirements.txt
          uvicorn main:app --host 0.0.0.0 --port 8000 &
          sleep 10
      
      - name: Run Tests
        run: python tests/run_tests.py
        
      - name: Upload Test Reports
        uses: actions/upload-artifact@v3
        with:
          name: test-reports
          path: tests_results/
```

### Jenkins Pipeline Example

```groovy
pipeline {
    agent any
    
    stages {
        stage('Setup') {
            steps {
                sh 'pip install -r requirements.txt'
                sh 'pip install -r tests/requirements.txt'
            }
        }
        
        stage('Start API') {
            steps {
                sh 'uvicorn main:app --host 0.0.0.0 --port 8000 &'
                sh 'sleep 10'
            }
        }
        
        stage('Test') {
            steps {
                sh 'python tests/run_tests.py'
            }
        }
    }
    
    post {
        always {
            publishHTML([
                allowMissing: false,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'tests_results',
                reportFiles: 'report.html',
                reportName: 'Test Report'
            ])
        }
    }
}
```

## Troubleshooting

### Common Issues

1. **Connection Refused**
   ```
   Error: Cannot connect to API at http://localhost:8000
   Solution: Ensure API server is running with `uvicorn main:app --port 8000`
   ```

2. **Import Errors**
   ```
   Error: ModuleNotFoundError: No module named 'pytest'
   Solution: Install test dependencies with `pip install -r tests/requirements.txt`
   ```

3. **Test Timeouts**
   ```
   Error: Tests timed out after 10 minutes
   Solution: Check API performance or increase timeout in run_tests.py
   ```

4. **Environment Variables Not Found**
   ```
   Error: TEST_API_BASE_URL not configured
   Solution: Add TEST_API_BASE_URL to your .env file
   ```

### Debug Mode

Run tests with debug information:

```bash
# Verbose output with logging
pytest -v -s --log-cli-level=DEBUG tests/

# Single test with debug
pytest -v -s tests/test_inference_api.py::TestInferenceAPI::test_single_sentence_accepted
```

### Manual API Testing

Test API manually before running automated tests:

```bash
# Health check
curl http://localhost:8000/health

# Single prediction
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{"sentence": "Software development work"}'

# Batch prediction
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{"sentences": ["Coding work", "Personal call"], "llm": false}'
```

## Contributing

When adding new tests:

1. Follow existing naming conventions
2. Add appropriate test markers (`@pytest.mark.api`, etc.)
3. Include docstrings explaining test purpose
4. Use fixtures for common setup
5. Add test data to `test_utils.py` if reusable
6. Update this README if adding new test categories

## Test Markers

Available pytest markers:

- `@pytest.mark.api`: API endpoint tests
- `@pytest.mark.integration`: Integration tests
- `@pytest.mark.performance`: Performance tests
- `@pytest.mark.slow`: Long-running tests

Use markers to run specific test types:

```bash
# Run only API tests
pytest -m api

# Skip slow tests
pytest -m "not slow"

# Run performance tests only
pytest -m performance
```
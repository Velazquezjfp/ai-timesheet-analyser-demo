# API Documentation

Comprehensive API documentation for the AI Timesheet Compliance Checker service.

---

## Documentation Structure

This directory contains complete API documentation for both the Inference API and Dashboard services.

### Core Documentation Files

| File | Description | Use When |
|------|-------------|----------|
| **[openapi.json](./openapi.json)** | OpenAPI 3.0.3 specification (JSON) | Importing into API tools (Postman, Insomnia) |
| **[openapi.yaml](./openapi.yaml)** | OpenAPI 3.0.3 specification (YAML) | Human-readable spec, Swagger editors |
| **[endpoints.md](./endpoints.md)** | Detailed endpoint reference | Understanding endpoint behavior and examples |
| **[authentication.md](./authentication.md)** | Security and authentication guide | Security setup, access control |
| **[api-changelog.md](./api-changelog.md)** | Version history and changes | Tracking API evolution, migration planning |

---

## Quick Start

### View Interactive Documentation

The API provides built-in interactive documentation:

**Swagger UI:**
```
http://localhost:8000/docs
```

**ReDoc:**
```
http://localhost:8000/redoc
```

### Import OpenAPI Spec

**Postman:**
1. Open Postman
2. Click "Import" → "File"
3. Select `openapi.json` from this directory
4. All endpoints will be imported with examples

**Insomnia:**
1. Open Insomnia
2. Click "Create" → "Import From File"
3. Select `openapi.json` or `openapi.yaml`

**Swagger Editor:**
1. Go to https://editor.swagger.io/
2. File → Import File
3. Select `openapi.yaml`

---

## API Overview

### Base URLs

| Environment | URL | Description |
|------------|-----|-------------|
| **Local Development** | `http://localhost:8000` | For local testing and development |
| **Production** | `https://tscheckerservices.bosenet.com` | Production server (India Server 1.0) |

### Core Endpoints

#### Inference
- **POST /predict** - Analyze work activity descriptions
  - Single sentence or batch processing
  - BERT (fast) or LLM (accurate) modes
  - Returns accepted/rejected with reasoning

#### Monitoring
- **GET /health** - Service health check
  - Database connectivity
  - Model status
  - Timestamp

#### Statistics
- **GET /stats/recent** - Recent classification results
- **GET /stats/daily** - Daily aggregated statistics
- **GET /stats/performance** - Model performance metrics

#### Export
- **POST /export/training-data** - Export data for model training
  - JSON format
  - Date range filtering
  - Answer type filtering

---

## Quick Examples

### cURL Examples

#### Simple Classification
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"sentence": "Worked on project documentation"}'
```

#### Batch Classification
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "sentences": [
      "Prepared monthly report",
      "Team meeting discussion",
      "Code review session"
    ]
  }'
```

#### Get Recent Stats
```bash
curl "http://localhost:8000/stats/recent?limit=10"
```

### Python Example

```python
import requests

# Classification
response = requests.post(
    "http://localhost:8000/predict",
    json={"sentence": "Worked on project documentation"}
)
result = response.json()
print(f"Result: {result['answer']}, Mode: {result['mode']}")

# Get statistics
stats = requests.get("http://localhost:8000/stats/daily?days=7")
print(stats.json())
```

### JavaScript Example

```javascript
const axios = require('axios');

// Classification
const classify = async (text) => {
  const response = await axios.post('http://localhost:8000/predict', {
    sentence: text
  });
  return response.data;
};

// Get daily stats
const getStats = async () => {
  const response = await axios.get('http://localhost:8000/stats/daily', {
    params: { days: 7 }
  });
  return response.data;
};
```

---

## Documentation Details

### OpenAPI Specification

**Files:**
- `openapi.json` - Machine-readable JSON format
- `openapi.yaml` - Human-readable YAML format

**Standards Compliance:**
- OpenAPI 3.0.3 specification
- Validates against OpenAPI schema
- Compatible with all major API tools

**What's Included:**
- All endpoint definitions with parameters
- Request/response schemas with validation rules
- Example requests and responses
- Error response formats
- Data type definitions
- Server configurations

**Validation:**
```bash
# Validate OpenAPI spec with Swagger CLI
npx @apidevtools/swagger-cli validate openapi.yaml
```

### Endpoint Reference (endpoints.md)

**Comprehensive guide including:**
- Detailed endpoint descriptions
- Authentication requirements (none currently)
- Request parameter specifications
- Response structure explanations
- Error handling scenarios
- Processing logic flowcharts
- Code examples in multiple languages (cURL, Python, JavaScript)
- Performance considerations
- Related endpoints cross-references
- Source file references

**Best For:**
- Understanding endpoint behavior
- Learning API usage patterns
- Finding code examples
- Debugging issues
- Performance optimization

### Authentication Guide (authentication.md)

**Covers:**
- Current security model (no authentication)
- Network-level security measures
- HTTPS/TLS configuration
- Input validation mechanisms
- Database security practices
- Rate limiting recommendations
- Data privacy considerations
- Future authentication plans (API keys, JWT, OAuth2)
- Security best practices
- Deployment security checklist

**Best For:**
- Security audits
- Production deployment planning
- Understanding access control
- Planning authentication implementation

### API Changelog (api-changelog.md)

**Tracks:**
- Version history with semantic versioning
- Feature additions and modifications
- Breaking changes (none yet)
- Deprecation notices
- Migration guides
- Planned changes for future versions
- Development timeline

**Best For:**
- Understanding API evolution
- Planning upgrades
- Checking version compatibility
- Reviewing new features

---

## Dashboard API

The Dashboard service provides additional endpoints for analytics visualization:

**Base URL (Local):** `http://localhost:8001`
**Base URL (Production):** `https://tscheckerservices.bosenet.com/dashboard`

### Dashboard Endpoints

- **GET /** - Main dashboard page (HTML)
- **GET /api/stats** - Dashboard statistics (JSON)
- **GET /api/export** - Export data as CSV/JSON
- **GET /api/config** - Frontend configuration
- **GET /health** - Dashboard health check

**Note:** Dashboard endpoints are documented separately in `dashboard/src/dashboard.py`. They are not included in the OpenAPI specification as they serve a different frontend application.

---

## Architecture

### System Components

```
┌─────────────────────────────────────────────┐
│              Client Application              │
└─────────────────┬───────────────────────────┘
                  │ HTTPS
                  │
┌─────────────────▼───────────────────────────┐
│          Inference API (Port 8000)          │
│  - POST /predict                            │
│  - GET /health                              │
│  - GET /stats/*                             │
│  - POST /export/training-data               │
└─────────────────┬───────────────────────────┘
                  │
         ┌────────┴────────┐
         │                 │
    ┌────▼────┐      ┌────▼────┐
    │  BERT   │      │   LLM   │
    │ Model   │      │ Gemini  │
    └─────────┘      └─────────┘
         │
    ┌────▼────┐
    │ SQLite  │
    │Database │
    └─────────┘
```

### Request Flow

1. **Client** sends classification request
2. **API** validates input via Pydantic
3. **Name Detection** checks for person names (spaCy)
4. **BERT** performs fast classification
5. **Entropy Check** determines if LLM needed
6. **LLM** (optional) provides deep analysis
7. **Database** logs inference with metadata
8. **Response** returns classification result

---

## Data Models

### Request Models

**Single Sentence:**
```json
{
  "sentence": "string (required, non-empty)",
  "llm": "boolean (optional, default: true)"
}
```

**Batch:**
```json
{
  "sentences": ["string", "string", ...],
  "llm": "boolean (optional, default: true)"
}
```

### Response Models

**Classification Result:**
```json
{
  "answer": "accepted | rejected",
  "reason": "string (German, empty if accepted)",
  "mode": "BERT | LLM",
  "score": "number (0-1, BERT only)"
}
```

**Batch Response:**
```json
[
  { "answer": "...", "reason": "...", "mode": "...", "score": ... },
  { "answer": "...", "reason": "...", "mode": "...", "score": ... }
]
```

---

## Common Use Cases

### Real-Time Classification

**Scenario:** Validate work activity descriptions as users type

**Endpoint:** `POST /predict`
**Approach:**
- Single sentence mode
- LLM enabled for accuracy
- Handle responses in real-time

**Example:**
```javascript
const validateActivity = async (text) => {
  if (text.length < 3) return null;

  const response = await axios.post('/predict', {
    sentence: text,
    llm: true
  });

  return {
    isValid: response.data.answer === 'accepted',
    reason: response.data.reason
  };
};
```

### Bulk Validation

**Scenario:** Validate imported timesheet data in bulk

**Endpoint:** `POST /predict` (batch mode)
**Approach:**
- Batch processing for efficiency
- Process 10-50 sentences per request
- Track batch_id for grouping

**Example:**
```python
# Process in chunks
chunk_size = 50
results = []

for i in range(0, len(activities), chunk_size):
    chunk = activities[i:i+chunk_size]
    response = requests.post('/predict', json={
        'sentences': chunk,
        'llm': True
    })
    results.extend(response.json())
```

### Analytics Dashboard

**Scenario:** Build monitoring dashboard for compliance tracking

**Endpoints:**
- `GET /stats/daily` - Trends over time
- `GET /stats/recent` - Latest classifications
- `GET /stats/performance` - Model metrics

**Example:**
```python
import pandas as pd
import plotly.express as px

# Get daily stats
stats = requests.get('/stats/daily?days=30').json()
df = pd.DataFrame(stats['daily_stats'])

# Calculate acceptance rate
df['acceptance_rate'] = df['accepted_count'] / df['total_inferences'] * 100

# Plot trend
fig = px.line(df, x='date', y='acceptance_rate',
              title='Acceptance Rate Trend')
```

### Model Retraining

**Scenario:** Export data for periodic model updates

**Endpoint:** `POST /export/training-data`
**Approach:**
- Export monthly data
- Filter by answer type if needed
- Use for BERT fine-tuning

**Example:**
```python
from datetime import datetime, timedelta

# Export last month's data
end_date = datetime.now().strftime('%Y-%m-%d')
start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

response = requests.post('/export/training-data', params={
    'start_date': start_date,
    'end_date': end_date,
    'filename': f'training_data_{end_date}.json'
})

# Load and prepare for training
with open(response.json()['filepath']) as f:
    training_data = json.load(f)
```

---

## Performance Guidelines

### Response Times

| Endpoint | Typical Response | Max Response |
|----------|------------------|--------------|
| POST /predict (BERT) | 100-150ms | 300ms |
| POST /predict (LLM) | 1000-2000ms | 5000ms |
| POST /predict (Batch) | 100ms × count | Variable |
| GET /stats/recent | 50ms | 200ms |
| GET /stats/daily | 100ms | 500ms |
| GET /health | 10ms | 50ms |

### Best Practices

1. **Batch Processing**: Use batch mode for >5 sentences
2. **LLM Control**: Disable LLM (`llm: false`) for speed when acceptable
3. **Timeouts**: Set 30s timeout for LLM mode requests
4. **Retry Logic**: Implement exponential backoff for 500 errors
5. **Caching**: Cache statistics responses for 1-5 minutes

### Rate Limits

**Current:** No enforced limits
**Recommended:**
- `/predict`: 10 requests/second per client
- `/stats/*`: 5 requests/second per client
- `/export/*`: 1 request/minute per client

---

## Error Handling

### Standard Error Format

```json
{
  "detail": "Error message description"
}
```

### Common Error Codes

| Code | Meaning | Common Causes | Solution |
|------|---------|---------------|----------|
| 400 | Bad Request | Empty sentence, invalid JSON | Validate input before sending |
| 500 | Internal Error | Model failure, DB error | Check logs, retry with backoff |

### Error Handling Example

```python
import time

def safe_classify(text, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.post('/predict',
                                    json={'sentence': text},
                                    timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            if attempt == max_retries - 1:
                raise
            time.sleep(2 ** attempt)  # Exponential backoff
        except requests.exceptions.HTTPError as e:
            if e.response.status_code >= 500:
                time.sleep(2 ** attempt)
            else:
                raise
```

---

## Support and Resources

### Documentation Resources

- **This README**: Overview and quick start
- **[endpoints.md](./endpoints.md)**: Detailed endpoint documentation
- **[authentication.md](./authentication.md)**: Security and access control
- **[api-changelog.md](./api-changelog.md)**: Version history and changes
- **OpenAPI Specs**: Machine-readable API definitions

### Interactive Tools

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Dashboard**: http://localhost:8001 (local) or https://tscheckerservices.bosenet.com/dashboard (production)

### Contact

**For API Questions:**
- Email: velazquez.jfp@gmail.com or javier.bosenet@hotmail.com
- Check interactive documentation first

**For Security Issues:**
- Email: velazquez.jfp@gmail.com (private disclosure)
- Include reproduction steps
- Allow time for patching

### Project Resources

- **Main README**: `../../README.md` - Project setup and overview
- **Deployment Guide**: `../../DEPLOYMENT.md` - Production deployment
- **Database Schema**: `../../db_schema.sql` - Database structure
- **Code Graph**: `../code-graph/code-graph.json` - Codebase structure

---

## Maintenance

### Updating Documentation

This documentation is automatically tracked via `.last-sync.json`. When API code changes:

1. Update source code (e.g., `main.py`)
2. Commit changes
3. Documentation agent will detect changes and prompt for updates
4. Review and approve documentation updates
5. Updated docs are committed with new sync timestamp

### Documentation Standards

- **OpenAPI Specs**: Must validate against OpenAPI 3.0.3 schema
- **Markdown Files**: Use clear headings, code blocks, and tables
- **Examples**: Provide working examples in cURL, Python, and JavaScript
- **Code References**: Include source file locations (e.g., `main.py:50-119`)

### Validation

**Validate OpenAPI Specification:**
```bash
# Using Swagger CLI
npx @apidevtools/swagger-cli validate openapi.yaml

# Using OpenAPI Generator
docker run --rm -v ${PWD}:/local openapitools/openapi-generator-cli validate \
  -i /local/openapi.yaml
```

**Test Documentation Examples:**
```bash
# Ensure API is running
curl http://localhost:8000/health

# Test examples from endpoints.md
./test_api_examples.sh  # If available
```

---

## Version Information

**API Version:** 1.0.0
**Documentation Generated:** 2025-10-01
**Last Updated:** 2025-10-01
**Next Review:** 2025-12-01

---

**Generated by**: Bone API Documenter Agent
**Tracked Files**: See `.last-sync.json` for full list of tracked API files

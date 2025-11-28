# AI Timesheet Compliance Checker

A FastAPI-based inference service that analyzes work activity descriptions for compliance using a hybrid BERT + LLM approach. The system classifies activities as "accepted" or "rejected" based on predefined rules and can process both single descriptions and batches.

## Overview

This service uses a two-tier analysis system:
- **Fast Mode (BERT)**: Primary classifier for confident decisions
- **Slow Mode (LLM)**: Secondary analysis when BERT is uncertain

The system can detect names, analyze activity types, and provide detailed rejection reasons in German.

## Features

### 🚀 Dual Processing Modes
- **Single Request**: Process individual activity descriptions
- **Batch Processing**: Handle multiple descriptions simultaneously

### 🧠 Intelligent Classification
- **BERT Classifier**: Fast, efficient primary analysis
- **LLM Integration**: Deep analysis for uncertain cases using Google Gemini
- **Configurable Processing**: Control when to use slow vs fast mechanisms

### 📊 Comprehensive Responses
- **Classification**: Accepted/Rejected with confidence scores
- **Reasoning**: Detailed explanations in German
- **Metadata**: Processing mode (BERT/LLM) and confidence scores
- **Name Detection**: Automatic rejection of descriptions containing person names

## API Endpoints

### POST `/predict`

Accepts both single and batch requests with flexible LLM control.

#### Single Request
```json
{
  "sentence": "Software development and testing"
}
```

#### Batch Request  
```json
{
  "sentences": [
    "Software development task",
    "Administrative meeting",
    "Code review session"
  ],
  "llm": false
}
```

#### Response Format

**BERT Mode Response:**
```json
{
  "answer": "accepted",
  "reason": "",
  "mode": "BERT",
  "score": 0.95
}
```

**LLM Mode Response:**
```json
{
  "answer": "rejected", 
  "reason": "Administrative activity not related to technical work",
  "mode": "LLM"
}
```

**Batch Response:**
```json
[
  {"answer": "accepted", "reason": "", "mode": "BERT", "score": 0.95},
  {"answer": "rejected", "reason": "...", "mode": "LLM"}
]
```

## Configuration Parameters

- `llm` (boolean): Controls whether to use LLM for uncertain cases
  - `true` (default): Allows LLM when BERT is uncertain
  - `false`: Forces BERT-only processing, adds uncertainty note if needed

## 🚀 Quick Start

### **Automated Deployment (Recommended)**

The easiest way to deploy this service is using the automated deployment script with separate compose files:

```bash
# Local Development
./deploy.sh                    # Uses docker-compose.dev.yml
./deploy.sh -l                 # Start with logs
./deploy.sh --env local -b     # Force rebuild in development

# Production Deployment  
./deploy.sh -e production -b   # Uses docker-compose.prod.yml with rebuild
./deploy.sh -e production      # Production without rebuild

# Stop Services (any environment)
./deploy.sh -d                 # Stops current environment services
./deploy.sh -e production -d   # Explicitly stop production services
```

### **Docker Compose Files Structure**

This project uses **separate compose files** for clean environment separation:

| File | Purpose | Usage |
|------|---------|-------|
| `docker-compose.yml` | **Base template** (reference only) | Not used directly |
| `docker-compose.dev.yml` | **Local development** | `./deploy.sh` or `./deploy.sh --env local` |
| `docker-compose.prod.yml` | **Production deployment** | `./deploy.sh --env production` |

**Benefits:**
- ✅ **No file contamination** - Each environment has isolated configuration
- ✅ **No file mutations** - Deploy script no longer modifies files with `sed`
- ✅ **Clean separation** - Clear distinction between dev/prod settings
- ✅ **Predictable deployments** - Consistent configurations every time

---

## 🌐 Environment Configuration

This application supports two deployment environments with automatic configuration switching:

### **Local Development Environment**

| Component | Port | Access URL | Configuration |
|-----------|------|------------|---------------|
| **Inference API** | 8000 | http://localhost:8000 | Direct port access |
| **Dashboard** | 8001 | http://localhost:8001 | Direct port access |

**Environment Variables (Development):**
```yaml
FLASK_APP_PREFIX: /dashboard      # Routing prefix 
FLASK_ENV: development           # Debug mode enabled
GUNICORN_WORKERS: 2             # Light worker load
```

### **Production Environment**

---

## 📋 Manual Configuration

### **Environment Variable Reference**

| Variable | Local Value | Production Value | Purpose |
|----------|-------------|------------------|---------|
| `FLASK_APP_PREFIX` | `/dashboard` | `/dashboard` | URL routing prefix for NGINX |
| `FLASK_ENV` | `development` | `production` | Flask environment mode |
| `GUNICORN_WORKERS` | `2` | `8` | Number of worker processes |
| `DATABASE_PATH` | `./shared/data/inference_results.db` | `/app/shared/data/inference_results.db` | Database location |
| `GOOGLE_API_KEY` | `your-key` | `your-key` | Google Gemini API key |

### **Port Mapping & Subdomain Configuration**

#### **Local Development Ports:**
```
http://localhost:8000          # Main API
http://localhost:8001          # Dashboard  
http://localhost:8000/health   # API Health Check
http://localhost:8001/health   # Dashboard Health Check
```

#### **Production URLs (via NGINX):**
```
https://[your-domain.com]                  # Main API
https://[your-domain.com]/dashboard        # Dashboard
https://[your-domain.com]/health           # API Health  
https://[your-domain.com]/dashboard/health # Dashboard Health
```

---

## 🔧 Manual Installation & Setup

### Prerequisites
- Python 3.8+
- Docker & Docker Compose
- Git

### 🤖 **Automatic Dependency Download**

**NEW**: Model dependencies are now **automatically downloaded** during Docker build! 

The following large model files (~680MB total) are automatically downloaded from Google Drive:

- `bert_classifier/` - BERT model files (~680MB)
  - `config.json`, `model.safetensors`, `special_tokens_map.json`, `tokenizer_config.json`, `vocab.txt`

- `tokenizer/` - Tokenizer files (~1MB)
  - `special_tokens_map.json`, `tokenizer_config.json`, `vocab.txt`

- `json_files/` - Classification rule files (~20KB)
  - `case_rejection_english.json`, `case_rejection_german.json`

**Manual Download** (if needed):
```bash
./download_dependencies.sh          # Download all dependencies
./download_dependencies.sh --force  # Force re-download
```



### Manual Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-timesheet/inference/docker_files_api_2
   ```

2. **Download model dependencies** (automatic in Docker, manual if needed)
   ```bash
   ./download_dependencies.sh  # Downloads bert_classifier/, tokenizer/, json_files/
   ```

3. **Set environment variables**
   ```bash
   export GOOGLE_API_KEY="your-gemini-api-key"
   ```

4. **Choose deployment method:**

   **Option A: Automated Deployment (Recommended)**
   ```bash
   ./deploy.sh                     # Local development
   ./deploy.sh -e production       # Production
   ```

   **Option B: Manual Docker Commands**
   ```bash
   # Local development
   docker-compose -f docker-compose.dev.yml up -d

   # Production deployment  
   docker-compose -f docker-compose.prod.yml up -d
   ```

   **Option C: Direct Python Execution**
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_lg de_core_news_lg
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

---

## 📊 Service Architecture

### **Local Development Setup**
```
┌─────────────────────┐    ┌─────────────────────┐
│   Inference API     │    │     Dashboard       │
│   localhost:8000    │    │   localhost:8001    │
│                     │    │                     │
│ • Direct access     │    │ • Direct access     │  
│ • Debug enabled     │    │ • Debug enabled     │
│ • 2 workers         │    │ • Flask dev server  │
└─────────────────────┘    └─────────────────────┘
```

### **Production Setup**
```
┌─────────────────────────────────────────────┐
│                  NGINX                      │
│        [your-domain.com]       │  
│              (SSL Termination)             │
└─────────────────┬───────────────────────────┘
                  │
         ┌────────┴────────┐
         │                 │
┌────────▼──────┐  ┌───────▼────────┐
│ Inference API │  │   Dashboard    │
│ localhost:8000│  │ localhost:8001 │
│               │  │                │
│ • Gunicorn    │  │ • Gunicorn     │
└───────────────┘  └────────────────┘
```

## Dependencies

- **FastAPI**: Web framework
- **PyTorch + Transformers**: BERT model inference
- **spaCy**: Named entity recognition
- **Google Generative AI**: LLM integration (Gemini)
- **NLTK**: Text preprocessing
- **langdetect**: Language detection

## Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Request   │ -> │ Name Detection│ -> │    BERT     │
└─────────────┘    └──────────────┘    └─────────────┘
                                              │
                                         Uncertain?
                                              │
                                      ┌─────────────┐
                                      │     LLM     │
                                      │  (Gemini)   │
                                      └─────────────┘
```

## API Documentation

Interactive API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI spec: `swagger.yaml`

## Testing

### Automated Test Suite

This project includes a comprehensive automated test suite for the Inference API. The test suite covers:

- **API Endpoint Testing**: All inference endpoints (`/predict`, `/health`, `/stats/*`, `/export/*`)
- **Data Validation**: Input validation and response structure verification  
- **Performance Testing**: Response time and concurrent request handling
- **Edge Case Testing**: Error handling, special characters, multilingual support
- **Report Generation**: HTML, JSON, and coverage reports

### Prerequisites for Testing

1. **API Server Running**: Ensure the API is running on the configured endpoint
2. **Environment Variables**: Configure test endpoints in `.env` file
3. **Test Dependencies**: Install pytest and testing libraries

### Required Environment Variables for Testing

Add these variables to your `.env` file:

```bash
# Test Environment Configuration
TEST_API_BASE_URL = "http://localhost:8000"
```

**For Different Environments:**
```bash
# Development
TEST_API_BASE_URL = "http://localhost:8000"

# Staging  
TEST_API_BASE_URL = "http://staging.example.com:8000"

# Production
TEST_API_BASE_URL = "https://api.production.com"
```

### Running Tests

**Quick Start (Recommended)**:
```bash
# Run complete test suite with automated setup
python tests/run_tests.py
```

**Manual Test Execution**:
```bash
# Install test dependencies
pip install -r tests/requirements.txt

# Run all tests
pytest tests/ #not recommended, or exclude the local_test_no_docker folder, there are some initial testing. 

# Run specific test categories
python tests/run_tests.py --suite api          # API tests only
python tests/run_tests.py --suite performance  # Performance tests only
python tests/run_tests.py --suite edge         # Edge case tests only

# Generate detailed reports
pytest tests/ --html=tests_results/report.html --json-report
```

### Test Reports

Tests generate comprehensive reports in the `tests_results/` directory:

- **HTML Report**: Interactive web-based test results (`tests_results/report.html`)
- **JSON Report**: Machine-readable results (`tests_results/report.json`) 
- **Coverage Report**: Code coverage analysis (`tests_results/coverage_html/index.html`)
- **Test Summary**: High-level metrics (`tests_results/test_summary.json`)

### Test Structure

```
tests/
├── README.md              # Detailed testing documentation
├── requirements.txt       # Test dependencies
├── pytest.ini           # Test configuration
├── conftest.py           # Test fixtures
├── run_tests.py          # Main test runner
├── test_inference_api.py # Comprehensive API tests
└── test_utils.py         # Test utilities and helpers
```

For detailed testing documentation, see [`tests/README.md`](tests/README.md).

---

## 📚 Additional Documentation

### **Complete Deployment Guide**
For comprehensive deployment instructions, troubleshooting, and production configuration details, see:

**[📋 DEPLOYMENT.md](DEPLOYMENT.md)** - Complete production deployment guide including:
- Detailed environment configuration  
- NGINX configuration examples
- Resource monitoring and troubleshooting
- Performance tuning guidelines
- Security considerations
- Emergency procedures

### **Key Configuration Files**
- `docker-compose.yml` - Base template (reference only, not used directly)
- `docker-compose.dev.yml` - Local development configuration
- `docker-compose.prod.yml` - Production configuration with resource limits  
- `dashboard/gunicorn.conf.py` - Production Gunicorn settings
- `deploy.sh` - Automated deployment script with separate compose files
- `DEPLOYMENT.md` - Complete deployment and operations guide

### **Quick Reference**

| Task | Command | Documentation |
|------|---------|---------------|
| **Local Development** | `./deploy.sh` | This README |
| **Production Deploy** | `./deploy.sh -e production -b` | [DEPLOYMENT.md](DEPLOYMENT.md) |
| **Stop Services** | `./deploy.sh -d` | [DEPLOYMENT.md](DEPLOYMENT.md) |
| **View Logs** | `./deploy.sh -l` | [DEPLOYMENT.md](DEPLOYMENT.md) |
| **Run Tests** | `python tests/run_tests.py` | [tests/README.md](tests/README.md) |
| **Troubleshooting** | - | [DEPLOYMENT.md](DEPLOYMENT.md#troubleshooting) |

---

## License

[Add your license information here]

## Support

For questions or issues:
1. **Deployment Issues**: See [DEPLOYMENT.md](DEPLOYMENT.md#troubleshooting)
2. **Testing Issues**: See [tests/README.md](tests/README.md)  
3. **API Questions**: Check interactive docs at `/docs` endpoint
4. **Other Issues**: Contact the development team
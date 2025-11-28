# AI Timesheet Inference System - Knowledge Graph Analysis

## Executive Summary
This codebase implements an AI-powered timesheet activity compliance checker that classifies work descriptions as "accepted" or "rejected" based on German business rules. The system uses a hybrid approach combining BERT for fast classification and Google's Gemini LLM for uncertain cases.

## System Architecture Overview

### Core Components

#### 1. **Inference API Layer** (`main.py`)
- FastAPI-based REST API service
- Primary endpoint: `/predict` - Classifies activities
- Supports both single and batch processing
- Implements intelligent routing between BERT and LLM based on entropy scores
- Comprehensive logging of all inference results

#### 2. **Machine Learning Models**
- **BERT Classifier**: Pre-trained model for binary classification (accepted/rejected)
- **Gemini 2.0 Flash**: Google's LLM for handling uncertain cases
- **SpaCy Models**: NER for detecting person names (automatic rejection trigger)

#### 3. **Database Layer** (`db_manager.py`)
- SQLite-based persistence layer
- Stores all inference results with metadata
- Provides analytics views and export capabilities
- Supports batch processing with transaction management

#### 4. **Analytics Dashboard** (`dashboard.py`)
- Flask-based web interface
- Real-time statistics and visualizations
- AI-powered insights generation
- Data export functionality

## Key Relationships and Data Flows

### Primary Classification Flow
1. Request arrives at `/predict` endpoint
2. Text preprocessing and language detection
3. BERT model generates initial classification
4. Entropy calculation determines uncertainty
5. If uncertain AND LLM enabled → Route to Gemini
6. Result logging to database
7. Response with classification and reasoning

### Database Integration Points
- **InferenceDB Class**: Central database handler (11 connections)
- **SQLite Database**: Shared persistent storage (7 connections)
- All API endpoints query or write to the database
- Dashboard reads from same database for analytics

### LLM Integration Architecture
- **prompt_expert.py**: Manages Gemini API calls
- Comprehensive prompt engineering with German/English examples
- Fallback handling for API failures
- Structured JSON response parsing

## Infrastructure and Deployment

### Docker Services
1. **inference-api**: Main API container (port 8000)
2. **dashboard**: Analytics dashboard (port 8001)
3. Shared volume mounting for database persistence
4. Health checks on both services
5. Network isolation with `inference-network`

## Key Statistics from Knowledge Graph

### Entity Distribution
- **Total Entities**: 33
- **Total Relations**: 51
- **Most Connected Component**: `main.py` (13 connections)
- **Central Database Hub**: `InferenceDB Class` (11 connections)

### Component Categories
- API Endpoints: 6
- Core Modules: 7
- Database Components: 3
- ML/NLP Models: 3
- Infrastructure: 2
- Testing: 1

## Critical Integration Points

### High-Impact Components (Most Connected)
1. **main.py** - Central orchestrator
2. **InferenceDB Class** - Data persistence hub
3. **SQLite Database** - Shared data store
4. **/predict Endpoint** - Main business logic
5. **inference-api Service** - Container runtime

### External Dependencies
- Google Gemini API (LLM processing)
- SpaCy language models (NER)
- BERT transformer models
- Docker runtime environment

## Business Logic Insights

### Rejection Triggers
1. Person names detected in text
2. Administrative/non-technical activities
3. Specific German keywords (loaded from JSON configs)
4. Uncertainty when LLM is disabled
5. Template-related activities

### Acceptance Criteria
- Technical/IT-related work
- Software development activities
- Workshop facilitation
- Technical presentations
- Interface development

## System Capabilities

### Performance Features
- Batch processing for bulk classification
- Entropy-based intelligent routing
- Result caching in AI insights
- Database indexing for fast queries
- Docker health monitoring

### Analytics and Monitoring
- Real-time classification statistics
- Daily aggregation views
- Model performance metrics
- AI-generated pattern analysis
- Export capabilities for retraining

## Recommendations for Development

### For Understanding the Codebase
1. Start with `main.py` - it's the central hub
2. Follow the `/predict` endpoint flow
3. Understand the BERT vs LLM routing logic
4. Review database schema in `db_schema.sql`
5. Check Docker configuration for deployment

### Key Files for Modifications
- **Business Rules**: `prompt_expert.py`, `case_rejection_*.json`
- **API Endpoints**: `main.py`
- **Database Schema**: `db_manager.py`, `db_schema.sql`
- **Dashboard**: `dashboard.py`, `ai_insights.py`
- **Deployment**: `docker-compose.*.yml`

### Testing Entry Points
- `tests/test_inference_api.py` - API functionality
- `tests/test_database.py` - Data persistence
- `tests/conftest.py` - Test configuration

## Summary
This is a production-ready AI inference system with:
- Robust error handling and fallback mechanisms
- Comprehensive logging and analytics
- Scalable Docker-based deployment
- Intelligent model selection based on confidence
- Bilingual support (English/German)
- Complete test coverage

The architecture follows best practices with clear separation of concerns, making it maintainable and extensible for future enhancements.

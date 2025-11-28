# Authentication and Security

Documentation for authentication, security requirements, and API access patterns for the AI Timesheet Compliance Checker API.

---

## Table of Contents

- [Overview](#overview)
- [Current Authentication Status](#current-authentication-status)
- [API Access](#api-access)
- [Security Considerations](#security-considerations)
- [Network Security](#network-security)
- [Rate Limiting](#rate-limiting)
- [Data Privacy](#data-privacy)
- [Future Authentication Plans](#future-authentication-plans)
- [Best Practices](#best-practices)

---

## Overview

The AI Timesheet Compliance Checker API currently operates as an **internal service** without authentication requirements. This document outlines the current security model, network access patterns, and recommendations for production deployments.

---

## Current Authentication Status

### No Authentication Required

**Current State:** All API endpoints are publicly accessible without authentication.

**Rationale:**
- Designed as an internal microservice within a trusted network
- Deployed behind NGINX reverse proxy with network-level security
- Access controlled through firewall rules and network segmentation
- Focus on processing speed without authentication overhead

### Endpoints Without Authentication

All endpoints are currently open:

| Endpoint | Method | Authentication |
|----------|--------|----------------|
| `/predict` | POST | None |
| `/health` | GET | None |
| `/stats/recent` | GET | None |
| `/stats/daily` | GET | None |
| `/stats/performance` | GET | None |
| `/export/training-data` | POST | None |

---

## API Access

### Local Development Access

**Base URL:** `http://localhost:8000`

```bash
# Direct access - no authentication needed
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"sentence": "Test activity"}'
```

**Access Control:**
- Bound to localhost by default in development
- Accessible only from the host machine
- Docker network isolation for container-to-container communication

### Production Access (India Server 1.0)

**Base URL:** `https://tscheckerservices.bosenet.com`

**Network Architecture:**
```
Internet → NGINX (SSL/TLS) → Internal Network → API Container
          (Port 443)         (Firewall)        (Port 8000)
```

**Security Layers:**

1. **SSL/TLS Termination**
   - Let's Encrypt certificates
   - HTTPS-only access enforced
   - TLS 1.2+ required

2. **NGINX Reverse Proxy**
   - Acts as security gateway
   - Request filtering and validation
   - Rate limiting capabilities
   - Access logging

3. **Firewall Rules**
   - Port 8000 not exposed externally
   - Only NGINX can reach API container
   - Outbound connections limited

4. **Network Segmentation**
   - API in isolated Docker network
   - Database volume restricted access
   - Inter-service communication only

---

## Security Considerations

### Current Security Measures

#### 1. Network-Level Security

**Docker Network Isolation:**
```yaml
networks:
  inference-network:
    driver: bridge
    internal: false  # Can reach external services (Google Gemini)
```

- Services communicate via internal Docker network
- No direct external access to API port
- NGINX as sole entry point

**Firewall Configuration:**
```bash
# Only HTTPS port exposed
iptables -A INPUT -p tcp --dport 443 -j ACCEPT
iptables -A INPUT -p tcp --dport 8000 -j DROP  # API port blocked
```

#### 2. Input Validation

**Request Validation:**
```python
# Implemented via Pydantic models
class Sentence(BaseModel):
    sentence: str
    llm: bool = True

    @validator('sentence')
    def sentence_must_not_be_empty(cls, v):
        if not v or v.strip() == '':
            raise ValueError('Sentence cannot be empty or null')
        return v
```

**Protection Against:**
- Empty or null inputs
- Malformed JSON
- Invalid data types
- SQL injection (parameterized queries used)

#### 3. HTTPS/TLS Encryption

**Production Configuration:**
- All traffic encrypted with TLS 1.2+
- Certificate auto-renewal via Let's Encrypt
- HSTS headers for forced HTTPS
- Secure cipher suites only

**NGINX SSL Configuration:**
```nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers HIGH:!aNULL:!MD5;
ssl_prefer_server_ciphers on;
```

#### 4. Database Security

**SQLite Security:**
- Database file permissions: `0600` (owner read/write only)
- Located in Docker volume with restricted access
- No remote database connections possible
- Automatic backups to secure location

**SQL Injection Prevention:**
```python
# All queries use parameterized statements
cursor = conn.execute('''
    SELECT * FROM inference_results
    WHERE timestamp >= ? AND answer = ?
''', (start_date, answer_filter))
```

### Known Limitations

#### 1. No Authentication

**Risk:** Anyone with network access can use the API
**Mitigation:** Network-level access control, firewall rules
**Impact:** Low (internal service, trusted network)

#### 2. No Rate Limiting

**Risk:** Potential DoS through excessive requests
**Mitigation:** NGINX can implement rate limiting
**Impact:** Medium (could affect availability)

#### 3. No Request Signing

**Risk:** Unable to verify request origin or integrity
**Mitigation:** HTTPS provides transport security
**Impact:** Low (internal service)

#### 4. No Audit Logging

**Risk:** Limited request tracking for security analysis
**Mitigation:** NGINX access logs, application logs
**Impact:** Medium (harder to detect abuse)

---

## Network Security

### Production Network Diagram

```
┌─────────────────────────────────────────────┐
│                Internet                      │
└─────────────────┬───────────────────────────┘
                  │ HTTPS (443)
                  │
┌─────────────────▼───────────────────────────┐
│              NGINX Reverse Proxy            │
│  - SSL/TLS Termination                      │
│  - Request Filtering                        │
│  - Rate Limiting (optional)                 │
└─────────────────┬───────────────────────────┘
                  │ HTTP (Internal)
                  │
┌─────────────────▼───────────────────────────┐
│          Docker Network (Isolated)          │
│  ┌──────────────────┐  ┌─────────────────┐ │
│  │  Inference API   │  │   Dashboard     │ │
│  │  Port: 8000      │  │   Port: 8001    │ │
│  └────────┬─────────┘  └────────┬────────┘ │
│           │                     │          │
│           └──────┬──────────────┘          │
│                  │                         │
│         ┌────────▼────────┐                │
│         │  Shared Volume  │                │
│         │  (Database)     │                │
│         └─────────────────┘                │
└─────────────────────────────────────────────┘
```

### Access Patterns

#### Internal Service Communication

```yaml
# Docker Compose networking
services:
  inference-api:
    networks:
      - inference-network
    expose:
      - "8000"  # Not published to host

  dashboard:
    networks:
      - inference-network
    depends_on:
      - inference-api
```

#### External API Access

```nginx
# NGINX configuration
location / {
    proxy_pass http://localhost:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

---

## Rate Limiting

### Current Status

**Not Implemented** - No built-in rate limiting in the API.

### NGINX-Based Rate Limiting (Recommended)

**Configuration Example:**

```nginx
# Define rate limit zone
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

# Apply to API endpoints
location /predict {
    limit_req zone=api_limit burst=20 nodelay;
    proxy_pass http://localhost:8000;
}

# More lenient for monitoring endpoints
location /health {
    limit_req zone=api_limit burst=50 nodelay;
    proxy_pass http://localhost:8000;
}
```

**Recommended Limits:**

| Endpoint | Rate Limit | Burst | Notes |
|----------|------------|-------|-------|
| `/predict` | 10 req/s | 20 | Primary processing endpoint |
| `/stats/*` | 5 req/s | 10 | Analytics endpoints |
| `/export/*` | 1 req/min | 2 | Resource-intensive operations |
| `/health` | 50 req/s | 100 | Health checks |

### Application-Level Rate Limiting (Future)

**FastAPI Middleware Example:**

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/predict")
@limiter.limit("10/minute")
async def predict(request: Request, data: Union[Sentence, BatchSentences]):
    # ... existing code
```

---

## Data Privacy

### Data Collection

**Collected Data:**
- Work activity descriptions (user input)
- Classification results
- Processing metadata (timestamps, mode, scores)
- Language detection results
- Name detection results (for compliance)

**NOT Collected:**
- User authentication credentials (none exist)
- IP addresses (logged in NGINX, not in application)
- Session data
- Personal identifiable information (intentionally rejected by classifier)

### Data Storage

**Location:** SQLite database in Docker volume
**Path:** `/app/shared/data/inference_results.db`
**Permissions:** `0600` (owner only)

**Data Retention:**
```python
# Cleanup old records (manual trigger)
db.cleanup_old_records(days_to_keep=365)
```

### Data Access

**Who Can Access:**
- API service (read/write)
- Dashboard service (read-only)
- System administrators (file system access)

**Access Controls:**
- File system permissions
- Docker volume restrictions
- Network segmentation

### GDPR Considerations

**Right to Access:** Export endpoints provide data access
**Right to Deletion:** Manual deletion via database tools
**Data Minimization:** Only essential data collected
**Purpose Limitation:** Data used only for classification and analytics

**Recommendation:** If processing EU citizen data, implement:
- User consent mechanism
- Data subject request handling
- Automated deletion workflows
- Privacy policy documentation

---

## Future Authentication Plans

### Proposed Authentication Schemes

#### 1. API Key Authentication (Recommended for Phase 1)

**Implementation:**
```python
from fastapi import Header, HTTPException

async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key not in valid_api_keys:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key

@app.post("/predict", dependencies=[Depends(verify_api_key)])
async def predict(data: Union[Sentence, BatchSentences]):
    # ... existing code
```

**Usage:**
```bash
curl -X POST "https://tscheckerservices.bosenet.com/predict" \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{"sentence": "Test activity"}'
```

**Benefits:**
- Simple to implement
- Low overhead
- Easy to rotate keys
- Per-client tracking

**Limitations:**
- Key management required
- No user-level granularity
- Requires secure key distribution

#### 2. JWT Bearer Token (Recommended for Phase 2)

**Implementation:**
```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=["HS256"]
        )
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

**Usage:**
```bash
# First, obtain token from auth service
TOKEN=$(curl -X POST "https://auth.bosenet.com/token" \
  -d "username=user&password=pass" | jq -r .access_token)

# Use token for API requests
curl -X POST "https://tscheckerservices.bosenet.com/predict" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"sentence": "Test activity"}'
```

**Benefits:**
- Stateless authentication
- Short-lived tokens
- User-level granularity
- Standard protocol

**Limitations:**
- Requires auth service
- Token management complexity
- Clock synchronization needed

#### 3. OAuth 2.0 (Enterprise Solution)

**For future enterprise deployments:**
- Integration with corporate SSO
- Fine-grained permission scopes
- Delegated access patterns
- Industry-standard protocol

**Example Scopes:**
- `inference:read` - View inference results
- `inference:write` - Perform classifications
- `stats:read` - Access statistics
- `export:write` - Export training data

---

## Best Practices

### For Developers

1. **Always Use HTTPS in Production**
   ```python
   # Redirect HTTP to HTTPS
   if not request.url.scheme == "https":
       return RedirectResponse(url=request.url.replace(scheme="https"))
   ```

2. **Validate All Inputs**
   ```python
   # Use Pydantic models for automatic validation
   class Sentence(BaseModel):
       sentence: str = Field(..., min_length=1, max_length=1000)
       llm: bool = True
   ```

3. **Sanitize Error Messages**
   ```python
   # Don't expose internal details
   try:
       result = process_sentence(data)
   except Exception as e:
       logger.error(f"Processing error: {str(e)}")
       raise HTTPException(status_code=500, detail="Processing failed")
   ```

4. **Log Security Events**
   ```python
   logging.info(f"Request from {request.client.host} - {request.url.path}")
   ```

### For Operators

1. **Keep Services Updated**
   - Regular Docker image updates
   - Security patches for dependencies
   - NGINX and OS updates

2. **Monitor Access Patterns**
   ```bash
   # Review NGINX access logs
   tail -f /var/log/nginx/access.log | grep POST

   # Check for unusual patterns
   awk '{print $1}' access.log | sort | uniq -c | sort -nr
   ```

3. **Implement Backups**
   ```bash
   # Backup database regularly
   docker exec inference-api cp /app/shared/data/inference_results.db \
     /app/shared/backups/inference_$(date +%Y%m%d).db
   ```

4. **Use Secrets Management**
   ```yaml
   # Docker secrets for sensitive data
   secrets:
     google_api_key:
       external: true

   services:
     inference-api:
       secrets:
         - google_api_key
   ```

### For API Consumers

1. **Store API URLs Securely**
   ```python
   # Use environment variables
   API_URL = os.getenv('INFERENCE_API_URL', 'http://localhost:8000')
   ```

2. **Handle Errors Gracefully**
   ```python
   try:
       response = requests.post(f"{API_URL}/predict", json=data, timeout=30)
       response.raise_for_status()
   except requests.exceptions.RequestException as e:
       logger.error(f"API request failed: {e}")
       # Implement retry logic or fallback
   ```

3. **Respect Rate Limits**
   ```python
   import time

   # Implement exponential backoff
   for attempt in range(3):
       try:
           response = requests.post(url, json=data)
           break
       except requests.exceptions.HTTPError as e:
           if e.response.status_code == 429:  # Rate limited
               time.sleep(2 ** attempt)
           else:
               raise
   ```

4. **Validate Responses**
   ```python
   # Check response structure
   result = response.json()
   assert 'answer' in result
   assert result['answer'] in ['accepted', 'rejected']
   ```

---

## Security Checklist

### Pre-Production

- [ ] HTTPS configured with valid certificate
- [ ] NGINX reverse proxy configured
- [ ] Firewall rules implemented
- [ ] Docker network isolation verified
- [ ] Database file permissions set to 0600
- [ ] Secrets stored in environment variables
- [ ] Logging configured and tested
- [ ] Backup strategy implemented
- [ ] Monitoring alerts configured

### Production

- [ ] SSL/TLS certificates auto-renewing
- [ ] Rate limiting implemented (NGINX or application)
- [ ] Access logs reviewed regularly
- [ ] Security updates applied monthly
- [ ] Backup verification performed weekly
- [ ] Incident response plan documented
- [ ] Security audit conducted annually

### Future Enhancements

- [ ] API key authentication implemented
- [ ] JWT token support added
- [ ] Request signing for integrity
- [ ] Audit logging enhanced
- [ ] RBAC (Role-Based Access Control)
- [ ] IP whitelisting option
- [ ] DDoS protection
- [ ] WAF (Web Application Firewall) integration

---

## Contact and Support

For security concerns or questions:

**Email:** velazquez.jfp@gmail.com or javier.bosenet@hotmail.com

**For Security Issues:**
- Do not disclose vulnerabilities publicly
- Contact the development team directly
- Provide detailed reproduction steps
- Allow time for patching before disclosure

**For General API Questions:**
- See [endpoints.md](./endpoints.md) for API documentation
- Check [api-changelog.md](./api-changelog.md) for recent changes
- Review interactive docs at `/docs` endpoint

# AI Timesheet - Production Deployment Guide

## 🚀 Quick Start

### Local Development
```bash
./deploy.sh                    # Uses docker-compose.dev.yml
./deploy.sh -l                 # Start local with logs
./deploy.sh -b                 # Rebuild images
```

### Production Deployment
```bash
./deploy.sh -e production      # Uses docker-compose.prod.yml
./deploy.sh -e production -b   # Deploy with rebuild
./deploy.sh -e production -l   # Deploy and show logs
```

### Stop Services
```bash
./deploy.sh -d                 # Stop current environment services
./deploy.sh -e production -d   # Stop production services explicitly
```

## 🗂️ Docker Compose Architecture

This deployment now uses **separate compose files** for clean environment separation:

### **File Structure**
```
├── docker-compose.yml         # Base template (reference only)
├── docker-compose.dev.yml     # Local development configuration  
├── docker-compose.prod.yml    # Production configuration
└── deploy.sh                  # Automated deployment script
```

### **Key Improvements**
- ✅ **No file contamination** - Each environment maintains isolated settings
- ✅ **No sed mutations** - Deploy script no longer modifies files in-place  
- ✅ **Predictable deployments** - Consistent configurations every deployment
- ✅ **Environment isolation** - Dev and prod configurations cannot interfere
- ✅ **Production health checks** - Correct routing paths (`/dashboard/health`)

---

## 🌐 Environment Configuration

### **Local Development Environment**

| Component | Port | URL | Configuration |
|-----------|------|-----|---------------|
| **Inference API** | 8000 | http://localhost:8000 | Direct access |
| **Dashboard** | 8001 | http://localhost:8001 | Direct access |

**Local Environment Variables:**
```yaml
- FLASK_APP_PREFIX=/dashboard     # Prefix for routing
- FLASK_ENV=development          # Development mode (debug enabled)
- GUNICORN_WORKERS=2            # Light worker load for development
```

**Local Development URLs:**
- API Health: http://localhost:8000/health
- Dashboard: http://localhost:8001
- Dashboard API: http://localhost:8001/api/stats
- Dashboard Export: http://localhost:8001/api/export

---

### **Production Environment**

---

## ⚙️ Production Optimization

### **Gunicorn Configuration**
- **Workers**: 8
- **Worker Class**: sync
- **Timeout**: 120 seconds  
- **Max Requests**: 1000
- **Preload App**: Enabled for memory efficiency

---

## 🔧 Manual Configuration

### **Switching Environments Manually**

#### For Local Development:
```bash
# Edit docker-compose.yml
- FLASK_APP_PREFIX=/dashboard
- FLASK_ENV=development
- GUNICORN_WORKERS=2

# Start services
docker-compose up -d
```

#### For Production:
```bash
# Edit docker-compose.yml  
- FLASK_APP_PREFIX=/dashboard
- FLASK_ENV=production
- GUNICORN_WORKERS=8

# Use production override
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

---

## 🐳 Docker Commands Reference

### **Local Development**
```bash
# Standard deployment
docker-compose up -d

# With rebuild
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### **Production Deployment**
```bash
# Deploy with production settings
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Deploy with rebuild
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# View logs
docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f

# Stop services  
docker-compose -f docker-compose.yml -f docker-compose.prod.yml down
```

---

## 📋 Health Checks & Monitoring

### **Health Check Commands**
```bash
# Local health checks
curl http://localhost:8000/health      # API health
curl http://localhost:8001/health      # Dashboard health

# Production health checks  
curl https://[your-domain.com]/health           # API health
curl https://[your-domain.com]/dashboard/health # Dashboard health
```

### **Expected Health Response**
```json
{
  "status": "healthy",
  "database": "connected", 
  "total_records": 123,
  "timestamp": "2025-08-19T08:45:00"
}
```

### **Monitor Resource Usage**
```bash
# Docker container stats
docker stats --no-stream

# System resources
htop
df -h  
free -h
```

---

## 🚨 Troubleshooting

### **Common Issues**

#### 1. **Port Conflicts**
```bash
# Check port usage
netstat -tlnp | grep :8001

# Kill process using port
sudo fuser -k 8001/tcp
```

#### 2. **NGINX Routing Issues**
```bash
# Test NGINX configuration
sudo nginx -t

# Reload NGINX
sudo systemctl reload nginx

# Check NGINX logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

#### 3. **Memory Issues**
```bash
# Check memory usage
docker stats

# Reduce workers if needed
export GUNICORN_WORKERS=4
./deploy.sh -e production
```

#### 4. **Database Issues**
```bash
# Check database file
ls -la shared/data/inference_results.db

# Reset if corrupted
rm shared/data/inference_results.db
docker-compose restart inference-api
```

### **Log Analysis**
```bash
# View specific service logs
docker-compose logs dashboard
docker-compose logs inference-api

# Follow logs with timestamp
docker-compose logs -f --tail=100 --timestamps

# Production logs
docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f
```

---

## 🔄 Updates & Maintenance

### **Deploying Code Updates**
```bash
# Pull latest changes
git pull origin master

# Local development update
./deploy.sh -b

# Production update
./deploy.sh -e production -b
```

### **Model Dependencies**
**NEW**: Model dependencies (~680MB) are now automatically downloaded during Docker build!

**Manual download** (if needed):
```bash
./download_dependencies.sh          # Download all dependencies
./download_dependencies.sh --force  # Force re-download
```



### **Database Backup**
```bash
# Create backup
cp shared/data/inference_results.db \
   shared/data/inference_results_backup_$(date +%Y%m%d_%H%M%S).db

# Restore from backup
cp shared/data/inference_results_backup_20250819_084500.db \
   shared/data/inference_results.db
docker-compose restart
```

---

## 📈 Performance Targets

### **Local Development**
- **Response Time**: <1000ms (acceptable for development)
- **Memory Usage**: <2GB total
- **CPU Usage**: <50%

### **Production**

---

## 🔐 Security Features

- ✅ **Debug Mode**: Disabled in production
- ✅ **Resource Limits**: Memory and CPU constraints
- ✅ **Log Rotation**: 10MB files, 3 file retention
- ✅ **SSL/TLS**: Let's Encrypt certificates
- ✅ **Port Security**: No direct external exposure
- ✅ **Health Endpoints**: Monitoring enabled

---

## 📞 Support & Maintenance

### **Key Files**
- `docker-compose.yml` - Base configuration (auto-modified by deploy script)
- `docker-compose.prod.yml` - Production overrides
- `dashboard/gunicorn.conf.py` - Gunicorn settings
- `deploy.sh` - Automated deployment script
- `DEPLOYMENT.md` - This documentation
- `README.md` - Project overview

### **Production Checklist**
- [ ] Environment variables set correctly
- [ ] NGINX configuration updated
- [ ] SSL certificates valid
- [ ] Health checks passing
- [ ] Resource usage within limits  
- [ ] Logs configured and rotating
- [ ] Database backup strategy in place

### **Emergency Procedures**
```bash
# Quick restart
./deploy.sh -d && ./deploy.sh -e production

# Rollback to previous version
git checkout HEAD~1
./deploy.sh -e production -b

# Emergency stop
docker-compose down
```
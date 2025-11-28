#!/bin/bash

# AI Timesheet Deployment Script
# Supports both local development and production deployment

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT="local"
BUILD=false
DOWN=false
LOGS=false

# Function to display usage
usage() {
    echo -e "${BLUE}AI Timesheet Deployment Script${NC}"
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -e, --env ENVIRONMENT    Set environment (local|production) [default: local]"
    echo "  -b, --build             Force rebuild of Docker images"
    echo "  -d, --down              Stop and remove containers"
    echo "  -l, --logs              Show logs after deployment"
    echo "  -h, --help              Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                      # Start in local development mode"
    echo "  $0 -e production -b     # Deploy to production with rebuild"
    echo "  $0 -d                   # Stop all services"
    echo "  $0 -e production -l     # Deploy to production and show logs"
    exit 1
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -e|--env)
            ENVIRONMENT="$2"
            shift 2
            ;;
        -b|--build)
            BUILD=true
            shift
            ;;
        -d|--down)
            DOWN=true
            shift
            ;;
        -l|--logs)
            LOGS=true
            shift
            ;;
        -h|--help)
            usage
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            usage
            ;;
    esac
done

# Validate environment
if [[ "$ENVIRONMENT" != "local" && "$ENVIRONMENT" != "production" ]]; then
    echo -e "${RED}Error: Environment must be 'local' or 'production'${NC}"
    exit 1
fi

# Stop and remove containers if requested
if [[ "$DOWN" == true ]]; then
    echo -e "${YELLOW}🛑 Stopping AI Timesheet services...${NC}"
    if [[ "$ENVIRONMENT" == "production" ]]; then
        COMPOSE_FILE="docker-compose.prod.yml"
    else
        COMPOSE_FILE="docker-compose.dev.yml"
    fi
    docker-compose -f $COMPOSE_FILE down
    echo -e "${GREEN}✅ Services stopped${NC}"
    exit 0
fi

# Print deployment info
echo -e "${BLUE}🚀 AI Timesheet Deployment${NC}"
echo -e "Environment: ${YELLOW}$ENVIRONMENT${NC}"
echo -e "Build: ${YELLOW}$BUILD${NC}"
echo -e "Logs: ${YELLOW}$LOGS${NC}"
echo ""

# Select appropriate compose file based on environment
if [[ "$ENVIRONMENT" == "production" ]]; then
    COMPOSE_FILE="docker-compose.prod.yml"
    echo -e "${YELLOW}📝 Using production configuration...${NC}"
    echo -e "${GREEN}✅ Production configuration selected${NC}"
    echo -e "  - Compose file: ${BLUE}$COMPOSE_FILE${NC}"
    echo -e "  - App prefix: ${BLUE}/dashboard${NC}"
    echo -e "  - Flask environment: ${BLUE}production${NC}" 
    echo -e "  - Gunicorn workers: ${BLUE}8${NC}"
    echo -e "  - Health check: ${BLUE}/dashboard/health${NC}"
else
    COMPOSE_FILE="docker-compose.dev.yml"
    echo -e "${YELLOW}📝 Using local development configuration...${NC}"
    echo -e "${GREEN}✅ Development configuration selected${NC}"
    echo -e "  - Compose file: ${BLUE}$COMPOSE_FILE${NC}"
    echo -e "  - App prefix: ${BLUE}(empty)${NC}"
    echo -e "  - Flask environment: ${BLUE}development${NC}"
    echo -e "  - Gunicorn workers: ${BLUE}2${NC}"
    echo -e "  - Health check: ${BLUE}/health${NC}"
fi

# Build options
BUILD_ARGS=""
if [[ "$BUILD" == true ]]; then
    BUILD_ARGS="--build"
    echo -e "${YELLOW}🔨 Building Docker images...${NC}"
fi

# Deploy using selected compose file
echo -e "${YELLOW}🐳 Starting Docker services...${NC}"
docker-compose -f $COMPOSE_FILE up -d $BUILD_ARGS

# Wait for services to be ready
echo -e "${YELLOW}⏳ Waiting for services to be ready...${NC}"
sleep 5

# Health checks
echo -e "${YELLOW}🔍 Performing health checks...${NC}"

# Check inference API
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✅ Inference API is healthy${NC}"
else
    echo -e "${RED}❌ Inference API is not responding${NC}"
fi

# Check dashboard
if curl -s http://localhost:8001/health > /dev/null; then
    echo -e "${GREEN}✅ Dashboard is healthy${NC}"
else
    echo -e "${RED}❌ Dashboard is not responding${NC}"
fi

# Show service status
echo -e "${BLUE}📊 Service Status:${NC}"
docker-compose -f $COMPOSE_FILE ps

# Show logs if requested
if [[ "$LOGS" == true ]]; then
    echo -e "${YELLOW}📋 Service Logs:${NC}"
    docker-compose -f $COMPOSE_FILE logs -f
fi

echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"

if [[ "$ENVIRONMENT" == "production" ]]; then
    echo -e "${BLUE}🌐 Production URLs:${NC}"
    echo -e "  - Main API: ${YELLOW}https://[your-domain.com]${NC}"
    echo -e "  - Dashboard: ${YELLOW}https://[your-domain.com]/dashboard${NC}"
else
    echo -e "${BLUE}🌐 Local URLs:${NC}"
    echo -e "  - Main API: ${YELLOW}http://localhost:8000${NC}"
    echo -e "  - Dashboard: ${YELLOW}http://localhost:8001${NC}"
fi
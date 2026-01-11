#!/bin/bash
# PricePilot Health Check Script

echo "🏥 PricePilot Health Check"
echo "=========================="
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if services are running
echo "📋 Checking services..."

# Check PostgreSQL
if docker ps | grep -q pricepilot-postgres; then
    echo -e "${GREEN}✓${NC} PostgreSQL is running"
else
    echo -e "${RED}✗${NC} PostgreSQL is not running"
fi

# Check API
if docker ps | grep -q pricepilot-api; then
    echo -e "${GREEN}✓${NC} API is running"
    
    # Check API health endpoint
    if curl -s http://localhost:8000/health > /dev/null; then
        echo -e "${GREEN}✓${NC} API health check passed"
    else
        echo -e "${YELLOW}⚠${NC} API is running but health check failed"
    fi
else
    echo -e "${RED}✗${NC} API is not running"
fi

# Check Web
if docker ps | grep -q pricepilot-web; then
    echo -e "${GREEN}✓${NC} Web is running"
    
    # Check if web is responding
    if curl -s http://localhost:3000 > /dev/null; then
        echo -e "${GREEN}✓${NC} Web is responding"
    else
        echo -e "${YELLOW}⚠${NC} Web is running but not responding"
    fi
else
    echo -e "${RED}✗${NC} Web is not running"
fi

echo ""
echo "🔗 Service URLs:"
echo "   Web:      http://localhost:3000"
echo "   API:      http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"

echo ""
echo "📊 Docker Status:"
docker-compose ps

echo ""
echo "💡 Useful Commands:"
echo "   View logs:    docker-compose logs -f"
echo "   Stop all:     docker-compose down"
echo "   Restart:      docker-compose restart"
echo "   Clean start:  docker-compose down -v && docker-compose up --build"


#!/bin/bash
# Deployment Health Check Script for Charming Creations
# This script verifies all endpoints are working before deployment

echo "=========================================="
echo "CHARMING CREATIONS - DEPLOYMENT VERIFICATION"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Backend URL (change for production)
BACKEND_URL="${BACKEND_URL:-http://localhost:8001}"

echo "Testing backend at: $BACKEND_URL"
echo ""

# Test 1: Health Check
echo "Test 1: Health Check Endpoint"
response=$(curl -s -o /dev/null -w "%{http_code}" "$BACKEND_URL/health")
if [ "$response" -eq 200 ]; then
    echo -e "${GREEN}✓ PASS${NC} - /health returned 200 OK"
    curl -s "$BACKEND_URL/health" | jq '.' 2>/dev/null || curl -s "$BACKEND_URL/health"
else
    echo -e "${RED}✗ FAIL${NC} - /health returned $response"
    exit 1
fi
echo ""

# Test 2: Readiness Check
echo "Test 2: Readiness Check Endpoint"
response=$(curl -s -o /dev/null -w "%{http_code}" "$BACKEND_URL/readiness")
if [ "$response" -eq 200 ]; then
    echo -e "${GREEN}✓ PASS${NC} - /readiness returned 200 OK"
    curl -s "$BACKEND_URL/readiness" | jq '.' 2>/dev/null || curl -s "$BACKEND_URL/readiness"
else
    echo -e "${RED}✗ FAIL${NC} - /readiness returned $response"
    exit 1
fi
echo ""

# Test 3: API Root
echo "Test 3: API Root Endpoint"
response=$(curl -s -o /dev/null -w "%{http_code}" "$BACKEND_URL/api/")
if [ "$response" -eq 200 ]; then
    echo -e "${GREEN}✓ PASS${NC} - /api/ returned 200 OK"
    curl -s "$BACKEND_URL/api/" | jq '.' 2>/dev/null || curl -s "$BACKEND_URL/api/"
else
    echo -e "${RED}✗ FAIL${NC} - /api/ returned $response"
    exit 1
fi
echo ""

# Test 4: Newsletter API
echo "Test 4: Newsletter API"
response=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BACKEND_URL/api/newsletter/subscribe" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"deployment-test-$(date +%s)@test.com\"}")
if [ "$response" -eq 200 ]; then
    echo -e "${GREEN}✓ PASS${NC} - Newsletter API returned 200 OK"
else
    echo -e "${RED}✗ FAIL${NC} - Newsletter API returned $response"
    exit 1
fi
echo ""

# Test 5: Contact API
echo "Test 5: Contact Form API"
response=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BACKEND_URL/api/contact" \
  -H "Content-Type: application/json" \
  -d '{"name":"Deployment Test","email":"test@test.com","subject":"Test","message":"Automated deployment test"}')
if [ "$response" -eq 200 ]; then
    echo -e "${GREEN}✓ PASS${NC} - Contact API returned 200 OK"
else
    echo -e "${RED}✗ FAIL${NC} - Contact API returned $response"
    exit 1
fi
echo ""

echo "=========================================="
echo -e "${GREEN}ALL TESTS PASSED ✓${NC}"
echo "Backend is ready for deployment!"
echo "=========================================="

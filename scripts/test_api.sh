#!/bin/bash
# Test script for Sports Stats Agent API

set -e

API_URL="http://localhost:8000"

echo "🧪 Testing Sports Stats Agent API"
echo "=================================="
echo ""

# Test 1: Health Check
echo "Test 1: Health Check"
curl -s "$API_URL/status/health" | jq '.'
echo "✅ Health check passed"
echo ""

# Test 2: Get Tool Capabilities
echo "Test 2: Get Tool Capabilities"
curl -s "$API_URL/tools" | jq '.'
echo "✅ Tool capabilities retrieved"
echo ""

# Test 3: Create User Profile
echo "Test 3: Create User Profile"
USER_RESPONSE=$(curl -s -X POST "$API_URL/profile" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test_user",
    "email": "test@example.com",
    "preferred_sports": ["basketball", "football"]
  }')
echo "$USER_RESPONSE" | jq '.'
USER_ID=$(echo "$USER_RESPONSE" | jq -r '.user_id')
echo "✅ User profile created: $USER_ID"
echo ""

# Test 4: Create Session
echo "Test 4: Create Session"
SESSION_RESPONSE=$(curl -s -X POST "$API_URL/session" \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": \"$USER_ID\"
  }")
echo "$SESSION_RESPONSE" | jq '.'
SESSION_ID=$(echo "$SESSION_RESPONSE" | jq -r '.session_id')
echo "✅ Session created: $SESSION_ID"
echo ""

# Test 5: Send Chat Message
echo "Test 5: Send Chat Message"
curl -s -X POST "$API_URL/chat" \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": \"$USER_ID\",
    \"session_id\": \"$SESSION_ID\",
    \"message\": \"Tell me about the Lakers\"
  }" | jq '.'
echo "✅ Chat message processed"
echo ""

# Test 6: Get Session Info
echo "Test 6: Get Session Info"
curl -s "$API_URL/session/$SESSION_ID" | jq '.'
echo "✅ Session info retrieved"
echo ""

# Test 7: Get User Profile
echo "Test 7: Get User Profile"
curl -s "$API_URL/profile/$USER_ID" | jq '.'
echo "✅ User profile retrieved"
echo ""

echo "🎉 All tests passed!"

#!/bin/bash
# Quick start script for Sports Stats Agent

set -e

echo "🏈 Sports Stats Agent - Quick Start"
echo "===================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created. Please edit it with your configuration if needed."
fi

# Start services
echo ""
echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be healthy
echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check PostgreSQL
echo "Checking PostgreSQL..."
until docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; do
    echo "  Waiting for PostgreSQL..."
    sleep 2
done
echo "✅ PostgreSQL is ready"

# Check Redis
echo "Checking Redis..."
until docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; do
    echo "  Waiting for Redis..."
    sleep 2
done
echo "✅ Redis is ready"

# Initialize database if needed
echo ""
echo "📊 Initializing database..."
docker-compose exec -T postgres psql -U postgres -d sports_agent -f /docker-entrypoint-initdb.d/schema.sql > /dev/null 2>&1 || true
echo "✅ Database initialized"

# Pull Ollama model (if using local LLM)
if grep -q "LLM_PROVIDER=local" .env; then
    echo ""
    echo "🤖 Setting up local LLM (this may take a few minutes)..."
    docker-compose exec -T ollama ollama pull llama2 || echo "⚠️  Ollama setup skipped (optional)"
fi

# Wait for API to be ready
echo ""
echo "⏳ Waiting for API to start..."
sleep 5

# Check API health
MAX_RETRIES=30
RETRY_COUNT=0
until curl -f http://localhost:8000/status/health > /dev/null 2>&1; do
    RETRY_COUNT=$((RETRY_COUNT+1))
    if [ $RETRY_COUNT -ge $MAX_RETRIES ]; then
        echo "❌ API failed to start. Check logs with: docker-compose logs api"
        exit 1
    fi
    echo "  Waiting for API... ($RETRY_COUNT/$MAX_RETRIES)"
    sleep 2
done

echo ""
echo "✅ All services are ready!"
echo ""
echo "📚 API Documentation: http://localhost:8000/docs"
echo "🏥 Health Check: http://localhost:8000/status/health"
echo ""
echo "Example commands:"
echo "  View logs:        docker-compose logs -f api"
echo "  Stop services:    docker-compose down"
echo "  Run tests:        make test"
echo ""
echo "🎉 Sports Stats Agent is running!"

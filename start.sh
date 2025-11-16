#!/bin/bash

echo "=========================================="
echo "Institute Medical Emergency Management"
echo "Quick Start Script"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down

echo ""
echo "🚀 Starting services..."
echo "This may take a few minutes on first run..."
echo ""

# Build and start containers
docker-compose up --build -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo ""
    echo "=========================================="
    echo "✅ Application is ready!"
    echo "=========================================="
    echo ""
    echo "📱 Frontend: http://localhost:3000"
    echo "🔧 Backend API: http://localhost:5000"
    echo "🗄️  MySQL: localhost:3306"
    echo ""
    echo "👤 Demo Credentials:"
    echo "   Admin: admin / admin123"
    echo "   Staff: staff1 / staff123"
    echo "   Hostel Rep: rep1 / rep123"
    echo ""
    echo "📚 View logs: docker-compose logs -f"
    echo "🛑 Stop services: docker-compose down"
    echo ""
else
    echo ""
    echo "❌ Failed to start services"
    echo "Check logs with: docker-compose logs"
    exit 1
fi

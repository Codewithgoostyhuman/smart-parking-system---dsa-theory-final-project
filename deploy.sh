#!/bin/bash
# deploy.sh
# Deployment script for Smart Parking System

set -e  # Exit on error

echo "========================================="
echo "Smart Parking System - Deployment Script"
echo "========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please copy .env.example to .env and configure it"
    exit 1
fi

# Source environment variables
source .env

# Check required environment variables
if [ -z "$SECRET_KEY" ] || [ "$SECRET_KEY" == "your-secret-key-change-in-production" ]; then
    echo "❌ Error: SECRET_KEY not set in .env"
    exit 1
fi

if [ -z "$JWT_SECRET_KEY" ] || [ "$JWT_SECRET_KEY" == "jwt-secret-key-change-in-production" ]; then
    echo "❌ Error: JWT_SECRET_KEY not set in .env"
    exit 1
fi

# Deployment type
DEPLOY_TYPE=${1:-docker}

case $DEPLOY_TYPE in
    docker)
        echo "🐳 Deploying with Docker Compose..."
        echo ""
        
        # Stop existing containers
        echo "Stopping existing containers..."
        docker-compose down
        
        # Build images
        echo "Building Docker images..."
        docker-compose build
        
        # Start services
        echo "Starting services..."
        docker-compose up -d
        
        # Wait for health check
        echo "Waiting for service to be healthy..."
        sleep 5
        
        # Check health
        if curl -f http://localhost:8000/health > /dev/null 2>&1; then
            echo "✅ Deployment successful!"
            echo ""
            echo "API available at: http://localhost:8000"
            echo "Health check: http://localhost:8000/health"
        else
            echo "❌ Health check failed"
            docker-compose logs parking-api
            exit 1
        fi
        ;;
        
    local)
        echo "💻 Deploying locally with Gunicorn..."
        echo ""
        
        # Check if virtual environment exists
        if [ ! -d "venv" ]; then
            echo "Creating virtual environment..."
            python3 -m venv venv
        fi
        
        # Activate virtual environment
        source venv/bin/activate
        
        # Install dependencies
        echo "Installing dependencies..."
        pip install -r requirements.txt
        
        # Create data directory
        mkdir -p data logs
        
        # Kill existing Gunicorn processes
        echo "Stopping existing processes..."
        pkill gunicorn || true
        
        # Start Gunicorn
        echo "Starting Gunicorn..."
        gunicorn -c gunicorn_config.py app:app \
            --daemon \
            --pid gunicorn.pid \
            --access-logfile logs/access.log \
            --error-logfile logs/error.log
        
        sleep 2
        
        # Check health
        if curl -f http://localhost:8000/health > /dev/null 2>&1; then
            echo "✅ Deployment successful!"
            echo ""
            echo "API available at: http://localhost:8000"
            echo "PID file: gunicorn.pid"
            echo "Logs: logs/"
        else
            echo "❌ Health check failed"
            cat logs/error.log
            exit 1
        fi
        ;;
        
    dev)
        echo "🔧 Starting development server..."
        echo ""
        
        # Activate virtual environment if exists
        if [ -d "venv" ]; then
            source venv/bin/activate
        fi
        
        # Install dependencies
        pip install -r requirements.txt
        
        # Run development server
        export FLASK_ENV=development
        export FLASK_DEBUG=true
        python app.py
        ;;
        
    *)
        echo "Usage: ./deploy.sh [docker|local|dev]"
        echo ""
        echo "Options:"
        echo "  docker  - Deploy using Docker Compose (default)"
        echo "  local   - Deploy locally using Gunicorn"
        echo "  dev     - Start development server"
        exit 1
        ;;
esac

echo ""
echo "========================================="
echo "Deployment Complete!"
echo "========================================="
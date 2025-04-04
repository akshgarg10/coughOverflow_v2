#!/bin/bash

# Stop any running containers
docker-compose down

# Build and start the containers
docker-compose up --build

# Wait for the service to start
echo "Waiting for the service to start..."
# sleep 30

# Check if the service is running
curl -f http://localhost:8080/health && echo "Service is running!" || echo "Service failed to start."


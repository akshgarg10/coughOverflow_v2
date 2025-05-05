#!/bin/bash

# Stop any existing container running with the same name
docker stop coughoverflow-app || true
docker rm coughoverflow-app || true

# Build the Docker image from the Dockerfile
docker build -t coughoverflow-app .

# Run the container with the necessary ports and environment variables
docker run -d \
  --name coughoverflow-app \
  -p 5000:5000 \
  --env SQLALCHEMY_DATABASE_URI="postgresql://administrator:verySecretPassword@localhost:5432/cough_overflow" \
  coughoverflow-app

# Check if the service is running
echo "Waiting for the service to start..."
sleep 5
curl -f http://localhost:5000/api/v1/health && echo "Service is running!" || echo "Service failed to start."

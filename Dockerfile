# Use Ubuntu 24.04 as the base image
FROM ubuntu:24.04

# Set environment variables to avoid interactive prompts
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC

# Install necessary dependencies
RUN apt-get update && apt-get install -y \
    wget \
    steghide \
    python3 \
    python3-pip \
    pipx \
    curl \
    tzdata \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/*

# Install Poetry using pipx
RUN pipx install poetry

# Set the working directory
WORKDIR /app

# Download the appropriate overflowengine binary based on the architecture
RUN ARCH=$(dpkg --print-architecture) && \
    if [ "$ARCH" = "amd64" ]; then \
        wget https://github.com/CSSE6400/CoughOverflow-Engine/releases/download/v1.0/overflowengine-amd64 -O overflowengine; \
    else \
        wget https://github.com/CSSE6400/CoughOverflow-Engine/releases/download/v1.0/overflowengine-arm64 -O overflowengine; \
    fi && \
    chmod +x overflowengine

# Copy necessary files into the container
COPY sample-images images
COPY output.txt /app/output.txt
COPY pyproject.toml ./ 
COPY cough_overflow cough_overflow

# Install project dependencies using poetry
RUN pipx run poetry install --no-root

# Expose port 5000 for the application
EXPOSE 5000

# Start the overflowengine and Flask application
CMD ["bash", "-c", "./overflowengine & pipx run poetry run flask --app cough_overflow run --host 0.0.0.0 --port 5000"]

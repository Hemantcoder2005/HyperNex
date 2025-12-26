# Use NVIDIA CUDA base image with Python 3.10
FROM nvidia/cuda:12.2.2-cudnn8-runtime-ubuntu22.04

# Environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install Python 3.10, pip, Redis, and other dependencies
RUN apt-get update && \
    apt-get install -y python3.10 python3.10-venv python3-pip redis-server curl wget git && \
    rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN python3.10 -m pip install --upgrade pip

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Copy server.py and any other source files
COPY . .

# Make entrypoint executable
RUN chmod +x entrypoint.sh

# Expose Redis port (optional if you need external access)
EXPOSE 6379

# Default entrypoint
ENTRYPOINT ["./entrypoint.sh"]

#!/bin/bash
set -e

# Start Redis in background
echo "Starting Redis..."
redis-server --bind 127.0.0.1 --port 6379 &
sleep 3  # wait for Redis to start

# Detect CUDA version installed on the system
# CUDA_VERSION=$(nvcc --version | grep "release" | awk '{print $6}' | cut -c2- | cut -d. -f1,2)
# # Format version for PyTorch (e.g., 12.1 -> 121)
# CUDA_SHORT=${CUDA_VERSION//./}
# echo "Detected CUDA version: $CUDA_VERSION -> $CUDA_SHORT"

# # Install PyTorch and torchvision with the proper CUDA version
# echo "Installing PyTorch for CUDA $CUDA_SHORT..."
# pip3 install torch torchvision --index-url https://download.pytorch.org/whl/cu${CUDA_SHORT}

CUDA_SHORT=130
echo "Installing PyTorch for CUDA $CUDA_SHORT..."
pip3 install torch torchvision --index-url https://download.pytorch.org/whl/cu${CUDA_SHORT}

# Install other dependencies
echo "Installing Python requirements..."
pip3 install -r requirements.txt

# Run server.py
echo "Starting server.py..."
python3.10 server.py

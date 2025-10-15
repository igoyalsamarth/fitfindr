# syntax=docker/dockerfile:1

# Base stage with common dependencies
FROM python:3.11-slim AS base

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip and setuptools
RUN pip3 install --upgrade pip setuptools

# Set Python path
ENV PYTHONPATH=/app

# Copy and install requirements
COPY requirements.txt /tmp/requirements.txt
RUN --mount=type=ssh pip3 install -r /tmp/requirements.txt --no-cache-dir

# Worker stage for all workers
FROM base AS worker

ARG WORKER_NAME
ARG WORKER_RELEASE_VERSION="v0.0.1"

# Set environment variables
ENV WORKER_NAME=${WORKER_NAME} \
    WORKER_RELEASE_VERSION=${WORKER_RELEASE_VERSION}

# Copy application code
COPY . /app
WORKDIR /app

# Install the package in development mode
RUN pip install -e .

# The specific worker's start script will be set in docker-compose
CMD ["bash"]

# API stage
FROM base AS api

# Set environment variables
ENV API_RELEASE_VERSION="v0.0.1"

# Copy application code
COPY . /app
WORKDIR /app

# Install the package in development mode
RUN pip install -e .

# The API's start script will be set in docker-compose
CMD ["bash"]

# Default stage
FROM worker as default
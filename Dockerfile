Use a lightweight Python base image for efficiency

FROM python:3.12-slim

Set the working directory

WORKDIR /app

Install system dependencies if needed

RUN apt-get update && apt-get install -y --no-install-recommends gcc && rm -rf /var/lib/apt/lists/*

Install Python requirements

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
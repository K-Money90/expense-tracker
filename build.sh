#!/usr/bin/env bash
# Build script for Render deployment

set -o errexit  # exit on error

pip install --upgrade pip
pip install -r requirements.txt

# Create instance directory
mkdir -p instance

# Initialize database
python create_db.py
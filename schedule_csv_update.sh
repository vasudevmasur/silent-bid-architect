#!/bin/bash
# Linux/Mac Shell Script to run CSV updater
# This script is called by cron

echo "========================================"
echo "SAM.gov CSV Update - Scheduled Run"
echo "Started: $(date)"
echo "========================================"
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Activate virtual environment (if using one)
# source venv/bin/activate

# Run the updater
python3 watchtower/csv_updater.py

echo ""
echo "========================================"
echo "Completed: $(date)"
echo "========================================"

#!/usr/bin/env bash

set -e  # Exit on error
set -u  # Treat unset variables as errors

# Create and activate Python virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# Install Python dependencies (adjust as needed)
pip install --upgrade pip
pip install requests beautifulsoup4

# Step 1: Run crawler script to get the initial CSV
echo "Running crawler.py..."
python crawler.py

# After crawler.py finishes, we assume it produced bank_routing_codes.csv in the current directory.

# Step 2: Run parser script to parse codes and produce a new CSV (e.g., data.csv)
echo "Running parser.py..."
python parser.py

# parser.py should produce a CSV that the Go code expects, for example 'data.csv'
# Move or copy the resulting CSV into the routing directory
cp bank_routing_codes_names.csv routing/data.csv

# Step 3: Build the Go executable
cd routing
# Initialize go module if not already done
if [ ! -f "go.mod" ]; then
    go mod init example.com/routing
fi

go mod tidy
go build -o routing-server .

echo "Build complete. Executable: routing-server"

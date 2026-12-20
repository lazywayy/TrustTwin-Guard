#!/usr/bin/env python3

import os
import sys
import subprocess
from pathlib import Path

# Add the backend directory to the Python path
sys.path.append(str(Path("C:/Users/BIT/OneDrive/Desktop/minor/backend")))

# Define input and output files
INPUT_FILE = "data/raw/normal_operation.csv"
OUTPUT_FILE = "data/trusted/pipeline_decisions.csv"

# Run the pipeline
cmd = [
    "python", "run_pipeline.py",
    "--input", INPUT_FILE,
    "--output", OUTPUT_FILE
]

print(f"Running pipeline with command: {' '.join(cmd)}")
result = subprocess.run(cmd, capture_output=True, text=True, cwd="C:/Users/BIT/OneDrive/Desktop/minor")

print("Pipeline output:")
print(result.stdout)

if result.stderr:
    print("Pipeline errors:")
    print(result.stderr)

# Check if the output file was created
if os.path.exists(OUTPUT_FILE):
    print(f"Pipeline decisions saved to: {OUTPUT_FILE}")
    with open(OUTPUT_FILE, "r") as f:
        print("Sample output from pipeline:")
        print(f.readlines()[:10])  # Print first 10 lines
else:
    print("Pipeline failed to create output file.")
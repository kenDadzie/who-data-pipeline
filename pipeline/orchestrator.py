"""
WHO Data Pipeline Orchestrator
------------------------------
Coordinates execution of the WHO pipeline in sequential stages:
1. Ingestion (Input Layer)
2. Transformation (Processing Layer)
3. Data Modeling (Analytics Layer)
"""

import subprocess
import datetime
import os
from pathlib import Path

# --- Resolve project root dynamically ---
# Works in both Docker (/app) and local environments
if Path("/app").exists():
    PROJECT_ROOT = Path("/app")
else:
    PROJECT_ROOT = Path.cwd()

# --- Define stages relative to project root ---
STAGES = [
    ("Ingestion (Input Layer)", PROJECT_ROOT / "pipeline/Ingestion (Input Layer)/ingest_to_bronze.py"),
    ("Transformation - Load Silver", PROJECT_ROOT / "pipeline/Transformation (Processing Layer)/1. load_silver_table.ipynb"),
    ("Transformation - Transform Silver", PROJECT_ROOT / "pipeline/Transformation (Processing Layer)/2. transform_silver_table.ipynb"),
    ("Data Modeling (Analytics Layer)", PROJECT_ROOT / "pipeline/Data Modeling (Analytics Layer)/load_to_gold.ipynb"),
]

# --- Logging setup ---
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
log_file = LOG_DIR / f"pipeline_run_{datetime.datetime.now():%Y%m%d_%H%M%S}.log"


def run_stage(name: str, script: Path) -> bool:
    """Run a single pipeline stage and log output."""
    print(f"\nRunning stage: {name}")
    start_time = datetime.datetime.now()

    with open(log_file, "a") as log:
        log.write(f"\n--- {name} --- {start_time:%Y-%m-%d %H:%M:%S} ---\n")
        try:
            if str(script).endswith(".py"):
                subprocess.run(
                    ["python", str(script)],
                    check=True, text=True,
                    stdout=log, stderr=log,
                    cwd=PROJECT_ROOT
                )
            elif str(script).endswith(".ipynb"):
                subprocess.run(
                    ["jupyter", "nbconvert", "--to", "notebook",
                     "--execute", "--inplace", str(script)],
                    check=True, text=True,
                    stdout=log, stderr=log,
                    cwd=PROJECT_ROOT
                )
            log.write(f"{name} completed successfully.\n")
        except subprocess.CalledProcessError as e:
            log.write(f"Error in {name}: {e}\n")
            print(f"Error encountered in stage: {name}. Check {log_file} for details.")
            return False

    duration = datetime.datetime.now() - start_time
    print(f"Completed: {name} in {duration}\n")
    return True


def main():
    print("=== WHO Pipeline Execution Started ===")
    print(f"Log file: {log_file}\n")

    for stage_name, script_path in STAGES:
        if not script_path.exists():
            print(f"Skipped {stage_name}: {script_path} not found.")
            continue
        if not run_stage(stage_name, script_path):
            print("Pipeline stopped due to an error.")
            return

    print("WHO Pipeline execution completed successfully.")


if __name__ == "__main__":
    main()

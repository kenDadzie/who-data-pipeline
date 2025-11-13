"""
Bronze Layer: WHO API Data Ingestion (AFR Filter Only)
------------------------------------------------------
Fetch selected WHO Global Health Observatory indicators,
stream data from the API, filter only AFR region, and store
results in the Bronze layer. Works both locally and inside Docker.
"""

import os
import json
import requests
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


# === Helper: Resolve project root dynamically ===
def find_base_path() -> Path:
    # 1. Inside Docker
    if Path("/app").exists():
        return Path("/app")

    # 2. Explicit override (useful for notebooks or manual runs)
    env_root = os.getenv("PROJECT_ROOT")
    if env_root:
        p = Path(env_root).expanduser().resolve()
        if p.exists():
            return p

    # 3. Walk up until a data/ directory is found
    cwd = Path.cwd()
    for parent in [cwd, *cwd.parents]:
        if (parent / "data").exists():
            return parent

    # 4. Default fallback
    return cwd


# === Configuration ===
BASE_PATH = find_base_path()
BASE_URL = "https://ghoapi.azureedge.net/api"
OUTPUT_DIR = BASE_PATH / "data" / "bronze"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Environment variables
REGION_FILTER = os.getenv("WHO_REGION_FILTER", "AFR")
MAX_WORKERS = int(os.getenv("WHO_MAX_WORKERS", "3"))

# Indicators to ingest
INDICATORS = {
    "WHOSIS_000001": "life_expectancy",        # Life expectancy at birth
    "HIV_0000000001": "hiv_prevalence",        # HIV prevalence among adults (15–49)
    "MDG_0000000001": "maternal_mortality"     # Maternal mortality ratio
}


def fetch_indicator(indicator_code: str) -> list:
    """Fetch indicator data from WHO API using streamed download."""
    url = f"{BASE_URL}/{indicator_code}"
    print(f"\nFetching {indicator_code} ...")

    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        chunks = []
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                chunks.append(chunk)
        raw_data = b"".join(chunks).decode("utf-8")

    try:
        data = json.loads(raw_data).get("value", [])
        print(f"   Retrieved {len(data)} total records.")
    except json.JSONDecodeError as e:
        print(f"   JSON decode error for {indicator_code}: {e}")
        data = []

    return data


def filter_region(data: list, region_code: str) -> list:
    """Filter indicator data by region (ParentLocationCode == AFR)."""
    filtered = [
        d for d in data
        if str(d.get("ParentLocationCode", "")).upper() == region_code.upper()
    ]
    print(f"   Filtered to {len(filtered)} records for region: {region_code}")
    return filtered


def save_json(data: list, file_path: Path):
    """Save JSON data to the Bronze directory."""
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Saved → {file_path}")


def log_metadata(log_file: Path, indicator_code: str, total: int, filtered: int):
    """Log ingestion metadata to a CSV file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a") as f:
        f.write(f"{timestamp},{indicator_code},{total},{filtered}\n")


def process_indicator(code: str, name: str, log_file: Path):
    """Fetch, filter, save, and log one indicator."""
    output_file = OUTPUT_DIR / f"{name}.json"

    # Skip if already exists
    if output_file.exists():
        print(f"Skipping {code} (already exists).")
        return f"Skipped {code}"

    try:
        data = fetch_indicator(code)
        filtered = filter_region(data, REGION_FILTER)
        save_json(filtered, output_file)
        log_metadata(log_file, code, len(data), len(filtered))
        return f"{code}: {len(filtered)} records saved."
    except Exception as e:
        return f"{code} failed: {e}"


def main():
    """Parallelized ingestion for all indicators."""
    print("=== WHO Data Ingestion (AFR Filter Only) ===")
    log_file = OUTPUT_DIR / "ingestion_log.csv"

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(process_indicator, c, n, log_file): c
            for c, n in INDICATORS.items()
        }

        for future in as_completed(futures):
            print(future.result())

    print("\n=== Ingestion Complete ===")
    print(f"Metadata log: {log_file}")


if __name__ == "__main__":
    main()

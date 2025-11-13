# WHO Data Pipeline – Technical Assessment
## 1. Overview

This project implements a data engineering pipeline for ingesting and transforming WHO Global Health Observatory indicators using a Bronze–Silver–Gold architecture, fully containerized with Docker and orchestrated through a single command.

The pipeline extracts raw indicator data from the WHO API, filters for the AFR (African Region), processes and normalizes it in SQLite, and produces a ready-to-query analytics model.

| Layer                         | Description                                                                                                            | Output                              |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| **Bronze (Input Layer)**      | Fetches raw indicator data from WHO API (Life Expectancy, HIV Prevalence, Maternal Mortality). Filters for AFR region. | JSON files under `data/bronze/`     |
| **Silver (Processing Layer)** | Loads JSON into SQLite (`silver_clean`) and standardizes structure (`silver_transformed`).                             | Clean structured tables             |
| **Gold (Analytics Layer)**    | Creates analytical dimension and fact tables (`gold_dim_*`, `gold_fact_indicator_values`).                             | Final relational model              |
| **Logs**                      | Every pipeline run is logged with timestamps.                                                                          | `logs/pipeline_run_<timestamp>.log` |

## 2. Technologies Used

* Python 3.10
* SQLite3 for lightweight data warehousing
* Pandas for data manipulation
* Requests for API ingestion
* Concurrent Futures for parallel downloads
* Docker & Docker Compose for environment and orchestration
* Jupyter nbconvert for running transformation notebooks


## 3. How to Run the Pipeline
Build and Run with Docker Compose

From the project root (WHO_PIPELINE/):
**docker compose up --build**

This will:

* Build the image using the Dockerfile
* Create container who_pipeline
* Execute the orchestrator automatically

You should see:
* WHO Pipeline Execution Started
* Running stage: Ingestion (Input Layer)
* Completed: Ingestion (Input Layer)
* Running stage: Transformation – Load Silver
* Running stage: Transformation – Transform Silver
* Running stage: Data Modeling (Analytics Layer)
* WHO Pipeline execution completed successfully.

Outputs

| File / Folder  | Description                                                              |
| -------------- | ------------------------------------------------------------------------ |
| `data/bronze/` | JSON data fetched from WHO API                                           |
| `db/health.db` | SQLite DB with `silver_clean`, `silver_transformed`, and `gold_*` tables |
| `logs/`        | Pipeline execution logs                                                  |



Inspect Results: You can open the SQLite database locally with any viewer (e.g. DB Browser for SQLite) and verify:

**SELECT * FROM gold_fact_indicator_values LIMIT 10;**

## 4. Environment Variables

| Variable            | Default       | Description                                 |
| ------------------- | ------------- | ------------------------------------------- |
| `WHO_REGION_FILTER` | `AFR`         | Region to filter data (ParentLocationCode)  |
| `WHO_MAX_WORKERS`   | `3`           | Number of parallel threads for ingestion    |
| `PROJECT_ROOT`      | auto-detected | Optional override for local path resolution |


## 5. Design Highlights

* Portable Path Resolution: All scripts automatically detect whether they’re running locally or in Docker.

* Parallelized API Fetching: Speeds up ingestion by fetching multiple indicators concurrently.

* Idempotent Execution: Skips existing Bronze files to avoid redundant downloads.

* Clean Logging: Each run produces a timestamped log in /logs/.


## 6. Verification Checklist

| Step                        | Expected Output                                            |
| --------------------------- | ---------------------------------------------------------- |
| `docker compose up --build` | Full pipeline executes successfully                        |
| `db/health.db` exists       | SQLite file generated with all layers                      |
| `data/bronze/` populated    | Contains 3 JSON datasets                                   |
| `logs/pipeline_run_*.log`   | Logs contain all stages marked as *completed successfully* |



## 7. Troubleshooting

| Issue                                 | Likely Cause                             | Fix                                   |
| ------------------------------------- | ---------------------------------------- | ------------------------------------- |
| `unable to open database file`        | Path mismatch between host and container | Use `/app/db/health.db` inside Docker |
| `JSON decode error`                   | Temporary WHO API response issue         | Re-run pipeline                       |

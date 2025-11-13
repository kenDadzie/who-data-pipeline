# WHO Data Pipeline – Technical Design Report

## 1. Objective

This pipeline was developed as part of the Data Engineer Technical Assessment to demonstrate the design and deployment of an automated data ingestion and transformation workflow using a modern data engineering architecture.

The objective was to:

* Ingest WHO Global Health Observatory (GHO) indicator data programmatically.

* Apply region-level filtering (AFR – Africa).

* Transform, model, and persist the data into an analytics-ready (star schema) model.

* Containerize the workflow for one-command reproducibility.

## 2. Design Overview

The solution follows a multi-layered medallion architecture (Bronze → Silver → Gold), promoting scalability, modularity, and data quality management.


| Layer                         | Purpose                                                                                                                  | Output                                               |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------- |
| **Bronze (Input Layer)**      | Raw ingestion of WHO API data using parallelized and streamed downloads.                                                 | JSON files stored in `data/bronze/`                  |
| **Silver (Processing Layer)** | Normalization and cleaning — converts raw JSON into structured relational tables (`silver_clean`, `silver_transformed`). | SQLite database `health.db`                          |
| **Gold (Analytics Layer)**    | Aggregation and modeling into dimension and fact tables for reporting.                                                   | `gold_dim_*` and `gold_fact_indicator_values` tables |


The pipeline is orchestrated through a single controller (orchestrator.py) that executes each stage sequentially and logs the process for traceability.


## 3. Data Flow
A. **Ingestion** : The pipeline connects to the WHO GHO API

It retrieves three key indicators:

* Life Expectancy at Birth (WHOSIS_000001)
* HIV Prevalence among adults (HIV_0000000001)
* Maternal Mortality Ratio (MDG_0000000001)

Each dataset is fetched using streamed HTTP requests (memory-efficient) and filtered to include only records where ParentLocationCode = AFR.

Parallel fetching via ThreadPoolExecutor ensures efficiency.

B. **Transformation (Silver)**:
* The Bronze JSON data is parsed and loaded into SQLite (silver_clean).

* Standardized transformations are applied — renaming columns, removing nulls, and normalizing categorical variables (e.g., SEX_MLE → “Male”).

* Results are stored in a cleaned and enriched table (silver_transformed).

C. **Modeling (Gold)**:
* The transformed data is organized into a star-schema model:
* Dimensions: gold_dim_indicator, gold_dim_date, gold_dim_location
* Fact: gold_fact_indicator_values
* This structure supports fast analytics and visualization (e.g., Power BI, Tableau).

## 4. Key Technical Decisions & Optimizations


| Area                 | Design Choice                                  | Justification                                                          |
| -------------------- | ---------------------------------------------- | ---------------------------------------------------------------------- |
| **Architecture**     | Medallion (Bronze–Silver–Gold)                 | Clear data lineage, separation of concerns, and scalable ETL design.   |
| **API Ingestion**    | Streamed + Parallelized (`ThreadPoolExecutor`) | Efficiently handles large WHO API payloads without memory overflow.    |
| **Filtering**        | In-pipeline AFR region filter                  | Minimizes data volume and speeds up ingestion.                         |
| **Caching**          | Skip existing Bronze files                     | Prevents redundant API calls and accelerates local re-runs.            |
| **Logging**          | Timestamped run logs per execution             | Enables traceability and auditability.                                 |
| **Containerization** | Docker + Compose                               | Provides environment reproducibility and single-command deployment.    |
| **Data Storage**     | SQLite                                         | Lightweight, portable relational backend suitable for local ETL demos. |
| **Path Detection**   | Auto-detects local vs Docker runtime           | Makes pipeline fully portable without manual reconfiguration.          |


## 5. Containerization & Reproducibility
The entire environment is defined in the Dockerfile (Python 3.10-slim base image).
docker-compose.yml orchestrates:

* The container build and mount of persistent volumes (/data, /db, /logs).
* Execution of the full pipeline using the orchestrator.py

*Command to run:* **docker compose up --build**


## 6. Scalability Considerations

While designed for a lightweight assessment, this pipeline could easily scale by:

* Migrating from SQLite → PostgreSQL / Azure SQL or Azure Data Lake Gen 2/Snowflake, S3 for a datalake experience for concurrent access.
* Deploying ingestion and transformation steps to any cloud  orchestrator such as Airflow.
* Using Databricks Delta tables or Parquet for optimized I/O in larger datasets.
* Exposing the Gold layer (with star schemas) via Power BI/ Tableau Superset for self-service analytics.

## 7. Outcome

The pipeline executes successfully end-to-end, producing:

* 3 AFR-filtered WHO indicators in JSON (Bronze).
* Clean, relational tables in SQLite (Silver).
* Star-schema analytical tables (Gold).
* Execution logs confirming completion without errors.
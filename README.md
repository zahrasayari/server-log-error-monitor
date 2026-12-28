# Server Log Error Monitor

An ETL (Extract, Transform, Load) pipeline built with **Python (Pandas)** and **SQLite** to clean raw server logs, normalize the data into a relational database, and prepare it for error monitoring and analysis.

## Project Structure
```text
project6-server-log-error-monitor/
├── data/
│   ├── logdata.csv       # Raw server log dataset (ignored in Git)
│   └── data.db           # Generated SQLite database (ignored in Git)
├── src/
│   └── clean_and_load.py # ETL script for cleaning and loading logs
├── .gitignore
└── README.md
```

## ETL Pipeline (`src/clean_and_load.py`)

1. **Extract:** Reads raw server log entries from `data/logdata.csv`.
2. **Transform:**
   - Parses and standardizes timestamps (`timestamp_str` and `hour`).
   - Cleans and converts latency values (`time_taken_ms`) to numeric format.
   - Filters out invalid/missing critical records.
   - Flags error entries (`is_error`) for `ERROR` and `FATAL` log levels.
3. **Load (Normalized Schema):**
   - Loads unique services into a **`services`** lookup table.
   - Maps each log entry to its corresponding `service_id` foreign key and bulk-inserts records into the **`logs`** table in SQLite (`data.db`).

## Database Schema

- **`services`**: `service_id` (PK), `service_name` (UNIQUE)
- **`logs`**: `log_id` (PK, AUTOINCREMENT), `timestamp`, `hour`, `log_level`, `service_id` (FK), `message`, `request_id`, `user_name`, `client_ip`, `time_taken_ms`, `is_error`

## Visualizations

### Error Rate by Service
![Error Rate by Service](images/error_rate_by_service.png)

### Error Rate by Hour
![Error Rate by Hour](images/error_rate_by_hour.png)

## Key Findings
- **Service Performance:** `ServiceB` and `ServiceA` show very close error rates (~27.6%).
- **Peak Activity & Errors:** Most log volume occurred at hour `08` (81,094 logs, 27.85% error rate), followed by hour `09` (18,906 logs, 27.47% error rate).


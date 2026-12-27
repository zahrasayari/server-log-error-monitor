import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

DB_path= "E:/projects/project6-server-log-error-monitor/data.db"
conn=sqlite3.connect(DB_path)

query_error_by_service= """
SELECT
    s.service_name,
    COUNT(l.log_id) AS total_logs,
    SUM(l.is_error) AS total_errors,
    ROUND(100.0*SUM(l.is_error)/COUNT(l.log_id), 2) AS error_rate_percent
FROM logs l
JOIN services s ON l.service_id = s.service_id
GROUP BY s.service_name
ORDER BY error_rate_percent DESC;
"""
df_services= pd.read_sql_query(query_error_by_service, conn)
print("___Error Rate by Service___")
print(df_services)

query_error_by_hour= """
SELECT
strftime('%H', timestamp) AS hour,
COUNT(log_id) AS total_logs,
SUM(is_error) AS total_errors,
ROUND(100.0 * SUM(is_error) / COUNT(log_id), 2) AS error_rate_percent
FROM logs 
GROUP BY hour
ORDER BY error_rate_percent DESC;
"""
df_hours = pd.read_sql_query(query_error_by_hour, conn)
print("\n--- Error Rate by Hour ---")
print(df_hours)


conn.close()
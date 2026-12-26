import os
import sqlite3
import pandas as pd

df= pd.read_csv("E:/projects/project6-server-log-error-monitor/data/logdata.csv")
if "Unnamed: 0" in df.columns:
    df= df.drop(columns=["Unnamed: 0"])
df["Timestamp"]=pd.to_datetime(df["Timestamp"], errors="coerce")
df["time_taken_ms"]=(
    df["TimeTaken"].astype(str).str.replace("ms", "", regex=False).str.strip()
)
df["time_taken_ms"]= pd.to_numeric(df["time_taken_ms"], errors="coerce")
df=df.dropna(subset=["Timestamp", "time_taken_ms", "Service", "LogLevel"])
df=df.drop_duplicates()
df["is_error"]= df["LogLevel"].isin(["ERROR", "FATAL"]).astype(int)
df["hour"]=df["Timestamp"].dt.hour
df["timestamp_str"]=df["Timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S.%f")

conn= sqlite3.connect("E:/projects/project6-server-log-error-monitor/data.db")
cur= conn.cursor()
cur.executescript("""
DROP TABLE IF EXISTS logs;
DROP TABLE IF EXISTS services;

CREATE TABLE services(
    service_id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name TEXT UNIQUE NOT NULL
);
CREATE TABLE logs (
log_id INTEGER PRIMARY KEY AUTOINCREMENT,
timestamp TEXT NOT NULL,
hour INTEGER NOT NULL,
log_level TEXT NOT NULL,
service_id INTEGER NOT NULL,
message TEXT,
request_id TEXT,
user_name TEXT,
client_ip TEXT,
time_taken_ms REAL NOT NULL,
is_error INTEGER NOT NULL,
FOREIGN KEY (service_id) REFERENCES services (service_id)
);
""")
unique_services= sorted(df["Service"].unique())
cur.executemany(
    "INSERT INTO services (service_name) VALUES (?)",
    [(s,) for s in unique_services],
)
service_map= dict(cur.execute("SELECT service_name, service_id FROM services").fetchall())
df["service_id"]= df["Service"].map(service_map)

logs_to_list= df[
    [
        "timestamp_str",
        "hour",
        "LogLevel",
        "service_id",
        "Message",
        "RequestID",
        "User",
        "ClientIP",
        "time_taken_ms",
        "is_error",
    ]
].values.tolist()

cur.executemany(
    """
    INSERT INTO logs(
        timestamp, hour, log_level, service_id, message,
        request_id, user_name, client_ip, time_taken_ms, is_error
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    logs_to_list,
)
conn.commit()
conn.close()

print(f"Success! Loaded {len(logs_to_list)} cleaned logs into data/server_logs.db")
print(f"Services found: {unique_services}")
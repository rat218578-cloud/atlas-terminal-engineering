import os
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parents[3] / "data" / "terminal.db"

def db_path() -> Path:
    return Path(os.environ.get("TERMINAL_DB_PATH", str(DEFAULT_DB)))

def connect() -> sqlite3.Connection:
    path = db_path(); path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path); conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db() -> None:
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS provider (
          id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
          documentation_url TEXT, license_status TEXT NOT NULL DEFAULT 'unreviewed',
          enabled INTEGER NOT NULL DEFAULT 0 CHECK(enabled IN (0,1)),
          attribution TEXT, auth_method TEXT, rate_limit TEXT, coverage TEXT,
          update_cadence TEXT, retention_policy TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS company (id TEXT PRIMARY KEY, legal_name TEXT NOT NULL, country_code TEXT, source_id TEXT, retrieved_at TEXT);
        CREATE TABLE IF NOT EXISTS company_identifier (
          id TEXT PRIMARY KEY, company_id TEXT NOT NULL, identifier_type TEXT NOT NULL,
          identifier_value TEXT NOT NULL, country_code TEXT NOT NULL, source_id TEXT,
          retrieved_at TEXT, valid_from TEXT, valid_to TEXT,
          FOREIGN KEY(company_id) REFERENCES company(id) ON DELETE CASCADE,
          UNIQUE(identifier_type,identifier_value,country_code)
        );
        CREATE TABLE IF NOT EXISTS instrument (id TEXT PRIMARY KEY, symbol TEXT NOT NULL, exchange_mic TEXT, instrument_type TEXT, currency TEXT, source_id TEXT);
        CREATE TABLE IF NOT EXISTS economic_event (
          id TEXT PRIMARY KEY, country_code TEXT NOT NULL, event_name TEXT NOT NULL, period TEXT,
          event_time TEXT, importance TEXT, previous_value TEXT, forecast_value TEXT, actual_value TEXT,
          unit TEXT, currency TEXT, source_id TEXT NOT NULL, retrieved_at TEXT NOT NULL, revision TEXT,
          FOREIGN KEY(source_id) REFERENCES provider(id)
        );
        CREATE TABLE IF NOT EXISTS ingestion_run (id TEXT PRIMARY KEY, provider_id TEXT NOT NULL, started_at TEXT NOT NULL, finished_at TEXT, status TEXT NOT NULL, records_read INTEGER DEFAULT 0, records_written INTEGER DEFAULT 0, error_summary TEXT, FOREIGN KEY(provider_id) REFERENCES provider(id));
        CREATE TABLE IF NOT EXISTS series_metadata (
          series_code INTEGER PRIMARY KEY, series_name TEXT NOT NULL, frequency TEXT,
          series_status TEXT NOT NULL, provider_id TEXT NOT NULL, metadata_json TEXT NOT NULL,
          updated_at TEXT NOT NULL, FOREIGN KEY(provider_id) REFERENCES provider(id)
        );
        CREATE TABLE IF NOT EXISTS series_observation (
          series_code INTEGER NOT NULL, observation_date TEXT NOT NULL, value REAL NOT NULL,
          source_id TEXT NOT NULL, retrieved_at TEXT NOT NULL, source_url TEXT NOT NULL,
          run_id TEXT, content_hash TEXT NOT NULL,
          PRIMARY KEY(series_code,observation_date,source_id),
          FOREIGN KEY(source_id) REFERENCES provider(id),
          FOREIGN KEY(run_id) REFERENCES ingestion_run(id)
        );
        CREATE TABLE IF NOT EXISTS data_lineage (
          id TEXT PRIMARY KEY, run_id TEXT NOT NULL, provider_id TEXT NOT NULL,
          dataset_key TEXT NOT NULL, source_url TEXT NOT NULL, retrieved_at TEXT NOT NULL,
          records_read INTEGER NOT NULL, records_written INTEGER NOT NULL, sha256 TEXT NOT NULL,
          FOREIGN KEY(run_id) REFERENCES ingestion_run(id),
          FOREIGN KEY(provider_id) REFERENCES provider(id)
        );
        CREATE INDEX IF NOT EXISTS idx_series_date ON series_observation(series_code,observation_date);
        CREATE INDEX IF NOT EXISTS idx_event_country_time ON economic_event(country_code,event_time);
        CREATE INDEX IF NOT EXISTS idx_company_name ON company(legal_name);
        CREATE INDEX IF NOT EXISTS idx_company_identifier_value ON company_identifier(country_code,identifier_type,identifier_value);
        CREATE INDEX IF NOT EXISTS idx_instrument_symbol ON instrument(symbol);
        """)
        # Forward-only SQLite migration for databases created by earlier MVP builds.
        provider_columns = {row[1] for row in conn.execute("PRAGMA table_info(provider)")}
        provider_migrations = {
            "attribution": "TEXT", "auth_method": "TEXT", "rate_limit": "TEXT",
            "coverage": "TEXT", "update_cadence": "TEXT", "retention_policy": "TEXT"
        }
        for column, sql_type in provider_migrations.items():
            if column not in provider_columns:
                conn.execute("ALTER TABLE provider ADD COLUMN " + column + " " + sql_type)
        conn.execute(
            "INSERT OR IGNORE INTO provider(id,name,category,documentation_url,license_status,enabled,attribution,auth_method,rate_limit,coverage,update_cadence,retention_policy) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            ("bcb_sgs","Banco Central do Brasil — SGS","official macroeconomic data","https://dadosabertos.bcb.gov.br/","unreviewed",0,"Atribuição: Banco Central do Brasil","none","Best-effort; no numeric limit published","Brazil; coverage varies by series","Per series as published","Review dataset license before storage or redistribution")
        )

"""Persistent, auditable ingestion routines. No provider is enabled by this module."""
from datetime import datetime, timezone
from hashlib import sha256
import json, uuid
from .db import connect
from .providers import ProviderMetadata, assert_provider_eligible
from .providers.bcb_odata import fetch_sgs_series

PROVIDER_ID = "bcb_sgs"

def ingest_bcb_series(series_code: int, start_date: str, end_date: str) -> dict:
    with connect() as conn:
        row = conn.execute("SELECT * FROM provider WHERE id=?", (PROVIDER_ID,)).fetchone()
    if row is None: raise LookupError("BCB SGS provider is not registered")
    metadata = ProviderMetadata(row["id"], row["name"], row["documentation_url"] or "", row["license_status"], "BR", "economic time series", row["attribution"] or "", "review required", "local storage only", "review required", row["auth_method"] or "unknown", row["rate_limit"] or "unknown", row["coverage"] or "unknown", row["update_cadence"] or "unknown", row["retention_policy"] or "unknown")
    assert_provider_eligible(metadata, bool(row["enabled"]))
    run_id = uuid.uuid4().hex; started = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        conn.execute("INSERT INTO ingestion_run(id,provider_id,started_at,status) VALUES(?,?,?,?)", (run_id, PROVIDER_ID, started, "running"))
    try:
        payload = fetch_sgs_series(series_code, start_date, end_date)
        points = payload["points"]
        canonical = json.dumps(points, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        digest = sha256(canonical).hexdigest(); finished = datetime.now(timezone.utc).isoformat()
        meta_json = json.dumps({"series_code":series_code,"series_name":payload.get("series_name"),"frequency":payload.get("frequency"),"series_status":payload.get("series_status")}, ensure_ascii=False, sort_keys=True)
        with connect() as conn:
            existing = 0
            for point in points:
                existing += conn.execute("SELECT COUNT(*) FROM series_observation WHERE series_code=? AND observation_date=? AND source_id=?", (series_code, point["date"], PROVIDER_ID)).fetchone()[0]
            conn.execute("INSERT INTO series_metadata(series_code,series_name,frequency,series_status,provider_id,metadata_json,updated_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(series_code) DO UPDATE SET series_name=excluded.series_name,frequency=excluded.frequency,series_status=excluded.series_status,metadata_json=excluded.metadata_json,updated_at=excluded.updated_at", (series_code,payload.get("series_name") or f"SGS {series_code}",payload.get("frequency"),payload.get("series_status") or "unknown",PROVIDER_ID,meta_json,finished))
            for point in points:
                conn.execute("INSERT INTO series_observation(series_code,observation_date,value,source_id,retrieved_at,source_url,run_id,content_hash) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(series_code,observation_date,source_id) DO UPDATE SET value=excluded.value,retrieved_at=excluded.retrieved_at,source_url=excluded.source_url,run_id=excluded.run_id,content_hash=excluded.content_hash", (series_code,point["date"],point["value"],PROVIDER_ID,payload["retrieved_at"],payload["source_url"],run_id,digest))
            conn.execute("UPDATE ingestion_run SET finished_at=?,status='success',records_read=?,records_written=? WHERE id=?", (finished,len(points),len(points),run_id))
            conn.execute("INSERT INTO data_lineage(id,run_id,provider_id,dataset_key,source_url,retrieved_at,records_read,records_written,sha256) VALUES(?,?,?,?,?,?,?,?,?)", (uuid.uuid4().hex,run_id,PROVIDER_ID,f"SGS:{series_code}",payload["source_url"],payload["retrieved_at"],len(points),len(points),digest))
        return {"run_id":run_id,"status":"success","series_code":series_code,"records_read":len(points),"records_written":len(points),"records_inserted":len(points)-existing,"records_updated":existing,"sha256":digest,"source_url":payload["source_url"],"retrieved_at":payload["retrieved_at"]}
    except Exception as exc:
        finished = datetime.now(timezone.utc).isoformat()
        with connect() as conn: conn.execute("UPDATE ingestion_run SET finished_at=?,status='failed',error_summary=? WHERE id=?", (finished,f"{type(exc).__name__}: {str(exc)[:500]}",run_id))
        raise

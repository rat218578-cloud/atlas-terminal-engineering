from contextlib import asynccontextmanager
from pathlib import Path
import sys
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .db import connect, init_db
from .schemas import HealthResponse, ProviderResponse, EconomicEventResponse

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(); yield

app = FastAPI(title="Independent Terminal API", version="0.3.0", lifespan=lifespan, description="Local-first terminal using authorized and attributed data sources.")

@app.get("/api/v1/health", response_model=HealthResponse)
def health():
    try:
        with connect() as conn: conn.execute("SELECT 1")
        return HealthResponse(status="ok", database="ok")
    except Exception:
        return HealthResponse(status="degraded", database="error")

@app.get("/api/v1/providers", response_model=list[ProviderResponse])
def providers():
    with connect() as conn:
        rows=conn.execute("SELECT id,name,category,documentation_url,license_status,enabled FROM provider ORDER BY name").fetchall()
    return [dict(r) | {"enabled":bool(r["enabled"])} for r in rows]

@app.get("/api/v1/calendar", response_model=list[EconomicEventResponse])
def calendar(country: str|None=None, start: str|None=None, end: str|None=None, limit: int=Query(100,ge=1,le=500)):
    sql="SELECT * FROM economic_event WHERE 1=1"; args=[]
    if country: sql+=" AND country_code=?"; args.append(country.upper())
    if start: sql+=" AND event_time>=?"; args.append(start)
    if end: sql+=" AND event_time<=?"; args.append(end)
    sql+=" ORDER BY event_time LIMIT ?"; args.append(limit)
    with connect() as conn: rows=conn.execute(sql,args).fetchall()
    return [dict(r) for r in rows]

@app.get("/api/v1/search")
def search(q: str=Query(min_length=1,max_length=120), limit: int=Query(20,ge=1,le=100)):
    term=f"%{q.strip()}%"
    with connect() as conn:
        companies=conn.execute("SELECT id,legal_name AS name,country_code AS jurisdiction,'company' AS type,source_id FROM company WHERE legal_name LIKE ? LIMIT ?",(term,limit)).fetchall()
        instruments=conn.execute("SELECT id,symbol AS name,exchange_mic AS jurisdiction,'instrument' AS type,source_id FROM instrument WHERE symbol LIKE ? LIMIT ?",(term,limit)).fetchall()
    results=[dict(r) for r in companies]+[dict(r) for r in instruments]
    return {"query":q,"results":results,"count":len(results)}

@app.get("/api/v1/ingestion/runs")
def ingestion_runs(limit: int=Query(50,ge=1,le=200)):
    with connect() as conn: rows=conn.execute("SELECT * FROM ingestion_run ORDER BY started_at DESC LIMIT ?",(limit,)).fetchall()
    return [dict(r) for r in rows]

@app.get("/api/v1/companies")
def company_catalog(q: str = "", country: str | None = None, limit: int = Query(100, ge=1, le=500)):
    sql = "SELECT id,legal_name,country_code,source_id,retrieved_at FROM company WHERE 1=1"
    args = []
    if q.strip():
        sql += " AND legal_name LIKE ?"; args.append("%" + q.strip() + "%")
    if country:
        sql += " AND country_code=?"; args.append(country.upper())
    sql += " ORDER BY legal_name LIMIT ?"; args.append(limit)
    with connect() as conn: rows = conn.execute(sql, args).fetchall()
    return [dict(r) for r in rows]

@app.get("/api/v1/companies/{company_id}")
def company_detail(company_id: str):
    with connect() as conn:
        row=conn.execute("SELECT * FROM company WHERE id=?",(company_id,)).fetchone()
        if row is None: raise HTTPException(404,"Company not found")
        identifiers=conn.execute("SELECT identifier_type,identifier_value,country_code,source_id,retrieved_at,valid_from,valid_to FROM company_identifier WHERE company_id=? ORDER BY identifier_type",(company_id,)).fetchall()
    return dict(row) | {"identifiers":[dict(x) for x in identifiers]}

@app.get("/api/v1/instruments/{instrument_id}")
def instrument_detail(instrument_id: str):
    with connect() as conn: row=conn.execute("SELECT * FROM instrument WHERE id=?",(instrument_id,)).fetchone()
    if row is None: raise HTTPException(404,"Instrument not found")
    return dict(row)



@app.get("/api/v1/series/bcb/sgs/catalog")
def bcb_sgs_catalog(q: str = "", limit: int = Query(30, ge=1, le=100)):
    from .providers.bcb_odata import search_sgs_catalog
    try: return search_sgs_catalog(q, limit)
    except ValueError as exc: raise HTTPException(422, str(exc))
    except Exception as exc: raise HTTPException(502, f"BCB SGS catalogue error: {type(exc).__name__}")

@app.get("/api/v1/series/bcb/sgs/{series_code}")
def bcb_sgs_series(series_code: int, start_date: str, end_date: str):
    from datetime import date
    from .providers.bcb_odata import fetch_sgs_series
    try:
        start=date.fromisoformat(start_date); end=date.fromisoformat(end_date)
        if end < start: raise ValueError("end_date must be on or after start_date")
        if (end-start).days > 3660: raise ValueError("date range cannot exceed 10 years")
        return fetch_sgs_series(series_code, start_date, end_date)
    except ValueError as exc: raise HTTPException(422,str(exc))
    except Exception as exc: raise HTTPException(502,f"BCB SGS provider error: {type(exc).__name__}")

# Optional production UI bundle. Resolve correctly in source and PyInstaller one-file layouts.
import sys
_module_path = Path(__file__).resolve()
_candidates = [
    _module_path.parents[3] / "apps" / "web" / "dist",
    _module_path.parents[1] / "apps" / "web" / "dist",
    Path(getattr(sys, "_MEIPASS", _module_path.parent)) / "apps" / "web" / "dist",
]
WEB_DIST = next((candidate for candidate in _candidates if (candidate / "index.html").exists()), _candidates[0])
if WEB_DIST.exists():
    @app.get("/", include_in_schema=False)
    def workstation_home():
        return FileResponse(WEB_DIST / "index.html")
    if (WEB_DIST / "assets").exists():
        app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="workstation-assets")



@app.post("/api/v1/ingestion/bcb/sgs/{series_code}")
def ingest_bcb_sgs(series_code: int, start_date: str, end_date: str):
    from .ingestion import ingest_bcb_series
    from datetime import date
    try:
        start=date.fromisoformat(start_date); end=date.fromisoformat(end_date)
        if end < start: raise ValueError("end_date must be on or after start_date")
        if (end-start).days > 3660: raise ValueError("date range cannot exceed 10 years")
        return ingest_bcb_series(series_code,start_date,end_date)
    except PermissionError as exc: raise HTTPException(403,str(exc))
    except LookupError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))
    except Exception as exc: raise HTTPException(502,f"BCB ingestion failed: {type(exc).__name__}")

@app.get("/api/v1/series/bcb/sgs/{series_code}/stored")
def stored_bcb_series(series_code: int, start_date: str | None = None, end_date: str | None = None, limit: int = Query(500,ge=1,le=5000)):
    sql="SELECT series_code,observation_date AS date,value,source_id,retrieved_at,source_url,run_id,content_hash FROM series_observation WHERE series_code=?"; args=[series_code]
    if start_date: sql += " AND observation_date>=?"; args.append(start_date)
    if end_date: sql += " AND observation_date<=?"; args.append(end_date)
    sql += " ORDER BY observation_date LIMIT ?"; args.append(limit)
    with connect() as conn:
        meta=conn.execute("SELECT * FROM series_metadata WHERE series_code=?",(series_code,)).fetchone()
        rows=conn.execute(sql,args).fetchall()
    return {"series":dict(meta) if meta else None,"points":[dict(r) for r in rows],"count":len(rows)}

@app.get("/api/v1/series/bcb/sgs/{series_code}/lineage")
def bcb_series_lineage(series_code: int, limit: int = Query(50,ge=1,le=500)):
    with connect() as conn:
        rows=conn.execute("SELECT * FROM data_lineage WHERE dataset_key=? ORDER BY retrieved_at DESC LIMIT ?",(f"SGS:{series_code}",limit)).fetchall()
    return [dict(r) for r in rows]

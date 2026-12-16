"""Read-only adapter for the Banco Central do Brasil SGS OData API."""
from datetime import date, datetime
from urllib.parse import quote
from typing import Any
import requests

BASE_URL = "https://www3.bcb.gov.br/sgspub/rest/odata"
class ProviderError(RuntimeError):
    pass

def _get_json(path: str, query: str, timeout: int) -> dict[str, Any]:
    # Keep the OData system-option dollar sign literal; the BCB gateway rejects %24filter.
    url = BASE_URL + "/" + path + ("?" + query if query else "")
    try:
        response = requests.get(url, timeout=timeout, headers={"Accept":"application/json"})
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise ProviderError(f"BCB SGS OData request failed: {type(exc).__name__}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("value"), list):
        raise ProviderError("Unexpected BCB SGS OData response shape")
    return payload

def fetch_sgs_series(series_code: int, start_date: str, end_date: str, timeout: int = 25) -> dict[str, Any]:
    start = date.fromisoformat(start_date); end = date.fromisoformat(end_date)
    if series_code < 1: raise ValueError("series_code must be positive")
    if end < start: raise ValueError("end_date must be on or after start_date")
    if (end-start).days > 3660: raise ValueError("date range cannot exceed 10 years")
    # Validate the series against the official catalog before requesting observations.
    meta_filter = quote(f"Codigo eq {series_code}", safe="()=<>-.:")
    metadata = _get_json("Series", "$filter="+meta_filter, timeout)
    matches = [x for x in metadata["value"] if int(x.get("Codigo",-1)) == series_code]
    if not matches: raise ProviderError(f"BCB SGS series {series_code} was not found in the official catalog")
    meta = matches[0]
    if meta.get("Situacao") != "Ativa": raise ProviderError(f"BCB SGS series {series_code} is not active")
    expr = f"CodigoSerie eq {series_code} and Data ge {start.isoformat()} and Data le {end.isoformat()}"
    query = "$filter="+quote(expr,safe="()=<>-.:")+"&$orderby=Data%20asc&$top=5000"
    payload = _get_json("Valores",query,timeout)
    points=[]
    for item in payload["value"]:
        try:
            if int(item["CodigoSerie"]) != series_code: raise ValueError("series mismatch")
            observed=date.fromisoformat(item["Data"])
            value=float(item["Valor"])
            if start <= observed <= end: points.append({"date":observed.isoformat(),"value":value})
        except (KeyError,TypeError,ValueError) as exc:
            raise ProviderError("Invalid observation returned by BCB SGS OData") from exc
    points.sort(key=lambda p:p["date"])
    return {
        "provider":"Banco Central do Brasil — SGS (OData)",
        "series_code":series_code,"series_name":meta.get("Nome"),
        "frequency":meta.get("Periodicidade"),"series_status":meta.get("Situacao"),
        "source_url":BASE_URL+"/Valores?"+query,
        "retrieved_at":datetime.now().astimezone().isoformat(),
        "unit":None,"points":points,"count":len(points)
    }


def search_sgs_catalog(term: str, limit: int = 20, timeout: int = 25) -> dict[str, Any]:
    if not term.strip(): raise ValueError("search term is required")
    if not 1 <= limit <= 100: raise ValueError("limit must be between 1 and 100")
    from urllib.parse import quote
    text = term.strip().replace("'", "''")
    expr = f"contains(tolower(Nome),tolower('{text}'))"
    query = "$filter=" + quote(expr, safe="()=<>-.:,'") + f"&$top={limit}"
    payload = _get_json("Series", query, timeout)
    return {"provider":"Banco Central do Brasil — SGS OData", "source_url":BASE_URL+"/Series?"+query, "retrieved_at":datetime.now().astimezone().isoformat(), "series":payload["value"], "count":len(payload["value"])}

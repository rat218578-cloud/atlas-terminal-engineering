from pydantic import BaseModel

class HealthResponse(BaseModel):
    status: str
    database: str
    mode: str = "local-first"

class ProviderResponse(BaseModel):
    id: str; name: str; category: str
    documentation_url: str|None=None
    license_status: str; enabled: bool

class EconomicEventResponse(BaseModel):
    id: str; country_code: str; event_name: str
    period: str|None=None; event_time: str|None=None; importance: str|None=None
    previous_value: str|None=None; forecast_value: str|None=None; actual_value: str|None=None
    unit: str|None=None; currency: str|None=None; source_id: str; retrieved_at: str; revision: str|None=None

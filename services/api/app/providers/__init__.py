from dataclasses import dataclass
@dataclass(frozen=True)
class ProviderMetadata:
    id: str
    name: str
    documentation_url: str
    license_status: str
    jurisdiction: str
    data_categories: str
    attribution: str
    redistribution: str
    storage: str
    commercial_use: str
    auth_method: str = "unknown"
    rate_limit: str = "unknown"
    coverage: str = "unknown"
    update_cadence: str = "unknown"
    retention_policy: str = "unknown"
def assert_provider_eligible(metadata: ProviderMetadata, enabled: bool) -> None:
    if metadata.license_status != "approved": raise PermissionError("Provider terms must be reviewed and approved")
    if not enabled: raise PermissionError("Provider is disabled")
from . import bcb_odata, bcb_sgs

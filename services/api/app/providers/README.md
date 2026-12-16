# Provider adapters

## Banco Central do Brasil — SGS OData

Canonical implementation: `bcb_odata.py`. The adapter validates the requested series against the official `Series` entity set, checks that the series is active, then reads `Valores` with `CodigoSerie` and ISO date filters. It normalizes observations to `{date, value}` and preserves series name, frequency, status, source URL and retrieval timestamp. Unit remains null until a verified mapping is available. It rejects date ranges longer than ten years.

Official API base: `https://www3.bcb.gov.br/sgspub/rest/odata`
OpenAPI contract: `https://www3.bcb.gov.br/sgspub/rest/openapi.yaml`
Entity sets: `Series`, `Valores`
Announcement: Comunicado BCB 46.468/2026; new OData available 2026-12-15. The older automated SOAP service is scheduled to end 2027-01-15.

# BCB SGS — OData adapter

Status: OData read adapter implemented and live-validated on 2026-12-16.

The Banco Central do Brasil communicated that the new SGS OData service became available on 2026-12-15. The legacy SOAP service is scheduled to remain available through 2027-01-15. The project now uses OData rather than depending on the legacy JSON REST route.

Base: https://www3.bcb.gov.br/sgspub/rest/odata
Metadata: GET /$metadata
Series catalog: GET /Series?$filter=Codigo eq 432
Observations: GET /Valores?$filter=CodigoSerie eq 432 and Data ge 2026-01-01 and Data le 2026-12-16
API description: https://www3.bcb.gov.br/sgspub/rest/openapi.yaml
Swagger UI: https://www3.bcb.gov.br/sgspub/rest/odata-docs

Gateway compatibility: keep the OData system option dollar sign literal. The BCB gateway accepted a literal $filter but rejected requests where Requests encoded the dollar sign as %24filter. The adapter constructs the query string explicitly and percent-encodes the filter expression while preserving $filter.

The adapter validates the series against the official catalog, rejects inactive series, applies an inclusive date window, sorts observations, and returns source URL, retrieval timestamp, series name and periodicity. It does not persist values or invent missing observations.

Live validation (120-day window):
- SGS 432 — Taxa de juros - Meta Selic definida pelo Copom, daily; 121 observations; latest 13.75 on 2026-12-16.
- SGS 433 — Índice nacional de preços ao consumidor-amplo (IPCA), monthly; 3 observations; latest 0.36 on 2026-11-01.

License governance: the provider is registered as unreviewed and disabled for scheduled ingestion until the specific dataset license and redistribution terms are reviewed. Read-only API preview is not a blanket license grant. Check the individual dataset before storing or redistributing it.

The previous bcb_sgs.py adapter is retained as a historical/legacy implementation. API routes use bcb_odata.py.

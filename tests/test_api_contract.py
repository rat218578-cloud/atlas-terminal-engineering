import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import init_db, connect

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TERMINAL_DB_PATH", str(tmp_path/"test.db"))
    init_db()
    with TestClient(app) as c: yield c

def test_health_and_empty_catalogs(client):
    assert client.get("/api/v1/health").json()["status"] == "ok"
    assert len(client.get("/api/v1/providers").json()) == 1
    assert client.get("/api/v1/providers").json()[0]["enabled"] is False
    assert client.get("/api/v1/calendar").json() == []
    assert client.get("/api/v1/ingestion/runs").json() == []

def test_search_and_filters(client):
    with connect() as conn:
        conn.execute("INSERT INTO company(id,legal_name,country_code) VALUES('c1','Empresa Exemplo','BR')")
        conn.execute("INSERT INTO instrument(id,symbol,exchange_mic) VALUES('i1','ABCD3','BVMF')")
    a=client.get('/api/v1/search',params={'q':'ABCD'}).json()
    assert a['count']==1 and a['results'][0]['type']=='instrument'
    assert client.get('/api/v1/search',params={'q':'Empresa'}).json()['count']==1

def test_not_found_details(client):
    assert client.get('/api/v1/companies/nope').status_code==404
    assert client.get('/api/v1/instruments/nope').status_code==404

def test_provider_license_gate():
    from app.providers import ProviderMetadata, assert_provider_eligible
    meta=ProviderMetadata('x','X','https://example.invalid','unreviewed','X','none','unknown','unknown','unknown','unknown')
    with pytest.raises(PermissionError): assert_provider_eligible(meta, True)
    approved=ProviderMetadata('x','X','https://example.invalid','approved','X','none','unknown','unknown','unknown','unknown')
    with pytest.raises(PermissionError): assert_provider_eligible(approved, False)

def test_bcb_odata_normalization(monkeypatch):
    from app.providers import bcb_odata
    calls=[]
    def fake_get_json(path, query, timeout):
        calls.append((path,query))
        if path=='Series': return {'value':[{'Codigo':432,'Situacao':'Ativa','Nome':'Meta Selic','Periodicidade':'Diária'}]}
        return {'value':[{'CodigoSerie':432,'Data':'2026-12-15','DataFim':None,'Valor':13.75}]}
    monkeypatch.setattr(bcb_odata,'_get_json',fake_get_json)
    result=bcb_odata.fetch_sgs_series(432,'2026-12-01','2026-12-16')
    assert result['series_name']=='Meta Selic'
    assert result['points']==[{'date':'2026-12-15','value':13.75}]
    assert [x[0] for x in calls]==['Series','Valores']

def test_bcb_odata_rejects_invalid_series(monkeypatch):
    from app.providers import bcb_odata
    monkeypatch.setattr(bcb_odata,'_get_json',lambda *a,**k:{'value':[]})
    with pytest.raises(bcb_odata.ProviderError): bcb_odata.fetch_sgs_series(999999,'2026-12-01','2026-12-02')

def test_bcb_route_validates_date_range(client):
    assert client.get('/api/v1/series/bcb/sgs/432',params={'start_date':'2026-12-03','end_date':'2026-12-01'}).status_code==422

def test_bcb_route_returns_data(client,monkeypatch):
    from app.providers import bcb_odata
    monkeypatch.setattr(bcb_odata,'fetch_sgs_series',lambda code,start,end:{'provider':'BCB SGS OData','series_code':code,'source_url':'https://www3.bcb.gov.br/test','retrieved_at':'2026-12-15T12:00:00-03:00','unit':None,'points':[{'date':'2026-12-15','value':13.75}],'count':1})
    r=client.get('/api/v1/series/bcb/sgs/432',params={'start_date':'2026-12-01','end_date':'2026-12-15'})
    assert r.status_code==200 and r.json()['points'][0]['value']==13.75

def test_workstation_bundle_is_served(client):
    from app.main import WEB_DIST
    if WEB_DIST.exists():
        r=client.get('/')
        assert r.status_code==200 and 'ATLAS Financial Workstation' in r.text

def test_bcb_catalog_route(client,monkeypatch):
    from app.providers import bcb_odata
    monkeypatch.setattr(bcb_odata,'search_sgs_catalog',lambda q,limit:{'source_url':'https://www3.bcb.gov.br/test','retrieved_at':'2026-12-15T12:00:00-03:00','series':[{'Codigo':432,'Nome':'Meta Selic'}],'count':1})
    r=client.get('/api/v1/series/bcb/sgs/catalog',params={'q':'selic'})
    assert r.status_code==200 and r.json()['series'][0]['Codigo']==432


def test_company_catalog_and_jurisdiction_identifiers(client):
    with connect() as conn:
        conn.execute("INSERT INTO company(id,legal_name,country_code,source_id,retrieved_at) VALUES('br-1','Companhia de Teste','BR','official-fixture','2026-12-15T10:00:00Z')")
        conn.execute("INSERT INTO company_identifier(id,company_id,identifier_type,identifier_value,country_code,source_id,retrieved_at) VALUES('id-1','br-1','CNPJ','00000000000191','BR','official-fixture','2026-12-15T10:00:00Z')")
    catalog=client.get('/api/v1/companies',params={'country':'BR'}).json()
    assert len(catalog)==1 and catalog[0]['legal_name']=='Companhia de Teste'
    detail=client.get('/api/v1/companies/br-1').json()
    assert detail['identifiers'][0]['identifier_type']=='CNPJ'
    assert detail['identifiers'][0]['country_code']=='BR'


def test_workstation_static_assets_are_served(client):
    import re
    html=client.get('/').text
    match=re.search(r'src="([^"]+\.js)"',html)
    assert match is not None
    asset=client.get(match.group(1))
    assert asset.status_code==200 and len(asset.content)>10000


def test_persistent_ingestion_blocked_until_approved(client):
    r=client.post('/api/v1/ingestion/bcb/sgs/432',params={'start_date':'2026-12-01','end_date':'2026-12-02'})
    assert r.status_code==403
    assert 'reviewed and approved' in r.json()['detail']

def test_persistent_ingestion_is_idempotent_and_audited(client,monkeypatch):
    from app import ingestion
    with connect() as conn:
        conn.execute("UPDATE provider SET license_status='approved',enabled=1 WHERE id='bcb_sgs'")
    monkeypatch.setattr(ingestion,'fetch_sgs_series',lambda code,start,end:{
        'provider':'Banco Central do Brasil — SGS (OData)','series_code':code,
        'series_name':'Meta Selic','frequency':'Diária','series_status':'Ativa',
        'source_url':'https://www3.bcb.gov.br/test','retrieved_at':'2026-12-15T12:00:00-03:00',
        'unit':None,'points':[{'date':'2026-12-01','value':13.75},{'date':'2026-12-02','value':13.75}],'count':2})
    params={'start_date':'2026-12-01','end_date':'2026-12-02'}
    first=client.post('/api/v1/ingestion/bcb/sgs/432',params=params)
    second=client.post('/api/v1/ingestion/bcb/sgs/432',params=params)
    assert first.status_code==200 and first.json()['records_inserted']==2
    assert second.status_code==200 and second.json()['records_inserted']==0 and second.json()['records_updated']==2
    stored=client.get('/api/v1/series/bcb/sgs/432/stored').json()
    assert stored['count']==2 and stored['series']['series_name']=='Meta Selic'
    lineage=client.get('/api/v1/series/bcb/sgs/432/lineage').json()
    assert len(lineage)==2 and all(len(x['sha256'])==64 for x in lineage)

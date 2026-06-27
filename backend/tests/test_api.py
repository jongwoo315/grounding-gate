from fastapi.testclient import TestClient

from grounding_gate_backend.app import app

client = TestClient(app)


def test_health():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}


def test_dashboard_payload():
    response = client.get('/api/dashboard')
    assert response.status_code == 200
    payload = response.json()
    assert payload['overview']['project'] == 'Grounding Gate'
    assert payload['overview']['evaluation_cases'] == 4
    assert len(payload['evaluations']) == 4
    failure_types = {result['failure_type'] for result in payload['evaluations']}
    assert {'context_construction', 'grounding', 'retrieval', 'pass'} <= failure_types

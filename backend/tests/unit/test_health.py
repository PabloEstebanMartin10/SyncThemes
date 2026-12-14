import json

from fastapi.testclient import TestClient

from syncthemes.api.main import app


def test_health():
    cliente = TestClient(app)

    respuesta = cliente.get("/api/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == json.loads('{"status":"Ok"}')

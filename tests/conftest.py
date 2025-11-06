# tests/conftest.py
import os
import pytest
import httpx
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def _test_env():
    # Contexte de test si ton code lit des variables d'env
    os.environ.setdefault("APP_ENV", "test")


@pytest.fixture
def client():
    # Client de test FastAPI (sync) pour taper les endpoints
    with TestClient(app) as c:
        yield c


@pytest.fixture
def install_async_mock(monkeypatch):
    """
    Patch httpx.AsyncClient pour forcer l'utilisation d'un MockTransport.
    Usage dans un test :
        def handler(request: httpx.Request) -> httpx.Response: ...
        install_async_mock(handler)
    """
    def _install(handler):
        transport = httpx.MockTransport(handler)

        class PatchedAsyncClient(httpx.AsyncClient):
            def __init__(self, *args, **kwargs):
                # injecte notre transport de mock
                kwargs["transport"] = transport
                # réutilise les mêmes options que le code (verify=False/trust_env=False)
                return super().__init__(*args, **kwargs)

        # Remplace la classe httpx.AsyncClient par notre version qui injecte le transport
        monkeypatch.setattr(httpx, "AsyncClient", PatchedAsyncClient)
        return transport

    return _install

# tests/test_air_route_integration.py
import httpx
import pytest


def test_air_route_422_when_missing_params(client):
    r = client.get("/api/v1/air")
    assert r.status_code == 422


def test_air_route_200_success(client, install_async_mock):
    payload = {
        "latitude": 48.85,
        "longitude": 2.35,
        "hourly": {
            "time": ["2025-11-06T12:00:00Z"],
            "european_aqi": [45],
            "pm10": [10.0],
            "pm2_5": [8.0],
            "nitrogen_dioxide": [12.0],
            "ozone": [20.0],
        },
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload, request=request)

    install_async_mock(handler)

    r = client.get("/api/v1/air?lat=48.85&lon=2.35")
    assert r.status_code == 200
    body = r.json()
    assert body["provider"] == "open-meteo-air"
    assert body["latitude"] == pytest.approx(48.85)
    assert body["longitude"] == pytest.approx(2.35)
    assert isinstance(body["hourly"], list) and len(body["hourly"]) == 1
    first = body["hourly"][0]
    assert first["time"] == "2025-11-06T12:00:00Z"
    assert first["european_aqi"] == 45
    assert first["pm10"] == pytest.approx(10.0)
    assert first["pm2_5"] == pytest.approx(8.0)
    assert first["no2"] == pytest.approx(12.0)
    assert first["o3"] == pytest.approx(20.0)


def test_air_route_502_when_provider_5xx(client, install_async_mock):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="internal error", request=request)

    install_async_mock(handler)

    r = client.get("/api/v1/air?lat=48.85&lon=2.35")
    assert r.status_code == 502
    # Détail d'erreur renvoyé par la route
    detail = r.json().get("detail", "")
    assert "Air provider error:" in detail
    assert "HTTP 500" in detail


def test_air_route_502_on_invalid_json(client, install_async_mock):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="<<<not json>>>", request=request)

    install_async_mock(handler)

    r = client.get("/api/v1/air?lat=48.85&lon=2.35")
    assert r.status_code == 502
    assert "Air provider error:" in r.json().get("detail", "")
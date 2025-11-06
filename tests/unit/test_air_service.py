# tests/test_air_service_unit.py
import pytest
import httpx
from app.services.air_service import AirQualityService


@pytest.mark.asyncio
async def test_get_air_success_mapping(install_async_mock):
    # Payload conforme aux champs Open-Meteo Air
    payload = {
        "latitude": 48.85,
        "longitude": 2.35,
        "hourly": {
            "time": ["2025-11-06T12:00:00Z", "2025-11-06T13:00:00Z"],
            "european_aqi": [40, 50],
            "pm10": [10.1, 12.2],
            "pm2_5": [5.5, 6.1],
            "nitrogen_dioxide": [12.0, 10.0],
            "ozone": [30.0, 28.0],
        },
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        # On peut vérifier ici que l'URL est bien celle codée dans le service si on veut :
        # assert "air-quality-api.open-meteo.com" in str(request.url)
        return httpx.Response(200, json=payload, request=request)

    install_async_mock(handler)

    svc = AirQualityService()
    resp = await svc.get_air(lat=48.85, lon=2.35)

    assert resp.provider == "open-meteo-air"
    assert resp.latitude == pytest.approx(48.85)
    assert resp.longitude == pytest.approx(2.35)
    assert len(resp.hourly) == 2

    first = resp.hourly[0]
    assert first.time == "2025-11-06T12:00:00Z"
    assert first.european_aqi == 40
    assert first.pm10 == pytest.approx(10.1)
    assert first.pm2_5 == pytest.approx(5.5)
    assert first.no2 == pytest.approx(12.0)
    assert first.o3 == pytest.approx(30.0)


@pytest.mark.asyncio
async def test_get_air_handles_mismatched_lengths(install_async_mock):
    # Intention : times a 3 éléments, mais certaines listes plus courtes => None pour les manquants
    payload = {
        "latitude": 48.85,
        "longitude": 2.35,
        "hourly": {
            "time": ["t1", "t2", "t3"],
            "european_aqi": [10, 20],               # manquant pour t3
            "pm10": [1.0],                           # manquant pour t2, t3
            "pm2_5": [2.0, 2.5, 3.0],                # aligné
            "nitrogen_dioxide": [],                  # manquant pour tout
            "ozone": [50.0, 55.0],                   # manquant pour t3
        },
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload, request=request)

    install_async_mock(handler)

    svc = AirQualityService()
    resp = await svc.get_air(lat=48.85, lon=2.35)

    assert [p.time for p in resp.hourly] == ["t1", "t2", "t3"]
    # t1
    assert resp.hourly[0].european_aqi == 10
    assert resp.hourly[0].pm10 == pytest.approx(1.0)
    assert resp.hourly[0].pm2_5 == pytest.approx(2.0)
    assert resp.hourly[0].no2 is None
    assert resp.hourly[0].o3 == pytest.approx(50.0)
    # t2
    assert resp.hourly[1].european_aqi == 20
    assert resp.hourly[1].pm10 is None                  # manquant
    assert resp.hourly[1].pm2_5 == pytest.approx(2.5)
    assert resp.hourly[1].no2 is None
    assert resp.hourly[1].o3 == pytest.approx(55.0)
    # t3
    assert resp.hourly[2].european_aqi is None          # manquant
    assert resp.hourly[2].pm10 is None                  # manquant
    assert resp.hourly[2].pm2_5 == pytest.approx(3.0)
    assert resp.hourly[2].no2 is None
    assert resp.hourly[2].o3 is None                    # manquant


@pytest.mark.asyncio
async def test_get_air_raises_runtimeerror_on_provider_5xx(install_async_mock):
    def handler(request: httpx.Request) -> httpx.Response:
        # Simule un 500 provider
        return httpx.Response(500, text="internal error", request=request)

    install_async_mock(handler)

    svc = AirQualityService()
    with pytest.raises(RuntimeError) as err:
        await svc.get_air(lat=48.85, lon=2.35)

    # Le service remonte un RuntimeError avec détail
    assert "HTTP 500" in str(err.value)


@pytest.mark.asyncio
async def test_get_air_raises_on_invalid_json(install_async_mock):
    def handler(request: httpx.Request) -> httpx.Response:
        # Réponse 200 mais JSON invalide
        return httpx.Response(200, text="<<<not json>>>", request=request)

    install_async_mock(handler)

    svc = AirQualityService()
    with pytest.raises(Exception):
        # ValueError/JSONDecodeError selon httpx ; on accepte Exception générique ici
        await svc.get_air(lat=48.85, lon=2.35)

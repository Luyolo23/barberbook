import sqlite3

from src.database import init_db
from tests.helpers import set_active


def test_health_check(client):
    """Health endpoint reports the API and database are up.

    Expected: 200 with status "ok".
    """
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "ok"


def test_list_services_returns_seeded_services(client):
    """GET /api/services lists the four seeded services with duration and price.

    Expected: 200 and four services with the specified durations and prices.
    """
    response = client.get("/api/services")
    assert response.status_code == 200
    services = {s["name"]: (s["duration_minutes"], s["price"]) for s in response.get_json()["data"]}
    assert services == {
        "Haircut": (30, 120), "Haircut + Beard": (45, 180),
        "Beard Trim": (20, 70), "Haircut + Wash": (60, 220),
    }


def test_inactive_service_is_hidden(app, client):
    """Inactive services are not listed.

    Expected: 200 and the deactivated service is absent from the list.
    """
    set_active(app, "services", 3, False)
    names = [s["name"] for s in client.get("/api/services").get_json()["data"]]
    assert "Beard Trim" not in names and len(names) == 3


def test_seeding_is_idempotent(app):
    """Re-running database initialisation does not duplicate seed data.

    Expected: still 4 services and 3 barbers after initialising twice more.
    """
    path = app.config["DATABASE"]
    init_db(path)
    init_db(path)
    conn = sqlite3.connect(path)
    assert conn.execute("SELECT COUNT(*) FROM services").fetchone()[0] == 4
    assert conn.execute("SELECT COUNT(*) FROM barbers").fetchone()[0] == 3
    conn.close()


def test_root_returns_api_index(client):
    """The root URL printed by the dev server returns a useful API index.

    Expected: 200 with a health link and the public endpoint list.
    """
    response = client.get("/")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["health"] == "/api/health"
    paths = {endpoint["path"] for endpoint in body["endpoints"]}
    assert {"/api/health", "/api/services", "/api/availability?date=YYYY-MM-DD",
            "/api/bookings"} <= paths


def test_root_serves_built_frontend(app, client, tmp_path):
    """When a Vite build exists, `/` serves it and assets are reachable.

    Expected: index.html at `/`, the JS asset at `/assets/app.js`, and favicon.
    """
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>BarberBook UI</title>")
    (dist / "assets" / "app.js").write_text("console.log('ok')")
    (dist / "favicon.svg").write_text("<svg></svg>")
    app.config["FRONTEND_DIST"] = str(dist)

    index = client.get("/")
    assert index.status_code == 200
    assert b"BarberBook UI" in index.data

    asset = client.get("/assets/app.js")
    assert asset.status_code == 200
    assert b"console.log" in asset.data

    assert client.get("/favicon.svg").status_code == 200


def test_unknown_route_returns_json_404(client):
    """Unknown URLs return the consistent JSON error format.

    Expected: 404 with an error object containing code and message.
    """
    response = client.get("/api/nope")
    assert response.status_code == 404
    assert {"code", "message"} <= set(response.get_json()["error"])


def test_method_not_allowed_returns_json_and_allow_header(client):
    """405 responses keep the JSON error body and the required Allow header.

    Expected: 405, error code method_not_allowed and Allow containing GET.
    """
    response = client.delete("/api/services")
    assert response.status_code == 405
    assert response.get_json()["error"]["code"] == "method_not_allowed"
    assert "GET" in response.headers["Allow"]

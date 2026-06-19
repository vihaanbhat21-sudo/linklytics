"""End-to-end API tests covering health, shorten, redirect, and stats."""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_shorten_returns_code_and_short_url(client: TestClient) -> None:
    resp = client.post("/api/shorten", json={"url": "https://example.com/page"})
    assert resp.status_code == 200
    body = resp.json()
    assert "code" in body and len(body["code"]) >= 5
    assert body["short_url"].endswith(body["code"])
    assert body["original_url"] == "https://example.com/page"


def test_shorten_rejects_invalid_url(client: TestClient) -> None:
    resp = client.post("/api/shorten", json={"url": "not-a-url"})
    assert resp.status_code == 422


def test_redirect_records_click(client: TestClient) -> None:
    code = client.post(
        "/api/shorten", json={"url": "https://example.com/dest"}
    ).json()["code"]

    # Follow_redirects disabled so we can assert on the 302 itself.
    resp = client.get(f"/{code}", follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers["location"] == "https://example.com/dest"

    # The click should now be reflected in the links list.
    links = client.get("/api/links").json()
    match = next(link for link in links if link["code"] == code)
    assert match["clicks"] == 1


def test_redirect_unknown_code_404(client: TestClient) -> None:
    resp = client.get("/doesnotexist", follow_redirects=False)
    assert resp.status_code == 404


def test_stats_time_series(client: TestClient) -> None:
    code = client.post(
        "/api/shorten", json={"url": "https://example.com/stats"}
    ).json()["code"]

    for _ in range(3):
        client.get(f"/{code}", follow_redirects=False)

    resp = client.get(f"/api/links/{code}/stats")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == code
    assert body["total_clicks"] == 3
    assert len(body["series"]) >= 1
    assert sum(point["clicks"] for point in body["series"]) == 3


def test_stats_unknown_code_404(client: TestClient) -> None:
    resp = client.get("/api/links/nope/stats")
    assert resp.status_code == 404

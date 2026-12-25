from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.server import create_app


def _client(tmp_path: Path) -> TestClient:
    return TestClient(create_app(str(tmp_path / "paper.db"), seed=42))


def test_state_endpoint_returns_simulated_account_shape(tmp_path: Path):
    client = _client(tmp_path)
    response = client.get("/api/state")
    assert response.status_code == 200
    data = response.json()
    assert data["account"]["nav"] == 10_000_000
    assert data["account"]["cash_available"] == 10_000_000
    assert data["positions"] == []
    assert data["watchlist"]
    assert data["series"]["HPG"]
    assert data["metrics"]["nav"] == 10_000_000
    assert data["tokens"]["balance"] == 100
    assert data["progress"]["current"] == 31
    assert data["assumptions"]["data"].startswith("Dữ liệu tổng hợp")


def test_order_endpoint_accepts_lot_and_rejects_sub_lot(tmp_path: Path):
    client = _client(tmp_path)
    accepted = client.post("/api/order", json={"symbol": "HPG", "side": "BUY", "qty": 100})
    assert accepted.status_code == 200
    assert accepted.json()["ok"] is True
    assert accepted.json()["status"] == "PENDING"

    rejected = client.post("/api/order", json={"symbol": "HPG", "side": "BUY", "qty": 99})
    assert rejected.status_code == 200
    body = rejected.json()
    assert body["ok"] is False
    assert "100" in body["reason"]


def test_advance_endpoint_fills_queued_order(tmp_path: Path):
    client = _client(tmp_path)
    client.post("/api/order", json={"symbol": "HPG", "side": "BUY", "qty": 100})
    response = client.post("/api/advance")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["fills"][0]["status"] == "FILLED"
    assert body["state"]["positions"][0]["qty"] == 100
    assert body["state"]["account"]["cash_available"] < 10_000_000


def test_reset_endpoint_restores_initial_state(tmp_path: Path):
    client = _client(tmp_path)
    client.post("/api/order", json={"symbol": "HPG", "side": "BUY", "qty": 100})
    client.post("/api/advance")
    response = client.post("/api/reset")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["state"]["account"]["nav"] == 10_000_000
    assert body["state"]["positions"] == []
    assert body["state"]["orders"] == []


def test_bot_endpoint_toggles_and_validates_symbol(tmp_path: Path):
    client = _client(tmp_path)
    response = client.post("/api/bot", json={"enabled": True, "symbol": "HPG"})
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["enabled"] is True
    assert body["state"]["bot"]["enabled"] is True

    invalid = client.post("/api/bot", json={"enabled": True, "symbol": "NOPE"})
    assert invalid.status_code == 400


def test_config_endpoint_reports_llm_not_configured(tmp_path: Path, monkeypatch):
    for name in [
        "PAPER_DESK_LLM_BASE_URL",
        "PAPER_DESK_LLM_API_KEY",
        "PAPER_DESK_LLM_MODEL",
        "PAPER_DESK_LLM_PROVIDER",
    ]:
        monkeypatch.delenv(name, raising=False)
    client = _client(tmp_path)
    response = client.get("/api/config")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data_provider"] == "synthetic"
    assert body["llm"]["configured"] is False
    assert body["llm"]["api_key_set"] is False


def test_llm_chat_returns_clear_error_when_not_configured(tmp_path: Path, monkeypatch):
    for name in [
        "PAPER_DESK_LLM_BASE_URL",
        "PAPER_DESK_LLM_API_KEY",
        "PAPER_DESK_LLM_MODEL",
    ]:
        monkeypatch.delenv(name, raising=False)
    client = _client(tmp_path)
    response = client.post("/api/llm/chat", json={"message": "Phân tích rủi ro vị thế HPG"})
    assert response.status_code == 400
    body = response.json()
    assert "Chưa cấu hình LLM API" in (body.get("detail") or "")


def test_config_reports_configured_when_env_present(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PAPER_DESK_LLM_BASE_URL", "https://example.com/v1")
    monkeypatch.setenv("PAPER_DESK_LLM_API_KEY", "test-key")
    monkeypatch.setenv("PAPER_DESK_LLM_MODEL", "gpt-test")
    client = _client(tmp_path)
    response = client.get("/api/config")
    assert response.status_code == 200
    body = response.json()
    assert body["llm"]["configured"] is True
    assert body["llm"]["api_key_set"] is True
    assert body["llm"]["model"] == "gpt-test"
    assert "api_key" not in str(body).lower() or "api_key_set" in str(body).lower()

"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_returns_ok(self, client):
        """Health endpoint should return ok: true."""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json() == {"ok": True}


class TestSimulateEndpoint:
    """Test simulation endpoint."""

    def test_basic_simulation(self, client):
        """Basic simulation should return expected structure."""
        response = client.post(
            "/api/simulate",
            json={
                "trials": 1000,
                "strategy": "switch",
                "host_mode": "fair_standard",
                "seed": 42,
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Check structure
        assert "summary" in data
        assert "convergence" in data
        assert "meta" in data

        # Check summary
        summary = data["summary"]
        assert summary["trials"] == 1000
        assert "wins" in summary
        assert "losses" in summary
        assert "win_rate" in summary
        assert "ci" in summary

        # Check meta
        meta = data["meta"]
        assert meta["strategy"] == "switch"
        assert meta["host_mode"] == "fair_standard"
        assert meta["seed"] == 42

    def test_deterministic_results(self, client):
        """Same seed should produce same results."""
        params = {
            "trials": 1000,
            "strategy": "switch",
            "host_mode": "fair_standard",
            "seed": 42,
        }

        response1 = client.post("/api/simulate", json=params)
        response2 = client.post("/api/simulate", json=params)

        assert response1.json()["summary"]["wins"] == response2.json()["summary"]["wins"]

    def test_switch_strategy_wins_more(self, client):
        """Switch strategy should win more than stay."""
        switch_response = client.post(
            "/api/simulate",
            json={
                "trials": 10000,
                "strategy": "switch",
                "host_mode": "fair_standard",
                "seed": 42,
            },
        )

        stay_response = client.post(
            "/api/simulate",
            json={
                "trials": 10000,
                "strategy": "stay",
                "host_mode": "fair_standard",
                "seed": 42,
            },
        )

        switch_wins = switch_response.json()["summary"]["win_rate"]
        stay_wins = stay_response.json()["summary"]["win_rate"]

        assert switch_wins > stay_wins
        assert switch_wins > 0.6  # Should be ~0.667
        assert stay_wins < 0.4  # Should be ~0.333

    def test_sample_rate_returns_samples(self, client):
        """Sample rate > 0 should return trial samples."""
        response = client.post(
            "/api/simulate",
            json={
                "trials": 1000,
                "strategy": "switch",
                "host_mode": "fair_standard",
                "seed": 42,
                "sample_rate": 0.1,
            },
        )

        data = response.json()
        assert len(data["sample"]) > 0
        assert len(data["sample"]) <= 1000  # Capped

        # Check sample structure
        sample = data["sample"][0]
        assert "trial" in sample
        assert "car_door" in sample
        assert "player_pick" in sample
        assert "host_opened" in sample
        assert "switched" in sample
        assert "won" in sample

    def test_invalid_trials_rejected(self, client):
        """Invalid trial count should be rejected."""
        response = client.post(
            "/api/simulate",
            json={
                "trials": 0,  # Invalid
                "strategy": "switch",
                "host_mode": "fair_standard",
            },
        )
        assert response.status_code == 422

    def test_csv_format(self, client):
        """CSV format should return CSV content."""
        response = client.post(
            "/api/simulate?format=csv",
            json={
                "trials": 100,
                "strategy": "switch",
                "host_mode": "fair_standard",
                "seed": 42,
            },
        )

        assert response.status_code == 200
        assert "text/csv" in response.headers["content-type"]
        assert "trial,car_door,player_pick" in response.text


class TestMLEndpoint:
    """Test ML training endpoint."""

    def test_basic_training(self, client):
        """Basic ML training should return expected structure."""
        response = client.post(
            "/api/ml/train",
            json={
                "trials": 5000,
                "seed": 42,
                "host_mode": "fair_standard",
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Check structure
        assert "metrics" in data
        assert "coef" in data
        assert "predicted_win_probabilities" in data
        assert "notes" in data

        # Check metrics
        metrics = data["metrics"]
        assert "accuracy" in metrics
        assert "log_loss" in metrics

        # Check coefficients
        coef = data["coef"]
        assert "intercept" in coef
        assert "switch_coef" in coef

        # Switch coefficient should be positive (switching helps)
        assert coef["switch_coef"] > 0

    def test_predicted_probabilities_reasonable(self, client):
        """Predicted probabilities should match Monty Hall theory."""
        response = client.post(
            "/api/ml/train",
            json={
                "trials": 50000,
                "seed": 42,
                "host_mode": "fair_standard",
            },
        )

        data = response.json()
        probs = data["predicted_win_probabilities"]

        # Stay should be ~1/3, switch should be ~2/3
        assert 0.25 < probs["p_win_stay"] < 0.42
        assert 0.58 < probs["p_win_switch"] < 0.75

    def test_host_bias_inference(self, client):
        """Host bias inference should work when requested."""
        response = client.post(
            "/api/ml/train",
            json={
                "trials": 50000,
                "seed": 42,
                "host_mode": "biased_open",
                "host_bias_p": 0.8,
                "infer_host_bias": True,
            },
        )

        data = response.json()

        # Should have inferred host bias
        assert data["host_bias_estimate"] is not None
        # Should be close to 0.8
        assert 0.7 < data["host_bias_estimate"] < 0.9

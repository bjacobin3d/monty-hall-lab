"""Pydantic schemas for API requests and responses."""

from typing import Literal

from pydantic import BaseModel, Field

# === Simulation Schemas ===


class SimulationRequest(BaseModel):
    """Request body for simulation endpoint."""

    trials: int = Field(ge=1, le=2_000_000, description="Number of trials to run")
    seed: int = Field(default=0, description="Random seed for reproducibility")
    strategy: Literal["stay", "switch", "random", "custom"] = Field(
        default="switch", description="Player strategy"
    )
    host_mode: Literal["fair_standard", "biased_open", "forgetful_host"] = Field(
        default="fair_standard", description="Host behavior mode"
    )
    host_bias_p: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Host bias probability (for biased_open mode)",
    )
    custom_switch_prob: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Probability of switching (for custom strategy)",
    )
    sample_rate: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Rate of per-trial sampling for detailed results",
    )
    batch_size: int = Field(default=500, ge=1, description="Interval for convergence data points")


class ConfidenceInterval(BaseModel):
    """Wilson score 95% confidence interval."""

    low: float = Field(description="Lower bound of CI")
    high: float = Field(description="Upper bound of CI")


class SimulationSummary(BaseModel):
    """Summary statistics for simulation."""

    trials: int
    wins: int
    losses: int
    win_rate: float
    ci: ConfidenceInterval


class ConvergencePoint(BaseModel):
    """Single point on convergence plot."""

    n: int = Field(description="Number of trials at this point")
    win_rate: float = Field(description="Win rate at this point")


class TrialSample(BaseModel):
    """Sample of individual trial data."""

    trial: int
    car_door: int
    player_pick: int
    host_opened: int
    switched: bool
    won: bool


class SimulationMeta(BaseModel):
    """Metadata about the simulation run."""

    strategy: str
    host_mode: str
    seed: int
    host_bias_p: float | None = None


class SimulationResponse(BaseModel):
    """Response body for simulation endpoint."""

    summary: SimulationSummary
    convergence: list[ConvergencePoint]
    sample: list[TrialSample] = Field(default_factory=list)
    meta: SimulationMeta


# === ML Schemas ===


class MLTrainRequest(BaseModel):
    """Request body for ML training endpoint."""

    trials: int = Field(default=10000, ge=100, le=500_000)
    seed: int = Field(default=42)
    host_mode: Literal["fair_standard", "biased_open", "forgetful_host"] = Field(
        default="fair_standard"
    )
    host_bias_p: float = Field(default=0.5, ge=0.0, le=1.0)
    test_split: float = Field(default=0.2, ge=0.1, le=0.5)
    infer_host_bias: bool = Field(default=False, description="Attempt to infer host bias from data")


class MLMetrics(BaseModel):
    """Classification metrics for ML model."""

    accuracy: float
    log_loss: float
    roc_auc: float | None = None


class MLCoefficients(BaseModel):
    """Logistic regression coefficients."""

    intercept: float
    switch_coef: float


class WinProbabilities(BaseModel):
    """Predicted win probabilities by strategy."""

    p_win_stay: float
    p_win_switch: float


class MLTrainResponse(BaseModel):
    """Response body for ML training endpoint."""

    metrics: MLMetrics
    coef: MLCoefficients
    predicted_win_probabilities: WinProbabilities
    notes: str = Field(description="Natural language interpretation")
    host_bias_estimate: float | None = Field(
        default=None, description="Inferred host bias parameter"
    )


# === Health Check ===


class HealthResponse(BaseModel):
    """Health check response."""

    ok: bool = True

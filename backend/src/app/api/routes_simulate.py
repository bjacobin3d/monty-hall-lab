"""Simulation API endpoints."""

from io import StringIO

import numpy as np
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from app.core.monty import simulate_monty_hall
from app.core.stats import calculate_convergence_vectorized, calculate_summary
from app.models.schemas import (
    ConfidenceInterval,
    ConvergencePoint,
    SimulationMeta,
    SimulationRequest,
    SimulationResponse,
    SimulationSummary,
    TrialSample,
)

router = APIRouter()


@router.post("/simulate", response_model=SimulationResponse)
async def run_simulation(
    request: SimulationRequest,
    format: str = Query(default="json", description="Response format: json or csv"),
) -> SimulationResponse | StreamingResponse:
    """Run a Monty Hall simulation with specified parameters.

    This endpoint simulates the Monty Hall problem with configurable:
    - Number of trials (1 to 2,000,000)
    - Player strategy (stay, switch, random, custom)
    - Host behavior (fair_standard, biased_open, forgetful_host)
    - Random seed for reproducibility

    Returns summary statistics, convergence data, and optional per-trial samples.
    """
    # Run simulation
    result = simulate_monty_hall(
        trials=request.trials,
        strategy=request.strategy,
        host_mode=request.host_mode,
        seed=request.seed,
        host_bias_p=request.host_bias_p,
        custom_switch_prob=request.custom_switch_prob,
    )

    # Calculate statistics
    summary_stats = calculate_summary(result)
    convergence_data = calculate_convergence_vectorized(result.wins, request.batch_size)

    # Build response
    summary = SimulationSummary(
        trials=summary_stats.trials,
        wins=summary_stats.wins,
        losses=summary_stats.losses,
        win_rate=summary_stats.win_rate,
        ci=ConfidenceInterval(
            low=summary_stats.ci.low,
            high=summary_stats.ci.high,
        ),
    )

    convergence = [
        ConvergencePoint(n=point.n, win_rate=point.win_rate) for point in convergence_data
    ]

    # Generate sample if requested
    sample = []
    if request.sample_rate > 0:
        sample = _generate_sample(result, request.sample_rate)

    meta = SimulationMeta(
        strategy=request.strategy,
        host_mode=request.host_mode,
        seed=request.seed,
        host_bias_p=request.host_bias_p if request.host_mode == "biased_open" else None,
    )

    response = SimulationResponse(
        summary=summary,
        convergence=convergence,
        sample=sample,
        meta=meta,
    )

    # Return CSV if requested
    if format.lower() == "csv":
        return _generate_csv_response(result, summary_stats)

    return response


def _generate_sample(result, sample_rate: float) -> list[TrialSample]:
    """Generate a sample of individual trial data.

    Args:
        result: Simulation result
        sample_rate: Fraction of trials to include

    Returns:
        List of TrialSample objects
    """
    n_samples = max(1, int(result.trials * sample_rate))
    n_samples = min(n_samples, 1000)  # Cap at 1000 samples

    # Sample indices
    rng = np.random.default_rng(42)  # Fixed seed for reproducible sampling
    indices = rng.choice(result.trials, size=n_samples, replace=False)
    indices.sort()

    samples = []
    for i in indices:
        samples.append(
            TrialSample(
                trial=int(i),
                car_door=int(result.car_positions[i]),
                player_pick=int(result.player_picks[i]),
                host_opened=int(result.host_opened[i]),
                switched=bool(result.switched[i]),
                won=bool(result.wins[i]),
            )
        )

    return samples


def _generate_csv_response(result, summary) -> StreamingResponse:
    """Generate CSV export of simulation data.

    Args:
        result: Simulation result
        summary: Summary statistics

    Returns:
        StreamingResponse with CSV content
    """
    buffer = StringIO()

    # Write header comment with summary
    buffer.write("# Monty Hall Simulation Results\n")
    buffer.write(f"# Trials: {summary.trials}, Wins: {summary.wins}, ")
    buffer.write(f"Win Rate: {summary.win_rate:.4f}\n")
    buffer.write(f"# 95% CI: [{summary.ci.low:.4f}, {summary.ci.high:.4f}]\n")
    buffer.write("#\n")

    # Write CSV header
    buffer.write("trial,car_door,player_pick,host_opened,switched,won\n")

    # Write data (limit to 100k rows for performance)
    max_rows = min(result.trials, 100_000)
    for i in range(max_rows):
        buffer.write(
            f"{i},{result.car_positions[i]},{result.player_picks[i]},"
            f"{result.host_opened[i]},{int(result.switched[i])},{int(result.wins[i])}\n"
        )

    buffer.seek(0)

    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=monty_hall_simulation.csv"},
    )

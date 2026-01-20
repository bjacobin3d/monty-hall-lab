"""Statistical functions for simulation analysis.

Provides confidence intervals, convergence calculations, and batch statistics.
"""

import math
from dataclasses import dataclass

import numpy as np

from app.core.monty import SimulationResult


@dataclass
class ConfidenceInterval:
    """95% Wilson score confidence interval."""

    low: float
    high: float


def wilson_ci(successes: int, trials: int, z: float = 1.96) -> ConfidenceInterval:
    """Calculate Wilson score confidence interval.

    The Wilson score interval is preferred over the normal approximation
    because it:
    - Never produces values outside [0, 1]
    - Works well even for small sample sizes
    - Handles edge cases (0% or 100% success) gracefully

    Args:
        successes: Number of successes (wins)
        trials: Total number of trials
        z: Z-score for confidence level (1.96 for 95%)

    Returns:
        ConfidenceInterval with low and high bounds
    """
    if trials == 0:
        return ConfidenceInterval(low=0.0, high=1.0)

    n = trials
    p_hat = successes / n
    z2 = z * z

    denominator = 1 + z2 / n

    center = (p_hat + z2 / (2 * n)) / denominator

    margin = (z / denominator) * math.sqrt(p_hat * (1 - p_hat) / n + z2 / (4 * n * n))

    low = max(0.0, center - margin)
    high = min(1.0, center + margin)

    return ConfidenceInterval(low=low, high=high)


@dataclass
class ConvergencePoint:
    """Single point in convergence data."""

    n: int
    win_rate: float


def calculate_convergence(
    wins: np.ndarray,
    batch_size: int = 500,
) -> list[ConvergencePoint]:
    """Calculate win rate convergence over trials.

    Samples the cumulative win rate at regular intervals to show
    how the observed win rate converges to the theoretical value.

    Args:
        wins: Boolean array of wins per trial
        batch_size: Interval between sample points

    Returns:
        List of ConvergencePoints showing win rate evolution
    """
    n_trials = len(wins)

    if n_trials == 0:
        return []

    points = []
    cumulative_wins = 0

    for i in range(n_trials):
        cumulative_wins += int(wins[i])

        # Sample at batch_size intervals, and always include the final point
        if (i + 1) % batch_size == 0 or i == n_trials - 1:
            win_rate = cumulative_wins / (i + 1)
            points.append(ConvergencePoint(n=i + 1, win_rate=win_rate))

    return points


def calculate_convergence_vectorized(
    wins: np.ndarray,
    batch_size: int = 500,
) -> list[ConvergencePoint]:
    """Vectorized convergence calculation for better performance.

    Args:
        wins: Boolean array of wins per trial
        batch_size: Interval between sample points

    Returns:
        List of ConvergencePoints
    """
    n_trials = len(wins)

    if n_trials == 0:
        return []

    # Calculate cumulative sum
    cumulative_wins = np.cumsum(wins.astype(int))

    # Sample indices: every batch_size, plus the final point
    sample_indices = list(range(batch_size - 1, n_trials, batch_size))
    if not sample_indices or sample_indices[-1] != n_trials - 1:
        sample_indices.append(n_trials - 1)

    points = []
    for idx in sample_indices:
        n = idx + 1
        win_rate = cumulative_wins[idx] / n
        points.append(ConvergencePoint(n=n, win_rate=float(win_rate)))

    return points


@dataclass
class SummaryStats:
    """Summary statistics for a simulation run."""

    trials: int
    wins: int
    losses: int
    win_rate: float
    ci: ConfidenceInterval


def calculate_summary(result: SimulationResult) -> SummaryStats:
    """Calculate summary statistics from simulation result.

    Args:
        result: Raw simulation result

    Returns:
        SummaryStats with win rate and confidence interval
    """
    trials = result.trials
    wins = int(np.sum(result.wins))
    losses = trials - wins
    win_rate = wins / trials if trials > 0 else 0.0
    ci = wilson_ci(wins, trials)

    return SummaryStats(
        trials=trials,
        wins=wins,
        losses=losses,
        win_rate=win_rate,
        ci=ci,
    )


@dataclass
class BatchRunStats:
    """Statistics from multiple batch runs."""

    batch_count: int
    mean_win_rate: float
    std_win_rate: float
    min_win_rate: float
    max_win_rate: float
    win_rates: list[float]


def run_batch_simulations(
    run_simulation_fn,
    batch_count: int = 100,
    trials_per_batch: int = 1000,
    base_seed: int = 0,
) -> BatchRunStats:
    """Run multiple simulation batches for distribution analysis.

    Args:
        run_simulation_fn: Function that runs a single simulation
        batch_count: Number of batches to run
        trials_per_batch: Trials per batch
        base_seed: Starting seed (incremented for each batch)

    Returns:
        BatchRunStats with distribution data
    """
    win_rates = []

    for i in range(batch_count):
        result = run_simulation_fn(
            trials=trials_per_batch,
            seed=base_seed + i,
        )
        win_rate = np.sum(result.wins) / result.trials
        win_rates.append(float(win_rate))

    win_rates_arr = np.array(win_rates)

    return BatchRunStats(
        batch_count=batch_count,
        mean_win_rate=float(np.mean(win_rates_arr)),
        std_win_rate=float(np.std(win_rates_arr)),
        min_win_rate=float(np.min(win_rates_arr)),
        max_win_rate=float(np.max(win_rates_arr)),
        win_rates=win_rates,
    )

"""Core Monty Hall simulation engine.

This module provides the main simulation logic for the Monty Hall problem.
All simulations are deterministic given a seed, using numpy's Generator.
"""

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.random import Generator

from app.core.host import HostMode, get_host_opener

Strategy = Literal["stay", "switch", "random", "custom"]


@dataclass
class SimulationResult:
    """Raw results from a simulation run."""

    trials: int
    wins: np.ndarray  # Boolean array of wins per trial
    car_positions: np.ndarray
    player_picks: np.ndarray
    host_opened: np.ndarray
    switched: np.ndarray  # Boolean array of whether player switched
    final_picks: np.ndarray
    car_revealed: np.ndarray  # Boolean: host revealed car (forgetful mode)


def simulate_monty_hall(
    trials: int,
    strategy: Strategy,
    host_mode: HostMode,
    seed: int = 0,
    host_bias_p: float = 0.5,
    custom_switch_prob: float = 0.5,
) -> SimulationResult:
    """Run Monty Hall simulation with specified parameters.

    Args:
        trials: Number of games to simulate
        strategy: Player's switching strategy
        host_mode: Host's door-opening behavior
        seed: Random seed for reproducibility
        host_bias_p: Host bias parameter for biased_open mode
        custom_switch_prob: Switch probability for custom strategy

    Returns:
        SimulationResult with all trial data
    """
    rng = np.random.default_rng(seed)

    # Place cars randomly behind doors (0, 1, or 2)
    car_positions = rng.integers(0, 3, size=trials)

    # Player picks a door randomly
    player_picks = rng.integers(0, 3, size=trials)

    # Host opens a door based on the mode
    host_opener = get_host_opener(host_mode)

    if host_mode == "biased_open":
        host_opened = host_opener(car_positions, player_picks, rng, host_bias_p)
    else:
        host_opened = host_opener(car_positions, player_picks, rng)

    # Check if car was revealed (only possible in forgetful mode)
    car_revealed = host_opened == car_positions

    # Determine if player switches based on strategy
    switched = _determine_switches(trials, strategy, rng, custom_switch_prob)

    # Calculate final picks
    # If switching: pick the door that's not original pick and not host's door
    # If staying: keep original pick
    remaining_door = 3 - player_picks - host_opened
    final_picks = np.where(switched, remaining_door, player_picks)

    # Determine wins
    wins = final_picks == car_positions

    return SimulationResult(
        trials=trials,
        wins=wins,
        car_positions=car_positions,
        player_picks=player_picks,
        host_opened=host_opened,
        switched=switched,
        final_picks=final_picks,
        car_revealed=car_revealed,
    )


def _determine_switches(
    trials: int,
    strategy: Strategy,
    rng: Generator,
    custom_switch_prob: float,
) -> np.ndarray:
    """Determine which trials the player switches on.

    Args:
        trials: Number of trials
        strategy: Player strategy
        rng: Random generator
        custom_switch_prob: Switch probability for custom strategy

    Returns:
        Boolean array indicating switches
    """
    if strategy == "stay":
        return np.zeros(trials, dtype=bool)
    elif strategy == "switch":
        return np.ones(trials, dtype=bool)
    elif strategy == "random":
        return rng.random(trials) < 0.5
    elif strategy == "custom":
        return rng.random(trials) < custom_switch_prob
    else:
        raise ValueError(f"Unknown strategy: {strategy}")


def filter_valid_trials(result: SimulationResult) -> SimulationResult:
    """Filter out trials where the car was revealed (forgetful host).

    In real Monty Hall variants with a forgetful host, games where the
    car is revealed are typically discarded or handled specially.

    Args:
        result: Original simulation result

    Returns:
        SimulationResult with only valid trials
    """
    valid_mask = ~result.car_revealed

    return SimulationResult(
        trials=int(np.sum(valid_mask)),
        wins=result.wins[valid_mask],
        car_positions=result.car_positions[valid_mask],
        player_picks=result.player_picks[valid_mask],
        host_opened=result.host_opened[valid_mask],
        switched=result.switched[valid_mask],
        final_picks=result.final_picks[valid_mask],
        car_revealed=result.car_revealed[valid_mask],
    )

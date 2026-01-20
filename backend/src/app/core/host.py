"""Host behavior implementations for the Monty Hall problem.

This module defines different host behaviors that affect the game dynamics:
- fair_standard: Classic Monty Hall - host always opens a goat door
- biased_open: Host prefers certain doors when multiple goat doors available
- forgetful_host: Host may accidentally reveal the car
"""

from typing import Literal

import numpy as np
from numpy.random import Generator

HostMode = Literal["fair_standard", "biased_open", "forgetful_host"]


def host_opens_door_fair_standard(
    car_positions: np.ndarray,
    player_picks: np.ndarray,
    rng: Generator,
) -> np.ndarray:
    """Standard Monty Hall host behavior.

    The host always opens a door that:
    1. The player did not pick
    2. Does not contain the car

    When two goat doors are available, host picks randomly between them.

    Args:
        car_positions: Array of car positions (0, 1, or 2) for each trial
        player_picks: Array of player's initial picks for each trial
        rng: Numpy random generator

    Returns:
        Array of doors the host opens for each trial
    """
    n = len(car_positions)
    host_opens = np.zeros(n, dtype=np.int32)

    for i in range(n):
        car = car_positions[i]
        pick = player_picks[i]
        # Available doors: not picked by player and not containing car
        available = [d for d in range(3) if d != pick and d != car]
        if len(available) == 1:
            host_opens[i] = available[0]
        else:
            # Two goat doors available - pick randomly
            host_opens[i] = rng.choice(available)

    return host_opens


def host_opens_door_fair_standard_vectorized(
    car_positions: np.ndarray,
    player_picks: np.ndarray,
    rng: Generator,
) -> np.ndarray:
    """Vectorized standard host behavior for better performance.

    Uses numpy operations instead of Python loops for large trial counts.
    """
    n = len(car_positions)

    # When player picks the car door, host can open either of the two goat doors
    # When player picks a goat door, host must open the other goat door

    # For each trial, find doors that are neither picked nor contain car
    # This is the "third door" when player didn't pick the car
    third_doors = 3 - car_positions - player_picks  # Works when all three different

    # Handle case where player picked the car
    player_picked_car = player_picks == car_positions

    # When player picked car, we need to randomly choose between the two goat doors
    host_opens = np.where(
        player_picked_car,
        # Choose between the two doors that aren't the car
        np.where(
            rng.random(n) < 0.5,
            (car_positions + 1) % 3,
            (car_positions + 2) % 3,
        ),
        # Must open the only available goat door
        third_doors,
    )

    return host_opens.astype(np.int32)


def host_opens_door_biased(
    car_positions: np.ndarray,
    player_picks: np.ndarray,
    rng: Generator,
    bias_p: float = 0.5,
) -> np.ndarray:
    """Biased host behavior.

    When the host has two goat doors to choose from (player picked the car),
    the host prefers the lower-numbered door with probability bias_p.

    This doesn't change the optimal strategy but can be detected statistically.

    Args:
        car_positions: Array of car positions
        player_picks: Array of player's initial picks
        rng: Numpy random generator
        bias_p: Probability of choosing lower-numbered available door

    Returns:
        Array of doors the host opens
    """
    n = len(car_positions)
    host_opens = np.zeros(n, dtype=np.int32)

    for i in range(n):
        car = car_positions[i]
        pick = player_picks[i]
        available = sorted([d for d in range(3) if d != pick and d != car])

        if len(available) == 1:
            host_opens[i] = available[0]
        else:
            # Host is biased toward lower-numbered door
            host_opens[i] = available[0] if rng.random() < bias_p else available[1]

    return host_opens


def host_opens_door_forgetful(
    car_positions: np.ndarray,
    player_picks: np.ndarray,
    rng: Generator,
) -> np.ndarray:
    """Forgetful host behavior.

    The host "forgets" where the car is and randomly opens one of the two
    doors the player didn't pick. This may reveal the car!

    When the car is revealed, the game essentially ends (player knows
    they should switch to that door - but in our simulation we continue
    as if the player must choose between their original door and the
    remaining closed door).

    Args:
        car_positions: Array of car positions
        player_picks: Array of player's initial picks
        rng: Numpy random generator

    Returns:
        Array of doors the host opens (may include car doors!)
    """
    n = len(car_positions)

    # For each trial, randomly choose one of the two unpicked doors
    # Door indices that aren't the player's pick
    option1 = (player_picks + 1) % 3
    option2 = (player_picks + 2) % 3

    # Randomly choose between them
    host_opens = np.where(rng.random(n) < 0.5, option1, option2)

    return host_opens.astype(np.int32)


def get_host_opener(host_mode: HostMode):
    """Get the appropriate host door opener function.

    Args:
        host_mode: The host behavior mode

    Returns:
        Function that determines which door the host opens
    """
    if host_mode == "fair_standard":
        return host_opens_door_fair_standard_vectorized
    elif host_mode == "biased_open":
        return host_opens_door_biased
    elif host_mode == "forgetful_host":
        return host_opens_door_forgetful
    else:
        raise ValueError(f"Unknown host mode: {host_mode}")

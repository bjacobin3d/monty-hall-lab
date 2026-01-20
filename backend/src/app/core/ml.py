"""Machine Learning module for Monty Hall analysis.

Provides:
- Logistic regression to learn switching advantage
- Host bias parameter inference via MLE
"""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, roc_auc_score
from sklearn.model_selection import train_test_split

from app.core.monty import SimulationResult


def train_switching_model(
    result_stay: SimulationResult,
    result_switch: SimulationResult,
    test_split: float = 0.2,
) -> dict:
    """Train logistic regression to learn switching advantage.

    The model learns the relationship between the binary "switched" feature
    and the binary "won" outcome. A positive coefficient for switching
    indicates that switching improves win probability.

    Args:
        result_stay: Simulation results where player always stayed
        result_switch: Simulation results where player always switched
        test_split: Fraction of data to use for testing

    Returns:
        Dictionary with model metrics, coefficients, and predictions
    """
    # Prepare features: X = [[0], [0], ..., [1], [1], ...]
    # 0 = stayed, 1 = switched
    X_stay = np.zeros((result_stay.trials, 1))
    X_switch = np.ones((result_switch.trials, 1))
    X = np.vstack([X_stay, X_switch])

    # Prepare labels: y = win outcomes
    y = np.concatenate([result_stay.wins, result_switch.wins]).astype(int)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_split, random_state=42)

    # Train logistic regression
    model = LogisticRegression(random_state=42, solver="lbfgs")
    model.fit(X_train, y_train)

    # Predictions
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    # Metrics
    accuracy = accuracy_score(y_test, y_pred)
    logloss = log_loss(y_test, y_prob)

    # ROC AUC (only valid if both classes present)
    try:
        roc_auc = roc_auc_score(y_test, y_prob)
    except ValueError:
        roc_auc = None

    # Extract coefficients
    intercept = float(model.intercept_[0])
    switch_coef = float(model.coef_[0][0])

    # Predicted probabilities for stay vs switch
    p_win_stay = float(model.predict_proba([[0]])[0][1])
    p_win_switch = float(model.predict_proba([[1]])[0][1])

    return {
        "accuracy": accuracy,
        "log_loss": logloss,
        "roc_auc": roc_auc,
        "intercept": intercept,
        "switch_coef": switch_coef,
        "p_win_stay": p_win_stay,
        "p_win_switch": p_win_switch,
        "model": model,
    }


def infer_host_bias(result: SimulationResult) -> float | None:
    """Infer host bias parameter from observed door openings.

    When the player picks the car door, the host must choose between
    two goat doors. In biased mode, the host prefers one door over
    the other. We can estimate this bias by observing which door
    the host opens more frequently in these situations.

    This uses Maximum Likelihood Estimation assuming the host's
    choice follows a Bernoulli distribution with parameter p.

    Args:
        result: Simulation result (ideally from "stay" strategy trials)

    Returns:
        Estimated bias parameter p, or None if insufficient data
    """
    # Find trials where player picked the car (host had a choice)
    player_picked_car = result.player_picks == result.car_positions

    if np.sum(player_picked_car) < 10:
        return None  # Insufficient data

    # Get host's choices in these trials
    host_choices = result.host_opened[player_picked_car]
    player_picks = result.player_picks[player_picked_car]

    # For each trial, determine if host picked the "lower" available door
    # Available doors are the two that aren't the player's pick (which is the car)
    chose_lower = []
    for host_choice, player_pick in zip(host_choices, player_picks, strict=True):
        # Available doors are (player_pick + 1) % 3 and (player_pick + 2) % 3
        door1 = (player_pick + 1) % 3
        door2 = (player_pick + 2) % 3
        lower_door = min(door1, door2)
        chose_lower.append(host_choice == lower_door)

    chose_lower = np.array(chose_lower)

    # MLE for Bernoulli: p_hat = mean of successes
    p_estimate = float(np.mean(chose_lower))

    return p_estimate


def analyze_forgetful_host_outcomes(result: SimulationResult) -> dict:
    """Analyze outcomes specific to forgetful host mode.

    In forgetful host mode, the host may accidentally reveal the car.
    This function analyzes:
    - How often the car was revealed
    - Win rates when car was/wasn't revealed

    Args:
        result: Simulation result from forgetful host mode

    Returns:
        Dictionary with forgetful host analysis
    """
    car_revealed = result.car_revealed
    total_trials = result.trials
    revealed_count = int(np.sum(car_revealed))

    # When car is revealed, switching to that door wins
    # But in our simulation, "switch" means switch to the remaining closed door
    wins_when_revealed = result.wins[car_revealed]
    wins_when_not_revealed = result.wins[~car_revealed]

    return {
        "total_trials": total_trials,
        "car_revealed_count": revealed_count,
        "car_revealed_rate": revealed_count / total_trials if total_trials > 0 else 0,
        "win_rate_when_revealed": (
            float(np.mean(wins_when_revealed)) if revealed_count > 0 else None
        ),
        "win_rate_when_not_revealed": (
            float(np.mean(wins_when_not_revealed)) if total_trials - revealed_count > 0 else None
        ),
        "valid_trials": total_trials - revealed_count,
    }

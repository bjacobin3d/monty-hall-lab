"""Machine Learning API endpoints."""

from fastapi import APIRouter

from app.core.ml import infer_host_bias, train_switching_model
from app.core.monty import simulate_monty_hall
from app.models.schemas import (
    MLCoefficients,
    MLMetrics,
    MLTrainRequest,
    MLTrainResponse,
    WinProbabilities,
)

router = APIRouter()


@router.post("/ml/train", response_model=MLTrainResponse)
async def train_model(request: MLTrainRequest) -> MLTrainResponse:
    """Train a logistic regression model to learn the switching advantage.

    This endpoint demonstrates that ML can empirically learn the Monty Hall
    switching advantage from data alone, without being told the rules.

    The model learns:
    - The baseline win probability when staying
    - The coefficient for switching (positive = switching helps)

    Optionally, it can also infer the host's bias parameter from
    observed door opening patterns.
    """
    # Generate training data using both strategies
    # Run half stay, half switch to get balanced data
    half_trials = request.trials // 2

    # Stay trials
    result_stay = simulate_monty_hall(
        trials=half_trials,
        strategy="stay",
        host_mode=request.host_mode,
        seed=request.seed,
        host_bias_p=request.host_bias_p,
    )

    # Switch trials
    result_switch = simulate_monty_hall(
        trials=half_trials,
        strategy="switch",
        host_mode=request.host_mode,
        seed=request.seed + 1,  # Different seed for variety
        host_bias_p=request.host_bias_p,
    )

    # Train model
    model_result = train_switching_model(
        result_stay,
        result_switch,
        test_split=request.test_split,
    )

    # Infer host bias if requested
    host_bias_estimate = None
    if request.infer_host_bias and request.host_mode == "biased_open":
        # Use stay trials where player picked car to observe host behavior
        host_bias_estimate = infer_host_bias(result_stay)

    # Generate interpretation
    notes = _generate_interpretation(model_result, request.host_mode)

    return MLTrainResponse(
        metrics=MLMetrics(
            accuracy=model_result["accuracy"],
            log_loss=model_result["log_loss"],
            roc_auc=model_result.get("roc_auc"),
        ),
        coef=MLCoefficients(
            intercept=model_result["intercept"],
            switch_coef=model_result["switch_coef"],
        ),
        predicted_win_probabilities=WinProbabilities(
            p_win_stay=model_result["p_win_stay"],
            p_win_switch=model_result["p_win_switch"],
        ),
        notes=notes,
        host_bias_estimate=host_bias_estimate,
    )


def _generate_interpretation(model_result: dict, host_mode: str) -> str:
    """Generate interpretation of ML results."""
    switch_coef = model_result["switch_coef"]
    p_stay = model_result["p_win_stay"]
    p_switch = model_result["p_win_switch"]

    lines = []

    if switch_coef > 0.5:
        lines.append(f"Switching improves win probability (β={switch_coef:.3f}).")
    elif switch_coef > 0:
        lines.append(f"Modest switching advantage detected (β={switch_coef:.3f}).")
    else:
        lines.append(f"No switching advantage (β={switch_coef:.3f}).")

    lines.append(f"P(win|stay)={p_stay:.1%}, P(win|switch)={p_switch:.1%}.")

    mode_notes = {
        "fair_standard": "Standard rules: ~2/3 switch advantage expected.",
        "biased_open": "Biased host: switch advantage intact, bias detectable.",
        "forgetful_host": "Forgetful host: advantage reduced or eliminated.",
    }
    if host_mode in mode_notes:
        lines.append(mode_notes[host_mode])

    return " ".join(lines)

"""Tests for confidence interval calculations."""


from app.core.monty import simulate_monty_hall
from app.core.stats import calculate_summary, wilson_ci


class TestWilsonCI:
    """Test Wilson score confidence interval implementation."""

    def test_ci_bounds_always_valid(self):
        """CI bounds should always be in [0, 1]."""
        test_cases = [
            (0, 100),  # 0% success
            (100, 100),  # 100% success
            (50, 100),  # 50% success
            (1, 1000),  # Very low rate
            (999, 1000),  # Very high rate
            (333, 1000),  # ~1/3 (stay strategy)
            (667, 1000),  # ~2/3 (switch strategy)
        ]

        for successes, trials in test_cases:
            ci = wilson_ci(successes, trials)
            assert 0.0 <= ci.low <= 1.0, f"Low bound invalid for {successes}/{trials}"
            assert 0.0 <= ci.high <= 1.0, f"High bound invalid for {successes}/{trials}"
            assert ci.low <= ci.high, f"Low > High for {successes}/{trials}"

    def test_ci_contains_true_proportion(self):
        """CI should contain the sample proportion."""
        test_cases = [
            (50, 100),
            (333, 1000),
            (667, 1000),
        ]

        for successes, trials in test_cases:
            ci = wilson_ci(successes, trials)
            p_hat = successes / trials
            assert ci.low <= p_hat <= ci.high

    def test_ci_narrows_with_more_trials(self):
        """CI should get narrower with more trials."""
        # Same proportion, different sample sizes
        ci_small = wilson_ci(50, 100)
        ci_large = wilson_ci(5000, 10000)

        width_small = ci_small.high - ci_small.low
        width_large = ci_large.high - ci_large.low

        assert width_large < width_small

    def test_zero_trials_returns_full_interval(self):
        """Zero trials should return [0, 1] interval."""
        ci = wilson_ci(0, 0)
        assert ci.low == 0.0
        assert ci.high == 1.0

    def test_extreme_proportions_bounded(self):
        """Even extreme proportions should have bounded CIs."""
        # All successes
        ci_all = wilson_ci(100, 100)
        assert ci_all.low > 0.9
        assert ci_all.high > 0.99  # Very close to 1.0

        # No successes
        ci_none = wilson_ci(0, 100)
        assert ci_none.low == 0.0
        assert ci_none.high < 0.1


class TestCIWithSimulation:
    """Test CI in context of actual simulations."""

    def test_stay_ci_contains_one_third(self):
        """CI for stay strategy should contain 1/3 with large sample."""
        result = simulate_monty_hall(
            trials=100_000,
            strategy="stay",
            host_mode="fair_standard",
            seed=42,
        )
        summary = calculate_summary(result)

        theoretical = 1 / 3
        # 95% CI should contain true value most of the time
        assert summary.ci.low < theoretical < summary.ci.high

    def test_switch_ci_contains_two_thirds(self):
        """CI for switch strategy should contain 2/3 with large sample."""
        result = simulate_monty_hall(
            trials=100_000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )
        summary = calculate_summary(result)

        theoretical = 2 / 3
        # 95% CI should contain true value most of the time
        assert summary.ci.low < theoretical < summary.ci.high

    def test_ci_width_reasonable_for_large_sample(self):
        """CI width should be small for large samples."""
        result = simulate_monty_hall(
            trials=100_000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )
        summary = calculate_summary(result)

        ci_width = summary.ci.high - summary.ci.low
        # For n=100k, 95% CI width should be < 0.01
        assert ci_width < 0.01


class TestConvergence:
    """Test convergence calculation."""

    def test_convergence_has_correct_endpoints(self):
        """Convergence should start and end at correct points."""
        import numpy as np

        from app.core.stats import calculate_convergence_vectorized

        wins = np.array([True, False, True, True, False] * 200)  # 1000 trials
        convergence = calculate_convergence_vectorized(wins, batch_size=100)

        # First point should be at n=100
        assert convergence[0].n == 100

        # Last point should be at n=1000
        assert convergence[-1].n == 1000

    def test_convergence_win_rates_bounded(self):
        """All convergence win rates should be in [0, 1]."""
        import numpy as np

        from app.core.stats import calculate_convergence_vectorized

        wins = np.random.default_rng(42).choice([True, False], size=10000)
        convergence = calculate_convergence_vectorized(wins, batch_size=500)

        for point in convergence:
            assert 0.0 <= point.win_rate <= 1.0

    def test_convergence_monotonic_n(self):
        """Convergence n values should be monotonically increasing."""
        import numpy as np

        from app.core.stats import calculate_convergence_vectorized

        wins = np.random.default_rng(42).choice([True, False], size=10000)
        convergence = calculate_convergence_vectorized(wins, batch_size=500)

        for i in range(1, len(convergence)):
            assert convergence[i].n > convergence[i - 1].n

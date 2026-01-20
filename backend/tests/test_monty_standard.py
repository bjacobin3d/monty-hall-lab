"""Tests for core Monty Hall simulation."""

import numpy as np

from app.core.monty import simulate_monty_hall


class TestSimulationDeterminism:
    """Test that simulations are deterministic given the same seed."""

    def test_same_seed_produces_same_results(self):
        """Running with same seed should produce identical results."""
        result1 = simulate_monty_hall(
            trials=1000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )
        result2 = simulate_monty_hall(
            trials=1000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )

        np.testing.assert_array_equal(result1.wins, result2.wins)
        np.testing.assert_array_equal(result1.car_positions, result2.car_positions)
        np.testing.assert_array_equal(result1.player_picks, result2.player_picks)

    def test_different_seeds_produce_different_results(self):
        """Different seeds should (almost certainly) produce different results."""
        result1 = simulate_monty_hall(
            trials=1000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )
        result2 = simulate_monty_hall(
            trials=1000,
            strategy="switch",
            host_mode="fair_standard",
            seed=43,
        )

        # Results should differ
        assert not np.array_equal(result1.wins, result2.wins)


class TestFairStandardHost:
    """Test fair standard host behavior."""

    def test_switch_wins_approximately_two_thirds(self):
        """Switching should win approximately 2/3 of the time."""
        result = simulate_monty_hall(
            trials=100_000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )

        win_rate = np.mean(result.wins)
        # Should be close to 2/3 (0.667)
        assert 0.65 < win_rate < 0.69

    def test_stay_wins_approximately_one_third(self):
        """Staying should win approximately 1/3 of the time."""
        result = simulate_monty_hall(
            trials=100_000,
            strategy="stay",
            host_mode="fair_standard",
            seed=42,
        )

        win_rate = np.mean(result.wins)
        # Should be close to 1/3 (0.333)
        assert 0.31 < win_rate < 0.36

    def test_host_never_opens_car_door(self):
        """Host should never open the door with the car."""
        result = simulate_monty_hall(
            trials=10_000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )

        # Host opened door should never equal car position
        assert not np.any(result.host_opened == result.car_positions)

    def test_host_never_opens_player_pick(self):
        """Host should never open the door the player picked."""
        result = simulate_monty_hall(
            trials=10_000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )

        # Host opened door should never equal player's pick
        assert not np.any(result.host_opened == result.player_picks)


class TestStrategies:
    """Test different player strategies."""

    def test_stay_strategy_never_switches(self):
        """Stay strategy should never switch."""
        result = simulate_monty_hall(
            trials=1000,
            strategy="stay",
            host_mode="fair_standard",
            seed=42,
        )

        assert not np.any(result.switched)

    def test_switch_strategy_always_switches(self):
        """Switch strategy should always switch."""
        result = simulate_monty_hall(
            trials=1000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )

        assert np.all(result.switched)

    def test_random_strategy_switches_approximately_half(self):
        """Random strategy should switch approximately 50% of the time."""
        result = simulate_monty_hall(
            trials=10_000,
            strategy="random",
            host_mode="fair_standard",
            seed=42,
        )

        switch_rate = np.mean(result.switched)
        assert 0.48 < switch_rate < 0.52

    def test_custom_strategy_respects_probability(self):
        """Custom strategy should switch according to specified probability."""
        result = simulate_monty_hall(
            trials=10_000,
            strategy="custom",
            host_mode="fair_standard",
            seed=42,
            custom_switch_prob=0.75,
        )

        switch_rate = np.mean(result.switched)
        assert 0.73 < switch_rate < 0.77


class TestHostModes:
    """Test different host behavior modes."""

    def test_biased_host_still_never_reveals_car(self):
        """Biased host should still never reveal the car."""
        result = simulate_monty_hall(
            trials=10_000,
            strategy="switch",
            host_mode="biased_open",
            seed=42,
            host_bias_p=0.9,
        )

        assert not np.any(result.host_opened == result.car_positions)

    def test_biased_host_shows_bias(self):
        """Biased host should show preference for certain doors."""
        result = simulate_monty_hall(
            trials=50_000,
            strategy="stay",  # Stay to maximize cases where host has choice
            host_mode="biased_open",
            seed=42,
            host_bias_p=0.9,  # Strong bias toward lower door
        )

        # When player picks the car, host has two goat doors to choose from
        # With bias_p=0.9, host should pick lower door 90% of the time
        player_picked_car = result.player_picks == result.car_positions
        host_choices = result.host_opened[player_picked_car]
        player_picks = result.player_picks[player_picked_car]

        # Count how often host chose the lower available door
        chose_lower = 0
        total = 0
        for hc, pp in zip(host_choices, player_picks, strict=True):
            door1 = (pp + 1) % 3
            door2 = (pp + 2) % 3
            lower = min(door1, door2)
            if hc == lower:
                chose_lower += 1
            total += 1

        bias_observed = chose_lower / total if total > 0 else 0
        # Should be close to 0.9
        assert 0.85 < bias_observed < 0.95

    def test_forgetful_host_may_reveal_car(self):
        """Forgetful host may accidentally reveal the car."""
        result = simulate_monty_hall(
            trials=10_000,
            strategy="switch",
            host_mode="forgetful_host",
            seed=42,
        )

        # Some trials should have the car revealed
        car_revealed_count = np.sum(result.car_revealed)
        # Expected: about 1/3 of trials (when player doesn't pick car,
        # and host randomly picks the car door = 2/3 * 1/2 = 1/3)
        assert car_revealed_count > 0
        reveal_rate = car_revealed_count / result.trials
        assert 0.25 < reveal_rate < 0.40


class TestPerformance:
    """Test simulation performance."""

    def test_100k_trials_completes_quickly(self):
        """100k trials should complete in reasonable time."""
        import time

        start = time.time()
        simulate_monty_hall(
            trials=100_000,
            strategy="switch",
            host_mode="fair_standard",
            seed=42,
        )
        elapsed = time.time() - start

        # Should complete in under 2 seconds
        assert elapsed < 2.0

"""
Basic tests for BottleneckEnv.

Validates:
- reset() is deterministic
- Train status transitions work correctly
- Bottleneck occupation is tracked properly
- Delays are calculated correctly
"""

import pytest
from engstellensim.env.scenario import (
    create_simple_scenario,
    Train,
    TrainStatus,
    Bottleneck,
    Scenario,
)
from engstellensim.env.core_env import BottleneckEnv


class TestBottleneckEnvReset:
    """Test reset() functionality."""

    def test_reset_is_deterministic(self):
        """Verify reset() produces consistent state."""
        scenario = create_simple_scenario(num_trains=5, seed=42)
        env = BottleneckEnv(scenario)

        obs1 = env.reset()
        obs2 = env.reset()

        assert obs1["time"] == obs2["time"] == 0
        assert obs1["bottleneck_free"] == obs2["bottleneck_free"] == True
        assert obs1["waiting_trains"] == obs2["waiting_trains"]

    def test_reset_copies_trains(self):
        """Verify reset creates independent train copies."""
        scenario = create_simple_scenario(num_trains=3, seed=42)
        env = BottleneckEnv(scenario)

        obs = env.reset()
        initial_waiting = len(obs["waiting_trains"])

        # Simulate a step
        env.step(None)

        # Reset again and check state is fresh
        obs2 = env.reset()
        assert len(obs2["waiting_trains"]) == initial_waiting


class TestTrainStatusTransitions:
    """Test train status lifecycle."""

    def test_train_not_arrived_to_waiting(self):
        """Test NOT_ARRIVED -> WAITING transition on release_time."""
        train = Train(id=0, release_time=5, scheduled_slot=10)
        scenario = Scenario(
            trains=[train],
            time_horizon=20,
        )
        env = BottleneckEnv(scenario)
        obs = env.reset()

        # Before release_time, train not in waiting
        assert 0 not in obs["waiting_trains"]

        # Step until release_time
        for _ in range(5):
            obs, _, _, _ = env.step(None)

        # At release_time, train should be in waiting
        assert 0 in obs["waiting_trains"]
        assert env.trains[0].status == TrainStatus.WAITING

    def test_waiting_to_in_bottleneck(self):
        """Test WAITING -> IN_BOTTLENECK on dispatch."""
        train = Train(id=0, release_time=0, scheduled_slot=5)
        scenario = Scenario(trains=[train], time_horizon=20)
        env = BottleneckEnv(scenario)
        obs = env.reset()

        # Train should be waiting
        assert train.id in obs["waiting_trains"]

        # Dispatch train (time becomes 1 inside step)
        obs, _, _, info = env.step(action=0)

        # Train should be in bottleneck
        assert env.trains[0].status == TrainStatus.IN_BOTTLENECK
        # entry_time should be 1 (time when dispatch happened inside step)
        assert env.trains[0].entry_time == 1
        assert info.get("dispatched_train") == 0

    def test_in_bottleneck_to_done(self):
        """Test IN_BOTTLENECK -> DONE after travel_time."""
        train = Train(id=0, release_time=0, scheduled_slot=5)
        scenario = Scenario(
            trains=[train],
            bottleneck=Bottleneck(travel_time=3, capacity=1),
            time_horizon=20,
        )
        env = BottleneckEnv(scenario)
        obs = env.reset()

        # Dispatch at t=0 (becomes t=1 inside first step)
        obs, _, _, _ = env.step(action=0)
        assert env.trains[0].status == TrainStatus.IN_BOTTLENECK

        # Step through travel_time
        for i in range(1, 3):
            obs, _, _, info = env.step(None)
            assert env.trains[0].status == TrainStatus.IN_BOTTLENECK

        # After travel_time, should be done
        # entry=1, travel_time=3, so occupied_until = 1+3 = 4, train done at t=4
        obs, _, _, info = env.step(None)
        assert env.trains[0].status == TrainStatus.DONE
        assert env.trains[0].exit_time == 4
        assert info.get("completed_train") == 0


class TestBottleneckOccupancy:
    """Test bottleneck occupation tracking."""

    def test_bottleneck_free_initially(self):
        """Bottleneck should be free at start."""
        scenario = create_simple_scenario(num_trains=3, seed=42)
        env = BottleneckEnv(scenario)
        obs = env.reset()
        assert obs["bottleneck_free"] is True

    def test_bottleneck_blocked_during_traversal(self):
        """Bottleneck should be blocked while train is traversing."""
        train = Train(id=0, release_time=0, scheduled_slot=5)
        scenario = Scenario(
            trains=[train],
            bottleneck=Bottleneck(travel_time=2, capacity=1),
            time_horizon=20,
        )
        env = BottleneckEnv(scenario)
        obs = env.reset()

        # Dispatch train at t=0
        obs, _, _, _ = env.step(action=0)
        # Now bottleneck should be blocked
        assert obs["bottleneck_free"] is False

        # Step once
        obs, _, _, _ = env.step(None)
        # Still blocked
        assert obs["bottleneck_free"] is False

        # One more step to exit
        obs, _, _, _ = env.step(None)
        # Now should be free
        assert obs["bottleneck_free"] is True

    def test_cannot_dispatch_to_occupied_bottleneck(self):
        """Should raise error when trying to dispatch to occupied bottleneck."""
        train1 = Train(id=0, release_time=0, scheduled_slot=5)
        train2 = Train(id=1, release_time=0, scheduled_slot=6)
        scenario = Scenario(
            trains=[train1, train2],
            bottleneck=Bottleneck(travel_time=3, capacity=1),
            time_horizon=20,
        )
        env = BottleneckEnv(scenario)
        env.reset()

        # Dispatch first train
        env.step(action=0)

        # Try to dispatch second train while bottleneck is occupied
        with pytest.raises(ValueError, match="Bottleneck is occupied"):
            env.step(action=1)


class TestDelayCalculation:
    """Test delay calculation."""

    def test_on_time_delay_is_zero(self):
        """Train exiting at scheduled_slot should have zero delay."""
        # With new timing: scheduled_slot=2, travel_time=2
        # We need to dispatch at t=1 so train exits at t=1+2=3. But scheduled is 2.
        # Instead: scheduled_slot=3, entry at t=1, travel=2 → exit at 3 → delay=0
        train = Train(id=0, release_time=0, scheduled_slot=3)
        scenario = Scenario(
            trains=[train],
            bottleneck=Bottleneck(travel_time=2, capacity=1),
            time_horizon=20,
        )
        env = BottleneckEnv(scenario)
        env.reset()

        env.step(action=0)  # t=1, dispatch → occupied_until = 1+2 = 3
        env.step(None)      # t=2
        env.step(None)      # t=3, train exits

        stats = env.get_completion_stats()
        assert stats["avg_delay"] == 0.0

    def test_late_delay_calculation(self):
        """Train exiting later than scheduled_slot should have positive delay."""
        # Train scheduled for slot 3, travel_time = 2
        # Dispatch at t=2 → exit at t=4 → delay = 4-3 = 1
        train = Train(id=0, release_time=0, scheduled_slot=3)
        scenario = Scenario(
            trains=[train],
            bottleneck=Bottleneck(travel_time=2, capacity=1),
            time_horizon=20,
        )
        env = BottleneckEnv(scenario)
        env.reset()

        env.step(None)      # t=1, wait
        env.step(action=0)  # t=2, dispatch (entry_time=2) → occupied_until = 4
        env.step(None)      # t=3
        env.step(None)      # t=4, train exits

        stats = env.get_completion_stats()
        # exit_time = 4, scheduled_slot = 3, delay = 1
        assert stats["avg_delay"] == 1.0


class TestEpisodeTermination:
    """Test episode done conditions."""

    def test_episode_done_when_all_trains_completed(self):
        """Episode should end when all trains are done."""
        train = Train(id=0, release_time=0, scheduled_slot=5)
        scenario = Scenario(
            trains=[train],
            bottleneck=Bottleneck(travel_time=1, capacity=1),
            time_horizon=100,
        )
        env = BottleneckEnv(scenario)
        env.reset()

        env.step(action=0)  # t=0, enter
        _, _, done, _ = env.step(None)  # t=1, exit

        assert done is True

    def test_episode_done_at_time_horizon(self):
        """Episode should end at time_horizon even if trains remain."""
        train = Train(id=0, release_time=0, scheduled_slot=100)
        scenario = Scenario(
            trains=[train],
            bottleneck=Bottleneck(travel_time=2, capacity=1),
            time_horizon=5,  # Short horizon
        )
        env = BottleneckEnv(scenario)
        env.reset()

        for _ in range(5):
            _, _, done, _ = env.step(None)
            if done:
                break

        assert done is True


class TestValidation:
    """Test input validation."""

    def test_invalid_action_raises_error(self):
        """Dispatching non-existent train should raise ValueError."""
        train = Train(id=0, release_time=0, scheduled_slot=5)
        scenario = Scenario(trains=[train], time_horizon=20)
        env = BottleneckEnv(scenario)
        env.reset()

        with pytest.raises(ValueError, match="No train with ID"):
            env.step(action=999)

    def test_invalid_train_status_for_dispatch_raises_error(self):
        """Dispatching non-WAITING train should raise ValueError."""
        train = Train(id=0, release_time=0, scheduled_slot=5)
        scenario = Scenario(trains=[train], time_horizon=20)
        env = BottleneckEnv(scenario)
        env.reset()

        # Dispatch
        env.step(action=0)

        # Try to dispatch again while in bottleneck
        with pytest.raises(ValueError, match="only WAITING trains"):
            env.step(action=0)

    def test_step_after_done_raises_error(self):
        """Calling step() after done should raise RuntimeError."""
        train = Train(id=0, release_time=0, scheduled_slot=5)
        scenario = Scenario(trains=[train], time_horizon=5)
        env = BottleneckEnv(scenario)
        env.reset()

        # Run to completion
        while not env.done:
            env.step(None)

        # Try to step again
        with pytest.raises(RuntimeError, match="Episode already done"):
            env.step(None)

"""
─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Erzeuge einen Gymnasium-kompatiblen Wrapper (BottleneckEnvGym) für die
diskrete Bottleneck-Umgebung inkl. Action-/Observation-Space und Reset/Step."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Schnittstellen zu SB3 (PPO) und Fehlerpfade geprüft
─────────────────────────────────────────────────────────────────────────────

Gymnasium-compatible wrapper for BottleneckEnv.

Converts the discrete-time dispatching environment into a Gymnasium interface
for use with RL algorithms (PPO, DQN, etc. from Stable-Baselines3).
"""

import numpy as np
import gymnasium as gym
from gymnasium import spaces
from typing import Dict, Any, Tuple
from .core_env import BottleneckEnv
from .scenario import Scenario


class BottleneckEnvGym(gym.Env):
    """
    Gymnasium-compatible wrapper for BottleneckEnv.

    State space: Continuous observation of waiting trains + bottleneck status
    Action space: Discrete (train ID to dispatch, or None)
    """

    metadata = {"render_modes": []}

    def __init__(self, scenario: Scenario):
        """
        Initialize Gymnasium environment.

        Args:
            scenario: A Scenario object defining trains, bottlenecks, links.
        """
        super().__init__()
        self.core_env = BottleneckEnv(scenario)
        self.scenario = scenario

        # Number of trains (max action)
        self.num_trains = len(scenario.trains)

        # Action space: discrete (which train to dispatch, or do nothing)
        # Actions: 0..num_trains-1 = dispatch train i, num_trains = do nothing
        self.action_space = spaces.Discrete(self.num_trains + 1)

        # Observation space: continuous vector
        # Components:
        #   - num_trains floats: [is_waiting, delay_so_far, release_time_norm, scheduled_slot_norm]
        #   - 1 float: bottleneck_free (0 or 1)
        # Total: num_trains * 4 + 1
        obs_size = self.num_trains * 4 + 1
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(obs_size,), dtype=np.float32)

        # Track completed trains for reward shaping
        self.last_completed_count = 0

    def set_scenario(self, scenario: Scenario) -> None:
        """
        Replace the current scenario and reset the core environment.
        
        Useful for multi-seed training where the scenario changes between episodes.
        
        Args:
            scenario: New scenario to use
        """
        self.scenario = scenario
        self.core_env = BottleneckEnv(scenario)
        self.num_trains = len(scenario.trains)
        # Update action space size
        self.action_space = spaces.Discrete(self.num_trains + 1)
        # Update observation space size
        obs_size = self.num_trains * 4 + 1
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(obs_size,), dtype=np.float32
        )
        self.last_completed_count = 0

    def reset(self, seed=None, options=None) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Reset environment and return initial observation.

        Args:
            seed: Optional random seed
            options: Optional additional options

        Returns:
            Tuple of (observation, info)
        """
        super().reset(seed=seed)
        obs_dict = self.core_env.reset()
        obs = self._obs_to_array(obs_dict)
        self.last_completed_count = 0  # Reset completion counter
        return obs, {}

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        """
        Execute one step in the environment.

        Args:
            action: Discrete action (train ID or num_trains for do-nothing)

        Returns:
            Tuple of (observation, reward, terminated, truncated, info)
        """
        # Convert action to train ID or None
        if action == self.num_trains:
            train_id = None
        else:
            train_id = int(action)

        # Execute step in core environment
        try:
            obs_dict, reward, done, info = self.core_env.step(train_id)
        except (ValueError, AssertionError) as e:
            # If invalid action, treat as do-nothing and penalize
            obs_dict = self.core_env._get_obs()
            reward = -1.0  # Penalty for invalid action
            done = False
            info = {"error": str(e)}

        # Convert observation to numpy array
        obs = self._obs_to_array(obs_dict)

        # Gymnasium uses terminated/truncated instead of single done
        terminated = done
        truncated = False

        # Reward shaping: encourage completing trains with low delay
        # Get how many trains were completed in the core env
        completed_trains = [t for t in self.core_env.trains if t.status.value == "done"]
        if len(completed_trains) > self.last_completed_count:
            # A train just finished! Give bonus reward based on its delay
            new_completions = len(completed_trains) - self.last_completed_count
            for _ in range(new_completions):
                # Find the train that just completed
                for train in completed_trains:
                    if train.exit_time == self.core_env.time:
                        delay = max(0, train.exit_time - train.scheduled_slot)
                        # Bonus: 10 points for completion - delay penalty
                        completion_reward = 10.0 - (delay * 0.5)
                        reward += completion_reward
                        break
            self.last_completed_count = len(completed_trains)

        # Also: small penalty per step to encourage efficiency
        reward -= 0.01

        return obs, float(reward), terminated, truncated, info

    def _obs_to_array(self, obs_dict: Dict[str, Any]) -> np.ndarray:
        """
        Convert BottleneckEnv observation dict to numpy array.

        Observation structure:
        - For each train: [is_waiting, current_delay, release_time_norm, scheduled_slot_norm]
        - Then: bottleneck_free (0 or 1)

        Args:
            obs_dict: Observation from core_env

        Returns:
            Numpy array of shape (num_trains * 4 + 1,)
        """
        obs_array = []

        # Time horizon for normalization
        time_horizon = self.scenario.time_horizon
        max_release = max((t.release_time for t in self.scenario.trains), default=1)
        max_scheduled = max((t.scheduled_slot for t in self.scenario.trains), default=1)

        # Train-level features
        waiting_trains = set(obs_dict.get("waiting_trains", []))

        for train in self.scenario.trains:
            # is_waiting: 1 if train is in waiting_trains, 0 otherwise
            is_waiting = 1.0 if train.id in waiting_trains else 0.0

            # current_delay: normalized by time_horizon
            train_info = obs_dict.get("train_info", {}).get(train.id, {})
            current_delay = train_info.get("current_delay", 0) / max(time_horizon, 1)

            # release_time_norm: normalized [0, 1]
            release_time_norm = train.release_time / max(max_release, 1)

            # scheduled_slot_norm: normalized [0, 1]
            scheduled_slot_norm = train.scheduled_slot / max(max_scheduled, 1)

            obs_array.extend([is_waiting, current_delay, release_time_norm, scheduled_slot_norm])

        # bottleneck_free: 1 if free, 0 if occupied
        bottleneck_free = 1.0 if obs_dict.get("bottleneck_free", True) else 0.0
        obs_array.append(bottleneck_free)

        return np.array(obs_array, dtype=np.float32)

    def render(self, mode="human"):
        """Render function (not implemented for this environment)."""
        pass

    def close(self):
        """Close environment."""
        pass

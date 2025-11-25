"""
─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Schreibe ein PPO-Trainingsskript (Stable-Baselines3) für BottleneckEnv,
inklusive Basiskonfiguration, Speichern des Modells und kurzer Auswertung."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: SB3-Imports, Hyperparameter und Speicherroutine geprüft
─────────────────────────────────────────────────────────────────────────────

RL Training script for bottleneck dispatching using PPO.

Trains a Stable-Baselines3 PPO agent on the BottleneckEnv.
"""

import sys
from pathlib import Path
import numpy as np

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.env.env_wrapper import BottleneckEnvGym
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher

try:
    from stable_baselines3 import PPO
    from stable_baselines3.common.env_util import make_vec_env
    SB3_AVAILABLE = True
except ImportError:
    SB3_AVAILABLE = False
    print("WARNING: Stable-Baselines3 not installed. Run: pip install stable-baselines3")


def train_rl_agent(num_episodes: int = 10000, seed: int = 42):
    """
    Train an RL agent using PPO.

    Args:
        num_episodes: Number of training episodes
        seed: Random seed for reproducibility
    """
    if not SB3_AVAILABLE:
        print("ERROR: Stable-Baselines3 required. Install and try again.")
        return None

    print("=" * 70)
    print("RL Agent Training (PPO)")
    print("=" * 70)

    # Create scenario
    scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=seed)

    print(f"\nScenario:")
    print(f"  - Trains: {len(scenario.trains)}")
    print(f"  - Time horizon: {scenario.time_horizon} steps")
    print(f"  - Bottlenecks: {len(scenario.bottlenecks)}")

    # Create environment wrapper
    env = BottleneckEnvGym(scenario)

    print(f"\nEnvironment:")
    print(f"  - Observation space: {env.observation_space}")
    print(f"  - Action space: {env.action_space}")

    # Create PPO agent
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        verbose=0,  # Set to 1 for progress output
    )

    print(f"\nPPO Config:")
    print(f"  - Learning rate: 3e-4")
    print(f"  - n_steps: 2048")
    print(f"  - batch_size: 64")
    print(f"  - n_epochs: 10")

    # Train agent
    print(f"\nTraining for {num_episodes} steps...")
    model.learn(total_timesteps=num_episodes, log_interval=100)

    # Save model
    model_path = project_root / "engstellensim" / "models" / "ppo_agent"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    model.save(str(model_path))
    print(f"\n✓ Model saved to {model_path}.zip")

    return model, env


def evaluate_agent(model, scenario: object, num_episodes: int = 5) -> dict:
    """
    Evaluate a trained RL agent.

    Args:
        model: Trained PPO model
        scenario: Scenario to evaluate on
        num_episodes: Number of evaluation episodes

    Returns:
        Dictionary with evaluation statistics
    """
    env = BottleneckEnvGym(scenario)

    episode_rewards = []
    episode_lengths = []

    for ep in range(num_episodes):
        obs, _ = env.reset()
        done = False
        episode_reward = 0
        steps = 0

        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            episode_reward += reward
            steps += 1
            done = terminated or truncated

        episode_rewards.append(episode_reward)
        episode_lengths.append(steps)

        print(f"  Episode {ep + 1}: Reward={episode_reward:.2f}, Length={steps} steps")

    return {
        "avg_reward": np.mean(episode_rewards),
        "std_reward": np.std(episode_rewards),
        "avg_length": np.mean(episode_lengths),
        "rewards": episode_rewards,
    }


def compare_with_baselines(scenario: object):
    """
    Compare RL agent with greedy baselines.

    Args:
        scenario: Scenario to evaluate on
    """
    print("\n" + "=" * 70)
    print("Comparison: RL vs Greedy Baselines")
    print("=" * 70)

    # FCFS baseline
    print("\nFCFS Strategy:")
    env_fcfs = BottleneckEnv(scenario)
    dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    stats_fcfs = dispatcher_fcfs.run_episode()
    print(f"  Avg Delay: {stats_fcfs['avg_delay']:.2f}")
    print(f"  P95 Delay: {stats_fcfs['p95_delay']:.2f}")
    print(f"  Max Delay: {stats_fcfs['max_delay']:.2f}")
    print(f"  Completed: {stats_fcfs['completed_trains']}/{stats_fcfs['total_trains']}")

    # EDD baseline
    print("\nEDD Strategy:")
    env_edd = BottleneckEnv(scenario)
    dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
    stats_edd = dispatcher_edd.run_episode()
    print(f"  Avg Delay: {stats_edd['avg_delay']:.2f}")
    print(f"  P95 Delay: {stats_edd['p95_delay']:.2f}")
    print(f"  Max Delay: {stats_edd['max_delay']:.2f}")
    print(f"  Completed: {stats_edd['completed_trains']}/{stats_edd['total_trains']}")

    print("\n(RL evaluation would go here after training is complete)")


if __name__ == "__main__":
    # Train agent
    model, env = train_rl_agent(num_episodes=10000, seed=42)

    # Evaluate agent
    if model is not None:
        scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=42)

        print("\n" + "=" * 70)
        print("Evaluating Trained Agent")
        print("=" * 70)
        eval_stats = evaluate_agent(model, scenario, num_episodes=5)
        print(f"\nEvaluation Results:")
        print(f"  Avg Reward: {eval_stats['avg_reward']:.2f} +/- {eval_stats['std_reward']:.2f}")
        print(f"  Avg Episode Length: {eval_stats['avg_length']:.1f} steps")

        # Compare with baselines
        compare_with_baselines(scenario)

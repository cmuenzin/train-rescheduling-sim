"""
Improved RL training with tuning and diagnostics.

Focuses on actually learning good policies through:
- Extended training (100k+ steps)
- Reward shaping to encourage good decisions
- Diagnostic output
"""

import sys
from pathlib import Path
import numpy as np

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.env.env_wrapper import BottleneckEnvGym
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher

try:
    from stable_baselines3 import PPO
    from stable_baselines3.common.callbacks import BaseCallback
    SB3_AVAILABLE = True
except ImportError:
    SB3_AVAILABLE = False


class RandomSeedCallback(BaseCallback):
    """
    Callback that resets the environment with a random seed each episode.
    
    This ensures the RL agent trains on diverse traffic scenarios,
    improving generalization beyond a single seed.
    """

    def __init__(self):
        super().__init__()
        self.episode_count = 0

    def _on_step(self) -> bool:
        """Called at each step."""
        if self.locals.get("dones", [False])[0]:  # Episode just completed
            self.episode_count += 1
            # New random seed for next episode
            new_seed = np.random.randint(100, 100000)
            scenario = create_realistic_scenario(
                num_trains=15, bottleneck_travel_time=2, seed=new_seed
            )
            # Get the actual environment (handling DummyVecEnv wrapper)
            env = self.model.env
            if hasattr(env, "envs"):  # DummyVecEnv
                actual_env = env.envs[0]
            else:
                actual_env = env.unwrapped
            
            if hasattr(actual_env, "set_scenario"):
                actual_env.set_scenario(scenario)
                if self.episode_count % 100 == 0:
                    print(
                        f"[Callback] Episode {self.episode_count}: Reset with seed={new_seed}"
                    )
        return True


def get_baseline_stats(scenario):
    """Get baseline performance from greedy strategies."""
    env_fcfs = BottleneckEnv(scenario)
    dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    stats_fcfs = dispatcher_fcfs.run_episode()

    env_edd = BottleneckEnv(scenario)
    dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
    stats_edd = dispatcher_edd.run_episode()

    return stats_fcfs, stats_edd


def train_rl_extended(num_steps: int = 100000, seed: int = 42):
    """
    Train RL agent with extended parameters and multi-seed scenarios.

    The agent trains on diverse random scenarios (different seeds each episode),
    improving generalization beyond a single fixed seed.

    Args:
        num_steps: Total training steps
        seed: Initial random seed (used for baseline evaluation only)
    """
    if not SB3_AVAILABLE:
        print("ERROR: Stable-Baselines3 required")
        return None

    print("=" * 70)
    print("RL Agent Training (PPO - Extended, Multi-Seed)")
    print("=" * 70)

    # Create initial scenario (for baseline evaluation)
    scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=seed)

    print(f"\nInitial Scenario (Seed {seed}):")
    print(f"  Trains: {len(scenario.trains)}, Time Horizon: {scenario.time_horizon} steps")

    # Get baselines on this seed
    print(f"\nBaseline Performance (on seed {seed}):")
    stats_fcfs, stats_edd = get_baseline_stats(scenario)
    print(f"  FCFS Avg Delay: {stats_fcfs['avg_delay']:.2f}")
    print(f"  EDD Avg Delay:  {stats_edd['avg_delay']:.2f} (best greedy)")

    # Create environment
    env = BottleneckEnvGym(scenario)

    # Create agent with tuned hyperparameters
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=1e-3,  # Slightly higher
        n_steps=512,  # Smaller batches for more frequent updates
        batch_size=32,
        n_epochs=20,  # More epochs
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        verbose=1,
        seed=seed,
    )

    print(f"\nTraining Configuration:")
    print(f"  Total Steps: {num_steps:,}")
    print(f"  Learning Rate: 1e-3")
    print(f"  n_steps: 512")
    print(f"  batch_size: 32")
    print(f"  n_epochs: 20")
    print(f"  Scenario Seed: RANDOM per episode (multi-seed training)")

    # Create callback for random seed per episode
    random_seed_callback = RandomSeedCallback()

    # Train
    print(f"\nTraining (with random scenario seed per episode)...")
    model.learn(total_timesteps=num_steps, log_interval=20, callback=random_seed_callback)

    # Save
    model_path = project_root / "engstellensim" / "models" / "ppo_agent_multiseed"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    model.save(str(model_path))
    print(f"\n✓ Model saved to {model_path}.zip (Multi-Seed Trained)")

    return model, env, scenario, stats_fcfs, stats_edd


def evaluate_trained_agent(model, scenario, num_episodes: int = 10):
    """
    Evaluate the trained agent and return actual delay metrics.
    
    Returns:
        Dict with 'avg_delay', 'p95_delay', 'max_delay' metrics
    """
    env = BottleneckEnvGym(scenario)

    delays = []
    for ep in range(num_episodes):
        obs, _ = env.reset()
        done = False
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
        
        # Get actual delays from core environment
        stats = env.core_env.get_completion_stats()
        delays.append(stats['avg_delay'])

    return {
        'avg_delay': np.mean(delays),
        'std_delay': np.std(delays),
        'p95_delay': np.percentile(delays, 95) if len(delays) > 1 else delays[0],
        'max_delay': np.max(delays),
    }


if __name__ == "__main__":
    import sys

    # Allow command line argument for number of steps
    num_steps = int(sys.argv[1]) if len(sys.argv) > 1 else 100000

    result = train_rl_extended(num_steps=num_steps, seed=42)

    if result:
        model, env, scenario, stats_fcfs, stats_edd = result

        print("\n" + "=" * 70)
        print("Evaluating Trained Agent (Multi-Seed)")
        print("=" * 70)

        stats_rl = evaluate_trained_agent(model, scenario, num_episodes=10)
        print(f"\nRL Agent Performance (on initial seed 42):")
        print(f"  Avg Delay: {stats_rl['avg_delay']:.2f}")
        print(f"  P95 Delay: {stats_rl['p95_delay']:.2f}")
        print(f"  Max Delay: {stats_rl['max_delay']:.2f}")

        print(f"\nComparison Summary (on seed 42):")
        print(f"  FCFS:       {stats_fcfs['avg_delay']:.2f} avg delay")
        print(f"  EDD:        {stats_edd['avg_delay']:.2f} avg delay")
        print(f"  RL (multi): {stats_rl['avg_delay']:.2f} avg delay")
        
        rl_vs_edd = ((stats_edd['avg_delay'] - stats_rl['avg_delay']) / stats_edd['avg_delay']) * 100
        print(f"\n✓ RL vs EDD: {rl_vs_edd:+.1f}% improvement")
        print(f"\n💡 Note: This agent was trained on RANDOM seeds!")
        print(f"   Use evaluate_rl_holdout.py to test generalization on hold-out seeds.")

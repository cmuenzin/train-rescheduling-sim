"""Base RLTrainer – Generalized training infrastructure for all RL strategies.

This class provides a unified interface for training RL agents with different
configurations. Subclasses implement specific algorithms (PPO, DQN, etc.)
"""

import time
from pathlib import Path
from typing import Dict, Optional, Tuple, Any
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.callbacks import BaseCallback

from engstellensim.rl.rl_config import RLConfig, RLAlgorithm, CurriculumStrategy
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.env_wrapper import BottleneckEnvGym
from engstellensim.config.scenario_loader import YAMLScenarioLoader


class RandomSeedCallback(BaseCallback):
    """Callback to randomize scenario seed at episode start (for multi-seed training)."""
    
    def __init__(self, env_wrapper, seeds: list):
        super().__init__()
        self.env_wrapper = env_wrapper
        self.seeds = seeds
        self.episode_count = 0
    
    def _on_step(self) -> bool:
        """Called after each environment step."""
        return True
    
    def _on_training_start(self) -> None:
        """Called when training starts."""
        pass


class RLTrainer:
    """Base class for RL training with unified configuration system."""
    
    def __init__(self, config: RLConfig):
        """Initialize trainer with configuration.
        
        Args:
            config: RLConfig object specifying training parameters
        """
        self.config = config
        self.agent = None
        self.env = None
        self.scenario_loader = None
        self.training_results = {}
        self.training_start_time = None
    
    def setup_environment(self, scenario_name: str = "scenario_A") -> None:
        """Setup training environment.
        
        Args:
            scenario_name: Initial scenario to load
        """
        # Load scenario
        import os
        config_dir = Path(__file__).parent.parent / "config" / "scenarios"
        self.scenario_loader = YAMLScenarioLoader(str(config_dir))
        scenario = self.scenario_loader.load_scenario(scenario_name, seed=self.config.seed)
        
        # Create environment (BottleneckEnvGym expects Scenario, not BottleneckEnv)
        gym_env = BottleneckEnvGym(scenario)
        
        # Wrap with monitoring
        monitored_env = Monitor(gym_env)
        
        # Vectorize for stable-baselines3 (use default argument to capture env in closure)
        self.env = DummyVecEnv([lambda env=monitored_env: env])
    
    def train(self) -> Dict[str, Any]:
        """Execute training with configured strategy.
        
        Returns:
            Dictionary with training results and metrics
        """
        if self.env is None:
            self.setup_environment()
        
        self.training_start_time = time.time()
        
        print(f"\n{'='*70}")
        print(f"RL Training: {self.config.name.upper()}")
        print(f"{'='*70}\n")
        print(self.config)
        print()
        
        # Create agent
        if self.config.algorithm == RLAlgorithm.PPO:
            self.agent = PPO(
                policy="MlpPolicy",
                env=self.env,
                learning_rate=self.config.learning_rate,
                n_steps=self.config.n_steps,
                batch_size=self.config.batch_size,
                n_epochs=self.config.n_epochs,
                gamma=self.config.gamma,
                gae_lambda=self.config.gae_lambda,
                clip_range=self.config.clip_range,
                ent_coef=self.config.entropy_coefficient,
                verbose=self.config.verbose,
                device=self.config.device,
            )
        else:
            raise NotImplementedError(f"Algorithm {self.config.algorithm} not yet implemented")
        
        # Train agent
        print(f"Training for {self.config.total_steps:,} steps...\n")
        self.agent.learn(total_timesteps=self.config.total_steps)
        
        training_time = time.time() - self.training_start_time
        
        # Save model
        if self.config.save_model:
            model_path = self._get_model_path()
            self.agent.save(str(model_path))
            print(f"\n✓ Model saved to {model_path}")
        
        self.training_results = {
            "strategy": self.config.name,
            "total_steps": self.config.total_steps,
            "training_time": training_time,
            "training_time_per_step": training_time / self.config.total_steps,
            "model_path": str(self._get_model_path()) if self.config.save_model else None,
        }
        
        return self.training_results
    
    def evaluate_on_scenario(self, scenario_name: str, num_episodes: int = 3) -> Dict[str, float]:
        """Evaluate trained agent on a specific scenario.
        
        Args:
            scenario_name: Scenario to evaluate on
            num_episodes: Number of episodes to run
        
        Returns:
            Dictionary with evaluation metrics
        """
        if self.agent is None:
            raise ValueError("Must train agent first or load pretrained model")
        
        # Load scenario
        scenario = self.scenario_loader.load_scenario(scenario_name, seed=self.config.seed)
        core_env = BottleneckEnv(scenario)
        gym_env = BottleneckEnvGym(core_env)
        
        returns = []
        episode_lengths = []
        
        for episode in range(num_episodes):
            obs, _ = gym_env.reset()
            episode_return = 0.0
            episode_length = 0
            
            done = False
            while not done:
                action, _ = self.agent.predict(obs, deterministic=True)
                obs, reward, done, truncated, _ = gym_env.step(action)
                episode_return += reward
                episode_length += 1
                done = done or truncated
            
            returns.append(episode_return)
            episode_lengths.append(episode_length)
        
        stats = core_env.get_completion_stats()
        
        return {
            "avg_return": float(np.mean(returns)),
            "std_return": float(np.std(returns)),
            "avg_episode_length": float(np.mean(episode_lengths)),
            "avg_delay": stats.get("avg_delay", 0),
            "max_delay": stats.get("max_delay", 0),
            "completion_rate": stats.get("completion_rate", 0),
        }
    
    def evaluate_multi_seed(
        self, 
        scenario_name: str, 
        seeds: Optional[list] = None,
        num_episodes: int = 1
    ) -> Dict[str, Any]:
        """Evaluate on multiple seeds (for robustness testing).
        
        Args:
            scenario_name: Scenario to evaluate on
            seeds: List of seeds to test. Defaults to config.seeds
            num_episodes: Episodes per seed
        
        Returns:
            Dictionary with multi-seed results
        """
        seeds = seeds or self.config.seeds
        results = {}
        
        for seed in seeds:
            scenario = self.scenario_loader.load_scenario(scenario_name, seed=seed)
            core_env = BottleneckEnv(scenario)
            gym_env = BottleneckEnvGym(core_env)
            
            returns = []
            for _ in range(num_episodes):
                obs, _ = gym_env.reset()
                episode_return = 0.0
                done = False
                
                while not done:
                    action, _ = self.agent.predict(obs, deterministic=True)
                    obs, reward, done, truncated, _ = gym_env.step(action)
                    episode_return += reward
                    done = done or truncated
                
                returns.append(episode_return)
            
            stats = core_env.get_completion_stats()
            results[f"seed_{seed}"] = {
                "avg_return": float(np.mean(returns)),
                "avg_delay": stats.get("avg_delay", 0),
                "completion_rate": stats.get("completion_rate", 0),
            }
        
        return results
    
    def _get_model_path(self) -> Path:
        """Get path for saving model."""
        if self.config.model_path:
            return Path(self.config.model_path)
        
        models_dir = Path(__file__).parent.parent / "models"
        models_dir.mkdir(exist_ok=True)
        return models_dir / f"ppo_{self.config.name}_multiseed.zip"
    
    def load_pretrained_model(self, model_path: str) -> None:
        """Load a pretrained model.
        
        Args:
            model_path: Path to model file
        """
        if self.env is None:
            self.setup_environment()
        
        self.agent = PPO.load(model_path, env=self.env)
    
    def close(self) -> None:
        """Clean up resources."""
        if self.env is not None:
            self.env.close()


class CurriculumRLTrainer(RLTrainer):
    """RL Trainer with curriculum learning support."""
    
    def train(self) -> Dict[str, Any]:
        """Execute training with curriculum learning strategy."""
        if self.config.curriculum_strategy == CurriculumStrategy.NONE:
            return super().train()
        
        if self.config.curriculum_strategy == CurriculumStrategy.PROGRESSIVE:
            return self._train_progressive_curriculum()
        
        raise ValueError(f"Unknown curriculum strategy: {self.config.curriculum_strategy}")
    
    def _train_progressive_curriculum(self) -> Dict[str, Any]:
        """Train with progressive curriculum (easy → medium → hard)."""
        self.training_start_time = time.time()
        
        print(f"\n{'='*70}")
        print(f"Curriculum Learning: {self.config.name.upper()}")
        print(f"{'='*70}\n")
        
        all_results = {}
        
        for phase_idx, phase in enumerate(self.config.curriculum_phases, 1):
            print(f"\n{'─'*70}")
            print(f"{phase['name']}")
            print(f"{'─'*70}")
            print(f"Scenarios: {', '.join(phase['scenarios'])}")
            print(f"Steps: {phase['steps']:,}")
            print()
            
            # Create agent for this phase
            if phase_idx == 1:
                # First phase: create new agent
                self.setup_environment(scenario_name=phase['scenarios'][0])
                agent = PPO(
                    policy="MlpPolicy",
                    env=self.env,
                    learning_rate=phase['learning_rate'],
                    n_steps=self.config.n_steps,
                    batch_size=self.config.batch_size,
                    n_epochs=self.config.n_epochs,
                    gamma=self.config.gamma,
                    gae_lambda=self.config.gae_lambda,
                    clip_range=self.config.clip_range,
                    ent_coef=self.config.entropy_coefficient,
                    verbose=self.config.verbose,
                    device=self.config.device,
                )
            else:
                # Later phases: reuse and adjust agent
                agent = self.agent
                agent.learning_rate = phase['learning_rate']
            
            # Train on this phase's scenarios
            agent.learn(total_timesteps=phase['steps'])
            self.agent = agent
            
            all_results[phase['name']] = {
                "steps": phase['steps'],
                "learning_rate": phase['learning_rate'],
            }
        
        training_time = time.time() - self.training_start_time
        
        # Save model
        if self.config.save_model:
            model_path = self._get_model_path()
            self.agent.save(str(model_path))
            print(f"\n✓ Model saved to {model_path}")
        
        self.training_results = {
            "strategy": self.config.name,
            "total_steps": self.config.total_steps,
            "training_time": training_time,
            "training_time_per_step": training_time / self.config.total_steps,
            "model_path": str(self._get_model_path()) if self.config.save_model else None,
            "curriculum_phases": all_results,
        }
        
        return self.training_results

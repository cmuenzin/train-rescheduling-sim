"""RL Configuration System – Unified config for all RL training strategies.

Supports different training approaches:
- Baseline PPO (standard hyperparameters)
- Conservative PPO (exploration focus)
- Aggressive PPO (maximum convergence)
- Curriculum Learning PPO (progressive difficulty)
"""

from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum


class RLAlgorithm(Enum):
    """Supported RL algorithms."""
    PPO = "ppo"
    DQN = "dqn"


class CurriculumStrategy(Enum):
    """Curriculum learning strategies."""
    NONE = "none"
    PROGRESSIVE = "progressive"  # Easy → Medium → Hard scenarios
    RANDOM = "random"  # Random scenarios throughout


@dataclass
class RLConfig:
    """Configuration for RL training strategies.
    
    This unified config system allows switching between different
    training approaches without changing training code.
    """
    
    # Training basic parameters
    algorithm: RLAlgorithm = RLAlgorithm.PPO
    total_steps: int = 100_000
    learning_rate: float = 1e-3
    
    # PPO-specific hyperparameters
    n_steps: int = 512  # Batch collection size
    batch_size: int = 32
    n_epochs: int = 20
    gamma: float = 0.99  # Discount factor
    gae_lambda: float = 0.95  # GAE parameter
    clip_range: float = 0.2
    entropy_coefficient: float = 0.0  # L(H) bonus for exploration
    
    # DQN-specific hyperparameters (if used)
    epsilon_start: float = 1.0
    epsilon_end: float = 0.05
    epsilon_decay: int = 100_000
    replay_buffer_size: int = 10_000
    target_update_freq: int = 1000
    
    # Training configuration
    name: str = "unnamed"  # Strategy name (baseline, conservative, aggressive, curriculum)
    seed: int = 42
    device: str = "cpu"  # cpu or cuda
    verbose: int = 1
    save_model: bool = True
    model_path: Optional[str] = None
    
    # Multi-seed training
    seeds: List[int] = field(default_factory=lambda: [42, 123, 456, 789, 999])
    
    # Curriculum learning
    curriculum_strategy: CurriculumStrategy = CurriculumStrategy.NONE
    curriculum_phases: Optional[List[dict]] = None
    
    # Logging
    log_interval: int = 10  # Log every N updates
    eval_interval: Optional[int] = None  # Eval every N steps (None = don't eval during training)
    
    def __post_init__(self):
        """Validate config after initialization."""
        if self.batch_size > self.n_steps:
            raise ValueError(f"batch_size ({self.batch_size}) cannot exceed n_steps ({self.n_steps})")
        
        if self.curriculum_strategy == CurriculumStrategy.PROGRESSIVE and not self.curriculum_phases:
            self._setup_default_curriculum()
    
    def _setup_default_curriculum(self):
        """Setup default curriculum phases if not provided."""
        self.curriculum_phases = [
            {
                "name": "Phase 1: Easy Scenarios",
                "scenarios": ["scenario_A", "scenario_B", "scenario_C", "scenario_D"],
                "steps": self.total_steps // 3,
                "learning_rate": self.learning_rate,
            },
            {
                "name": "Phase 2: Medium Scenarios",
                "scenarios": ["scenario_E", "scenario_F", "scenario_G", "scenario_H"],
                "steps": self.total_steps // 3,
                "learning_rate": self.learning_rate * 0.5,
            },
            {
                "name": "Phase 3: Hard Scenarios",
                "scenarios": ["scenario_I", "scenario_J", "scenario_K", "scenario_L"],
                "steps": self.total_steps // 3,
                "learning_rate": self.learning_rate * 0.5,
            },
        ]
    
    def to_dict(self) -> dict:
        """Convert config to dictionary."""
        return {
            "algorithm": self.algorithm.value,
            "total_steps": self.total_steps,
            "learning_rate": self.learning_rate,
            "n_steps": self.n_steps,
            "batch_size": self.batch_size,
            "n_epochs": self.n_epochs,
            "gamma": self.gamma,
            "gae_lambda": self.gae_lambda,
            "clip_range": self.clip_range,
            "entropy_coefficient": self.entropy_coefficient,
            "name": self.name,
            "seed": self.seed,
            "device": self.device,
            "curriculum_strategy": self.curriculum_strategy.value,
        }
    
    def __repr__(self) -> str:
        """Pretty string representation."""
        return (
            f"RLConfig(\n"
            f"  name='{self.name}',\n"
            f"  algorithm={self.algorithm.value},\n"
            f"  total_steps={self.total_steps:,},\n"
            f"  learning_rate={self.learning_rate},\n"
            f"  n_steps={self.n_steps},\n"
            f"  batch_size={self.batch_size},\n"
            f"  entropy_coefficient={self.entropy_coefficient},\n"
            f"  curriculum_strategy={self.curriculum_strategy.value}\n"
            f")"
        )


# Predefined strategy configs
BASELINE_CONFIG = RLConfig(
    name="baseline",
    algorithm=RLAlgorithm.PPO,
    total_steps=100_000,
    learning_rate=1e-3,
    n_steps=512,
    batch_size=32,
    n_epochs=20,
    entropy_coefficient=0.0,
    curriculum_strategy=CurriculumStrategy.NONE,
)

CONSERVATIVE_CONFIG = RLConfig(
    name="conservative",
    algorithm=RLAlgorithm.PPO,
    total_steps=50_000,
    learning_rate=5e-4,
    n_steps=256,
    batch_size=32,
    n_epochs=20,
    entropy_coefficient=0.01,  # More exploration
    curriculum_strategy=CurriculumStrategy.NONE,
)

AGGRESSIVE_CONFIG = RLConfig(
    name="aggressive",
    algorithm=RLAlgorithm.PPO,
    total_steps=200_000,
    learning_rate=2e-3,
    n_steps=512,
    batch_size=64,
    n_epochs=20,
    entropy_coefficient=0.0,
    curriculum_strategy=CurriculumStrategy.NONE,
)

CURRICULUM_CONFIG = RLConfig(
    name="curriculum",
    algorithm=RLAlgorithm.PPO,
    total_steps=100_000,
    learning_rate=1e-3,
    n_steps=512,
    batch_size=32,
    n_epochs=20,
    entropy_coefficient=0.0,
    curriculum_strategy=CurriculumStrategy.PROGRESSIVE,
)

# Config registry
STRATEGY_CONFIGS = {
    "baseline": BASELINE_CONFIG,
    "conservative": CONSERVATIVE_CONFIG,
    "aggressive": AGGRESSIVE_CONFIG,
    "curriculum": CURRICULUM_CONFIG,
}


def get_config(strategy_name: str) -> RLConfig:
    """Get configuration for a strategy.
    
    Args:
        strategy_name: One of "baseline", "conservative", "aggressive", "curriculum"
    
    Returns:
        RLConfig for the strategy
    
    Raises:
        ValueError: If strategy not found
    """
    if strategy_name not in STRATEGY_CONFIGS:
        raise ValueError(
            f"Unknown strategy: {strategy_name}. "
            f"Available: {list(STRATEGY_CONFIGS.keys())}"
        )
    return STRATEGY_CONFIGS[strategy_name]

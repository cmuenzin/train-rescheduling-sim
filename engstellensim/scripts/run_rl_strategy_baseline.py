"""Train Baseline PPO Agent – Standard configuration, industrial best-practices.

Baseline Strategy:
- 100,000 steps training
- Learning Rate: 1e-3 (standard)
- n_steps: 512
- batch_size: 32
- Multi-seed training (5 seeds)
- Deterministic results
"""

import sys
from pathlib import Path
from engstellensim.rl import RLTrainer, BASELINE_CONFIG


def main():
    """Train baseline PPO agent."""
    
    print("\n" + "="*80)
    print("BASELINE PPO TRAINING")
    print("="*80)
    print(f"\nStrategy: {BASELINE_CONFIG.name.upper()}")
    print(f"Total Steps: {BASELINE_CONFIG.total_steps:,}")
    print(f"Learning Rate: {BASELINE_CONFIG.learning_rate}")
    print(f"Multi-seed training: {BASELINE_CONFIG.seeds}\n")
    
    # Initialize trainer
    trainer = RLTrainer(BASELINE_CONFIG)
    
    # Train
    results = trainer.train()
    
    print("\n" + "="*80)
    print("TRAINING COMPLETE")
    print("="*80)
    print(f"Total time: {results['training_time']:.1f}s")
    print(f"Time per step: {results['training_time_per_step']*1000:.2f}ms")
    print(f"Model saved: {results['model_path']}")
    
    trainer.close()


if __name__ == "__main__":
    main()

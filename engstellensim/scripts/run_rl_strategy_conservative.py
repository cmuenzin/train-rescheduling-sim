"""Train Conservative PPO Agent – Exploration-focused, robustness over raw performance.

Conservative Strategy:
- 50,000 steps training (less aggressive)
- Learning Rate: 5e-4 (half of baseline)
- n_steps: 256 (smaller batches)
- Entropy Coefficient: 0.01 (more exploration)
- Tests: Does higher exploration reduce overfitting?
"""

import sys
from pathlib import Path
from engstellensim.rl import RLTrainer, CONSERVATIVE_CONFIG


def main():
    """Train conservative PPO agent."""
    
    print("\n" + "="*80)
    print("CONSERVATIVE PPO TRAINING")
    print("="*80)
    print(f"\nStrategy: {CONSERVATIVE_CONFIG.name.upper()}")
    print(f"Total Steps: {CONSERVATIVE_CONFIG.total_steps:,}")
    print(f"Learning Rate: {CONSERVATIVE_CONFIG.learning_rate}")
    print(f"Entropy Coefficient: {CONSERVATIVE_CONFIG.entropy_coefficient}")
    print(f"Focus: Exploration (robustness over performance)\n")
    
    # Initialize trainer
    trainer = RLTrainer(CONSERVATIVE_CONFIG)
    
    # Train
    results = trainer.train()
    
    print("\n" + "="*80)
    print("TRAINING COMPLETE")
    print("="*80)
    print(f"Total time: {results['training_time']:.1f}s")
    print(f"Time per step: {results['training_time_per_step']*1000:.2f}ms")
    print(f"Model saved: {results['model_path']}")
    print(f"\n💡 Conservative training uses fewer steps but higher exploration.")
    print(f"   Expected: Lower training performance but better generalization.")
    
    trainer.close()


if __name__ == "__main__":
    main()

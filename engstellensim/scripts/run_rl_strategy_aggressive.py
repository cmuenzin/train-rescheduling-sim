"""Train Aggressive PPO Agent – Maximum convergence, characterize overfitting.

Aggressive Strategy:
- 200,000 steps training (2x baseline)
- Learning Rate: 2e-3 (2x baseline)
- batch_size: 64 (larger)
- Tests: What's the upper bound of performance? How much overfitting?
"""

import sys
from pathlib import Path
from engstellensim.rl import RLTrainer, AGGRESSIVE_CONFIG


def main():
    """Train aggressive PPO agent."""
    
    print("\n" + "="*80)
    print("AGGRESSIVE PPO TRAINING")
    print("="*80)
    print(f"\nStrategy: {AGGRESSIVE_CONFIG.name.upper()}")
    print(f"Total Steps: {AGGRESSIVE_CONFIG.total_steps:,}")
    print(f"Learning Rate: {AGGRESSIVE_CONFIG.learning_rate}")
    print(f"Batch Size: {AGGRESSIVE_CONFIG.batch_size}")
    print(f"Focus: Maximum performance (measure overfitting)\n")
    
    # Initialize trainer
    trainer = RLTrainer(AGGRESSIVE_CONFIG)
    
    # Train
    results = trainer.train()
    
    print("\n" + "="*80)
    print("TRAINING COMPLETE")
    print("="*80)
    print(f"Total time: {results['training_time']:.1f}s")
    print(f"Time per step: {results['training_time_per_step']*1000:.2f}ms")
    print(f"Model saved: {results['model_path']}")
    print(f"\n⚠️  Aggressive training maximizes performance on training data.")
    print(f"   Expected: Best training performance but highest overfitting gap.")
    
    trainer.close()


if __name__ == "__main__":
    main()

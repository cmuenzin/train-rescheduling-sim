"""Train Curriculum Learning PPO Agent – Progressive difficulty, structure-aware.

Curriculum Learning Strategy:
- 100,000 steps total (same as baseline)
- Progressive difficulty: Easy → Medium → Hard scenarios
- Phase 1 (30k steps): Scenarios A-D (15-20 trains)
- Phase 2 (30k steps): Scenarios E-H (25-30 trains)
- Phase 3 (40k steps): Scenarios I-L (30-32 trains)
- Tests: Does problem structure improve learning efficiency and robustness?
"""

import sys
from pathlib import Path
from engstellensim.rl import CurriculumRLTrainer, CURRICULUM_CONFIG


def main():
    """Train curriculum learning PPO agent."""
    
    print("\n" + "="*80)
    print("CURRICULUM LEARNING PPO TRAINING")
    print("="*80)
    print(f"\nStrategy: {CURRICULUM_CONFIG.name.upper()}")
    print(f"Total Steps: {CURRICULUM_CONFIG.total_steps:,}")
    print(f"Curriculum Strategy: {CURRICULUM_CONFIG.curriculum_strategy.value}")
    print(f"\nPhases:")
    print(f"  Phase 1: Easy scenarios (A-D)    → 30,000 steps")
    print(f"  Phase 2: Medium scenarios (E-H)  → 30,000 steps")
    print(f"  Phase 3: Hard scenarios (I-L)    → 40,000 steps")
    print(f"\nRationale: Learn simple cases first, then tackle complexity.\n")
    
    # Initialize trainer
    trainer = CurriculumRLTrainer(CURRICULUM_CONFIG)
    
    # Train with curriculum
    results = trainer.train()
    
    print("\n" + "="*80)
    print("TRAINING COMPLETE")
    print("="*80)
    print(f"Total time: {results['training_time']:.1f}s")
    print(f"Time per step: {results['training_time_per_step']*1000:.2f}ms")
    print(f"Model saved: {results['model_path']}")
    print(f"\n✨ Curriculum learning leverages problem structure for better learning.")
    print(f"   Expected: Good balance of performance and robustness.")
    print(f"   Novel approach: Publishable innovation!")
    
    trainer.close()


if __name__ == "__main__":
    main()

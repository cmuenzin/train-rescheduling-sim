"""Analyze observation space dimensions across all scenarios."""

from engstellensim.env.scenario import (
    create_realistic_scenario, create_scenario_b, create_scenario_c, create_scenario_d,
    create_scenario_e, create_scenario_f, create_scenario_g, create_scenario_h
)

# Create all scenarios
scenarios = {
    'A': create_realistic_scenario(15, 2, 3, 42),
    'B': create_scenario_b(15, 2, 42),
    'C': create_scenario_c(20, 2, 42),
    'D': create_scenario_d(20, 2, 42),
    'E': create_scenario_e(30, 2, 42),
    'F': create_scenario_f(25, 2, 42),
    'G': create_scenario_g(20, 2, 42),
    'H': create_scenario_h(15, 42),
}

print("\n" + "="*80)
print("OBSERVATION SPACE ANALYSIS: Train Counts & Dimensions")
print("="*80)
print(f"{'Scenario':<10} {'Trains':<8} {'Obs Shape':<12} {'Formula':<20} {'Compatible?':<12}")
print("-"*80)

# Reference: Scenario A (training scenario)
ref_trains = len(scenarios['A'].trains)
ref_shape = ref_trains * 4 + 1

for name, scenario in scenarios.items():
    n_trains = len(scenario.trains)
    obs_shape = n_trains * 4 + 1
    formula = f"{n_trains} * 4 + 1"
    compatible = "✅ YES" if n_trains == ref_trains else "❌ NO"
    
    print(f"{name:<10} {n_trains:<8} {obs_shape:<12} {formula:<20} {compatible:<12}")

print("-"*80)
print(f"\n📊 SUMMARY:")
print(f"  - Reference (Scenario A): {ref_trains} trains → shape {ref_shape}")
print(f"  - Compatible scenarios: A, B, H (all have {ref_trains} trains)")
print(f"  - Incompatible scenarios: C, D, E, F, G (different train counts)")
print("\n" + "="*80)

# Group by train count
from collections import defaultdict
by_count = defaultdict(list)
for name, scenario in scenarios.items():
    by_count[len(scenario.trains)].append(name)

print("\nGROUPED BY TRAIN COUNT:")
print("-"*80)
for count in sorted(by_count.keys()):
    scenarios_list = ", ".join(by_count[count])
    shape = count * 4 + 1
    print(f"  {count:2d} trains (shape {shape:3d}): Scenarios {scenarios_list}")
print("="*80 + "\n")

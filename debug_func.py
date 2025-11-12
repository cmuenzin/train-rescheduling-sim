import json
from engstellensim.evaluation.scenario_reports import aggregate_multi_seed_results

data = json.load(open('engstellensim/results/benchmark_results.json'))

scenario_a = [r for r in data if r['scenario_name'] == 'scenario_A' and r['dispatcher_name'] == 'RL-CONSERVATIVE']

print("Testing aggregate_multi_seed_results function:")
print("="*70)

result = aggregate_multi_seed_results(scenario_a)

print(f"\nFunction returned:")
for key, value in result.items():
    print(f"  {key}: {value}")

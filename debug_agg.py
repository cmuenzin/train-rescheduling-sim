import json
from pathlib import Path
from collections import defaultdict

data = json.load(open('engstellensim/results/benchmark_results.json'))

print("Scenario A - RL-CONSERVATIVE Analysis")
print("="*70)

scenario_a = [r for r in data if r['scenario_name'] == 'scenario_A' and r['dispatcher_name'] == 'RL-CONSERVATIVE']

# Show all seeds
for r in scenario_a:
    print(f"\nSeed {r['seed']}: success={r['success']}, completion={r['completion_rate']:.2f}")
    if 'raw_delays' in r:
        delays = r['raw_delays']
        delays_sorted = sorted(delays)
        idx = int(len(delays_sorted) * 0.95)
        recalc_p95 = delays_sorted[idx] if idx < len(delays_sorted) else delays_sorted[-1]
        print(f"  Seed p95: {recalc_p95:.2f} (from {len(delays)} trains)")

# Aggregation logic
successful = [r for r in scenario_a if r['success']]

print(f"\n✓ Successful seeds: {len(successful)} / {len(scenario_a)}")
print(f"✓ Success rate: {len(successful) / len(scenario_a) * 100:.0f}%")

all_delays = []
for r in successful:
    if 'raw_delays' in r:
        all_delays.extend(r['raw_delays'])

if all_delays:
    all_delays_sorted = sorted(all_delays)
    idx = int(len(all_delays_sorted) * 0.95)
    merged_p95 = all_delays_sorted[idx] if idx < len(all_delays_sorted) else all_delays_sorted[-1]
    print(f"\n✓ Merged from {len(all_delays)} total delays (from {len(successful)} successful seeds)")
    print(f"✓ New p95: {merged_p95:.2f}")
    print(f"✓ New max: {max(all_delays):.2f}")
    print(f"✓ New avg: {sum(all_delays)/len(all_delays):.2f}")

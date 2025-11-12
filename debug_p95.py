import json
import numpy as np

data = json.load(open('engstellensim/results/benchmark_results.json'))

print("="*70)
print("RL-BASELINE (Scenario A) - Check if p95=0 with max=1 is real")
print("="*70)

scenario_a = [r for r in data if r['scenario_name'] == 'scenario_A' and r['dispatcher_name'] == 'RL-BASELINE']

for r in scenario_a:
    print(f"\nSeed {r['seed']}:")
    print(f"  Stored metrics: avg={r['avg_delay']:.2f}, p95={r['p95_delay']:.2f}, max={r['max_delay']:.2f}")
    
    if 'raw_delays' in r:
        delays = r['raw_delays']
        print(f"  Raw delays ({len(delays)} trains): {delays}")
        # Recalculate p95
        if delays:
            sorted_delays = sorted(delays)
            idx = int(len(sorted_delays) * 0.95)
            recalc_p95 = sorted_delays[idx] if idx < len(sorted_delays) else sorted_delays[-1]
            print(f"  Recalculated p95 = {recalc_p95:.2f} (at index {idx})")
            print(f"  Recalculated max = {max(delays):.2f}")

print("\n" + "="*70)
print("RL-CONSERVATIVE (Scenario A) - Check p95=max relationship")
print("="*70)

scenario_a_cons = [r for r in data if r['scenario_name'] == 'scenario_A' and r['dispatcher_name'] == 'RL-CONSERVATIVE']

for r in scenario_a_cons:
    print(f"\nSeed {r['seed']}:")
    print(f"  Stored metrics: avg={r['avg_delay']:.2f}, p95={r['p95_delay']:.2f}, max={r['max_delay']:.2f}")
    
    if 'raw_delays' in r:
        delays = r['raw_delays']
        print(f"  Raw delays ({len(delays)} trains): {delays}")
        # Recalculate p95
        if delays:
            sorted_delays = sorted(delays)
            idx = int(len(sorted_delays) * 0.95)
            recalc_p95 = sorted_delays[idx] if idx < len(sorted_delays) else sorted_delays[-1]
            print(f"  Recalculated p95 = {recalc_p95:.2f} (at index {idx})")
            print(f"  Recalculated max = {max(delays):.2f}")

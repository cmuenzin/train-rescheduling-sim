import json

data = json.load(open('engstellensim/results/benchmark_results.json'))

print("="*70)
print("RL-CONSERVATIVE - Scenario A")
print("="*70)

rl_cons = [r for r in data if r['scenario_name'] == 'scenario_A' and r['dispatcher_name'] == 'RL-CONSERVATIVE']

for r in rl_cons:
    print(f"\nSeed {r['seed']}:")
    print(f"  raw_delays present: {'raw_delays' in r}")
    if 'raw_delays' in r:
        delays = r['raw_delays']
        print(f"  Number of trains: {len(delays)}")
        print(f"  Delays: {delays}")
        print(f"  Stored metrics: avg={r['avg_delay']:.2f}, p95={r['p95_delay']:.2f}, max={r['max_delay']:.2f}")
        
        # Recalculate p95
        if delays:
            delays_sorted = sorted(delays)
            idx = int(len(delays_sorted) * 0.95)
            recalc_p95 = delays_sorted[idx] if idx < len(delays_sorted) else delays_sorted[-1]
            print(f"  Recalculated p95 (index {idx}): {recalc_p95:.2f}")
    else:
        print(f"  ⚠ NO raw_delays! Using stored: avg={r['avg_delay']:.2f}, p95={r['p95_delay']:.2f}, max={r['max_delay']:.2f}")

print("\n" + "="*70)
print("Checking if raw_delays are being merged in scenario_reports.py")
print("="*70)

# Check what the aggregation will compute
print("\nMerging all raw_delays from 5 seeds:")
all_delays = []
for r in rl_cons:
    if 'raw_delays' in r:
        all_delays.extend(r['raw_delays'])

print(f"Total delays after merge: {len(all_delays)}")
print(f"Merged delays: {sorted(all_delays)}")

if all_delays:
    all_delays_sorted = sorted(all_delays)
    idx = int(len(all_delays_sorted) * 0.95)
    merged_p95 = all_delays_sorted[idx] if idx < len(all_delays_sorted) else all_delays_sorted[-1]
    print(f"\nRecalculated p95 from merged (index {idx}): {merged_p95:.2f}")
    print(f"Recalculated max from merged: {max(all_delays):.2f}")
    print(f"Recalculated avg from merged: {sum(all_delays)/len(all_delays):.2f}")

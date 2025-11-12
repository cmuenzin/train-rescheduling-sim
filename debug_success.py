import json

data = json.load(open('engstellensim/results/benchmark_results.json'))

rl_cons = [r for r in data if r['scenario_name'] == 'scenario_A' and r['dispatcher_name'] == 'RL-CONSERVATIVE']

print("RL-CONSERVATIVE - Success Status:")
for r in rl_cons:
    print(f"Seed {r['seed']}: success={r['success']}, completion={r['completion_rate']:.2f}")

successful = [r for r in rl_cons if r['success']]
print(f"\n✓ Successful: {len(successful)} / {len(rl_cons)}")
print(f"✓ These will be used in aggregation")

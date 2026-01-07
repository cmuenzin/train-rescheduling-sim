import json
import numpy as np

with open('engstellensim/results/benchmark_results.json') as f:
    results = json.load(f)

# Filter for all RL variants
rl_results = [r for r in results if 'RL' in r['dispatcher_name']]

# Group by scenario and dispatcher
by_scenario_dispatcher = {}
for r in rl_results:
    key = (r['scenario_name'], r['dispatcher_name'])
    if key not in by_scenario_dispatcher:
        by_scenario_dispatcher[key] = []
    by_scenario_dispatcher[key].append(r)

# Also get classical dispatchers for comparison
classical = ['FCFS', 'EDD', 'MIP']
classical_results = {disp: {} for disp in classical}

for r in results:
    if r['dispatcher_name'] in classical:
        scenario = r['scenario_name']
        if scenario not in classical_results[r['dispatcher_name']]:
            classical_results[r['dispatcher_name']][scenario] = r

print('='*100)
print('SCENARIO-wise COMPARISON (k=15 compatible scenarios only)')
print('='*100)

# Only show scenarios with k=15
k15_scenarios = ['scenario_A', 'scenario_B', 'scenario_H']

for scenario in sorted(k15_scenarios):
    print(f'\n{scenario.upper()}')
    print('-' * 100)
    
    # Classical dispatchers
    for disp in classical:
        if scenario in classical_results[disp]:
            r = classical_results[disp][scenario]
            print(f'  {disp:15s}: delay={r["avg_delay"]:6.3f} p95={r["p95_delay"]:6.1f} max={r["max_delay"]:6.1f} util={r["utilization"]*100:5.1f}% completion={r["completion_rate"]*100:5.1f}%')
    
    # RL dispatchers
    print()
    for rl_name in sorted(set(d for (s, d) in by_scenario_dispatcher.keys() if s == scenario)):
        key = (scenario, rl_name)
        if key in by_scenario_dispatcher:
            records = by_scenario_dispatcher[key]
            # Aggregate across seeds
            avg_delays = [r['avg_delay'] for r in records]
            p95_delays = [r['p95_delay'] for r in records]
            max_delays = [r['max_delay'] for r in records]
            utils = [r['utilization'] for r in records]
            completions = [r['completion_rate'] for r in records]
            
            print(f'  {rl_name:15s} ({len(records)} seeds):')
            print(f'    delay:      {np.mean(avg_delays):.3f} ± {np.std(avg_delays):.3f}  (range: {min(avg_delays):.3f} - {max(avg_delays):.3f})')
            print(f'    p95:        {np.mean(p95_delays):.3f} ± {np.std(p95_delays):.3f}')
            print(f'    max:        {np.mean(max_delays):.3f} ± {np.std(max_delays):.3f}')
            print(f'    util:       {np.mean(utils)*100:.1f}% ± {np.std(utils)*100:.1f}%')
            print(f'    completion: {np.mean(completions)*100:.1f}% ± {np.std(completions)*100:.1f}%')

print('\n' + '='*100)
print('CROSS-SCENARIO ANALYSIS for RL-CURRICULUM')
print('='*100)

rl_curriculum_by_scenario = by_scenario_dispatcher.get(('scenario_A', 'RL-CURRICULUM'), []) or \
                            by_scenario_dispatcher.get(('scenario_B', 'RL-CURRICULUM'), []) or \
                            by_scenario_dispatcher.get(('scenario_H', 'RL-CURRICULUM'), [])

all_curriculum = [r for (s, d), records in by_scenario_dispatcher.items() if d == 'RL-CURRICULUM' for r in records]

if all_curriculum:
    by_scenario_only = {}
    for r in all_curriculum:
        s = r['scenario_name']
        if s not in by_scenario_only:
            by_scenario_only[s] = []
        by_scenario_only[s].append(r)
    
    print('\nRL-CURRICULUM Performance Across Scenarios:')
    for scenario in sorted(by_scenario_only.keys()):
        records = by_scenario_only[scenario]
        avg_delay = np.mean([r['avg_delay'] for r in records])
        avg_completion = np.mean([r['completion_rate'] for r in records])
        print(f'  {scenario}: avg_delay={avg_delay:.3f}, completion={avg_completion*100:.1f}%')
else:
    print('No RL-CURRICULUM results found!')
    print(f'Available RL dispatchers: {set(d for (s, d) in by_scenario_dispatcher.keys())}')
    print(f'Available scenarios in RL: {set(s for (s, d) in by_scenario_dispatcher.keys())}')

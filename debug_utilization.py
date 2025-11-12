"""Debug script to understand utilization differences between dispatchers."""

import json
from pathlib import Path

# Load results
results_file = Path("engstellensim/results/benchmark_results.json")
with open(results_file) as f:
    results = json.load(f)

# Analyze each scenario
scenarios = set(r['scenario_name'] for r in results)

for scenario in sorted(scenarios):
    scenario_results = [r for r in results if r['scenario_name'] == scenario]
    
    print(f"\n{'='*120}")
    print(f"SCENARIO: {scenario.upper()}")
    print(f"{'='*120}")
    print(f"{'Dispatcher':<20} {'Completed':<10} {'Final_Time':<12} {'Util':<8} {'Avg_Delay':<12} {'Notes':<30}")
    print(f"{'-'*120}")
    
    # Group by dispatcher (average across seeds for RL)
    by_dispatcher = {}
    for r in scenario_results:
        disp = r['dispatcher_name']
        if disp not in by_dispatcher:
            by_dispatcher[disp] = []
        by_dispatcher[disp].append(r)
    
    for dispatcher_name in sorted(by_dispatcher.keys()):
        runs = by_dispatcher[dispatcher_name]
        
        # Classical: just 1 run (seed 42)
        # RL: multiple seeds
        if len(runs) == 1:
            r = runs[0]
            print(f"{dispatcher_name:<20} {r['completed_trains']:<10} {r['steps']:<12} "
                  f"{r['utilization']*100:>6.1f}% {r['avg_delay']:<12.2f} "
                  f"(Classical - seed 42)")
        else:
            # Average RL runs
            avg_time = sum(r['steps'] for r in runs) / len(runs)
            avg_util = sum(r['utilization'] for r in runs) / len(runs)
            avg_delay = sum(r['avg_delay'] for r in runs) / len(runs)
            avg_completed = sum(r['completed_trains'] for r in runs) / len(runs)
            
            print(f"{dispatcher_name:<20} {avg_completed:<10.1f} {avg_time:<12.1f} "
                  f"{avg_util*100:>6.1f}% {avg_delay:<12.2f} "
                  f"(RL - avg over {len(runs)} seeds)")
    
    # CRITICAL: Check correlation
    print(f"\n{'*'*120}")
    print("ANALYSIS:")
    print(f"{'*'*120}")
    
    classical = [r for r in scenario_results if r['strategy_type'] == 'greedy']
    rl = [r for r in scenario_results if r['strategy_type'] == 'rl']
    
    if classical and rl:
        classical_util = classical[0]['utilization']
        classical_delay = classical[0]['avg_delay']
        classical_time = classical[0]['steps']
        
        print(f"\nClassical baseline (FCFS/EDD/MIP):")
        print(f"  - Final time: {classical_time} steps")
        print(f"  - Utilization: {classical_util*100:.1f}%")
        print(f"  - Avg delay: {classical_delay:.2f}")
        
        print(f"\nRL strategies (sample):")
        for rl_strat in set(r['dispatcher_name'] for r in rl):
            rl_runs = [r for r in rl if r['dispatcher_name'] == rl_strat]
            avg_time = sum(r['steps'] for r in rl_runs) / len(rl_runs)
            avg_util = sum(r['utilization'] for r in rl_runs) / len(rl_runs)
            avg_delay = sum(r['avg_delay'] for r in rl_runs) / len(rl_runs)
            
            time_diff = ((avg_time - classical_time) / classical_time) * 100
            print(f"\n  {rl_strat}:")
            print(f"    - Final time: {avg_time:.1f} steps (Δ {time_diff:+.1f}%)")
            print(f"    - Utilization: {avg_util*100:.1f}%")
            print(f"    - Avg delay: {avg_delay:.2f}")
            print(f"    - ⚠️ ISSUE: Lower time ({avg_time:.1f} < {classical_time}) → higher util EVEN with same delays!")

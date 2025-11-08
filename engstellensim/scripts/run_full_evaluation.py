"""Comprehensive evaluation of all scenarios with all dispatchers."""

import sys
from pathlib import Path
from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher
from engstellensim.dispatchers.constraint_dispatcher import ConstraintDispatcher
from engstellensim.dispatchers.adaptive_dispatcher import AdaptiveDispatcher


class SimpleGreedyDispatcher:
    """Simple FCFS dispatcher for comparison."""
    def decide(self, env):
        waiting = [t for t in env.scenario.trains if t.status == "waiting"]
        return min(waiting, key=lambda t: t.release_time).id if waiting else -1


class SimpleLDDDispatcher:
    """Simple EDD dispatcher for comparison."""
    def decide(self, env):
        waiting = [t for t in env.scenario.trains if t.status == "waiting"]
        return min(waiting, key=lambda t: t.scheduled_slot).id if waiting else -1


class DispatcherEvaluator:
    """Evaluate dispatchers across all scenarios."""
    
    def __init__(self):
        # Find scenarios directory relative to this script
        import os
        script_dir = os.path.dirname(os.path.abspath(__file__))
        config_dir = os.path.join(os.path.dirname(script_dir), "config", "scenarios")
        self.config_dir = config_dir
        self.loader = YAMLScenarioLoader(self.config_dir)
        self.results = {}
    
    def run_scenario(self, scenario_name: str, dispatcher_name: str, dispatcher):
        """Run a single scenario with a dispatcher."""
        try:
            scenario = self.loader.load_scenario(scenario_name, seed=42)
            env = BottleneckEnv(scenario)
            env.reset()
            
            done = False
            steps = 0
            max_steps = 1000
            
            while not done and steps < max_steps:
                action = dispatcher.decide(env)
                
                if action == -1:
                    # No trains waiting, try to advance
                    env.time += 1
                    if env.time >= scenario.time_horizon:
                        done = True
                else:
                    obs, reward, done, info = env.step(action)
                
                steps += 1
            
            # Calculate metrics from scenario trains
            on_time_count = sum(1 for t in scenario.trains if t.status == "done" and t.delay <= 0)
            total_delay = sum(max(0, t.delay) for t in scenario.trains if t.status == "done")
            avg_delay = total_delay / len([t for t in scenario.trains if t.status == "done"]) if any(t.status == "done" for t in scenario.trains) else 0
            max_delay = max((t.delay for t in scenario.trains if t.status == "done"), default=0)
            
            return {
                "status": "OK",
                "steps": steps,
                "on_time": on_time_count,
                "total_trains": len(scenario.trains),
                "max_delay": max_delay,
                "avg_delay": avg_delay,
                "on_time_rate": (on_time_count / len(scenario.trains)) * 100,
            }
        
        except Exception as e:
            return {
                "status": "ERR",
                "error": str(e)[:50],
            }
    
    def run_all_evaluations(self):
        """Run evaluation for all scenarios and dispatchers."""
        scenarios = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"]
        
        dispatchers = {
            "FCFS": SimpleGreedyDispatcher(),
            "EDD": SimpleLDDDispatcher(),
            "Constraint": ConstraintDispatcher(),
            "Adaptive": AdaptiveDispatcher(),
        }
        
        total_runs = len(scenarios) * len(dispatchers)
        completed = 0
        
        print(f"\n{'='*80}")
        print("OPTION 3 PHASE 5d: COMPREHENSIVE EVALUATION")
        print(f"{'='*80}")
        print(f"\nRunning {total_runs} evaluations:")
        print(f"  Scenarios: {len(scenarios)} (A-L)")
        print(f"  Dispatchers: {len(dispatchers)}")
        print(f"\n{'-'*80}\n")
        
        for scenario_name in scenarios:
            print(f"Scenario {scenario_name.upper()}:")
            scenario_results = {}
            
            for disp_name, dispatcher in dispatchers.items():
                result = self.run_scenario(scenario_name, disp_name, dispatcher)
                scenario_results[disp_name] = result
                completed += 1
                
                # Print result
                if result["status"] == "OK":
                    print(f"  {disp_name:12s}: on_time={result['on_time']:2d}/{result['total_trains']:2d} "
                          f"({result['on_time_rate']:5.1f}%) "
                          f"max_delay={result['max_delay']:5.1f} "
                          f"avg_delay={result['avg_delay']:5.1f}")
                else:
                    print(f"  {disp_name:12s}: ERROR - {result.get('error', 'Unknown error')}")
                
                # Progress indicator
                progress = (completed / total_runs) * 100
                print(f"    [{progress:5.1f}% complete]", end="\r")
            
            self.results[scenario_name] = scenario_results
            print()  # Newline after scenario
        
        print(f"\n{'-'*80}\n")
        print(f"Completed {completed}/{total_runs} evaluations")
        
        return self.results
    
    def print_summary(self):
        """Print summary statistics."""
        print(f"\n{'='*80}")
        print("EVALUATION SUMMARY")
        print(f"{'='*80}\n")
        
        # Aggregate stats by dispatcher
        dispatcher_stats = {}
        
        for scenario_name, scenario_results in self.results.items():
            for disp_name, result in scenario_results.items():
                if disp_name not in dispatcher_stats:
                    dispatcher_stats[disp_name] = {
                        "successful": 0,
                        "total": 0,
                        "total_on_time": 0,
                        "total_trains": 0,
                        "total_avg_delay": 0.0,
                        "max_delay_max": 0.0,
                    }
                
                dispatcher_stats[disp_name]["total"] += 1
                
                if result["status"] == "OK":
                    dispatcher_stats[disp_name]["successful"] += 1
                    dispatcher_stats[disp_name]["total_on_time"] += result["on_time"]
                    dispatcher_stats[disp_name]["total_trains"] += result["total_trains"]
                    dispatcher_stats[disp_name]["total_avg_delay"] += result["avg_delay"]
                    dispatcher_stats[disp_name]["max_delay_max"] = max(
                        dispatcher_stats[disp_name]["max_delay_max"],
                        result["max_delay"]
                    )
        
        # Print dispatcher comparison
        print("Dispatcher Performance Summary:")
        print(f"\n{'Dispatcher':<15} {'Success':<10} {'On-Time %':<12} {'Avg Delay':<12} {'Max Delay':<12}")
        print("-" * 70)
        
        for disp_name in sorted(dispatcher_stats.keys()):
            stats = dispatcher_stats[disp_name]
            success_rate = (stats["successful"] / stats["total"]) * 100 if stats["total"] > 0 else 0
            
            if stats["successful"] > 0:
                on_time_rate = (stats["total_on_time"] / stats["total_trains"]) * 100 if stats["total_trains"] > 0 else 0
                avg_delay = stats["total_avg_delay"] / stats["successful"]
                max_delay = stats["max_delay_max"]
            else:
                on_time_rate = 0.0
                avg_delay = 0.0
                max_delay = 0.0
            
            print(f"{disp_name:<15} {success_rate:>7.1f}%   {on_time_rate:>9.1f}% "
                  f"{avg_delay:>10.2f}      {max_delay:>10.2f}")
        
        print(f"\n{'='*80}\n")


def main():
    """Main evaluation function."""
    evaluator = DispatcherEvaluator()
    evaluator.run_all_evaluations()
    evaluator.print_summary()


if __name__ == "__main__":
    main()

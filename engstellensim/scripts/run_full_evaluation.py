"""
─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Erzeuge eine umfassende Evaluation über alle verfügbaren Szenarien und
Dispatcher (Greedy, Constraint, Adaptive), mit konsistenter KPI-Erfassung
und robuster Laufsteuerung."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Szenario-Lader, Abbruchkriterien und KPI-Erfassung validiert
─────────────────────────────────────────────────────────────────────────────

Comprehensive evaluation of all scenarios with all dispatchers.
"""

import sys
from pathlib import Path
from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus
from engstellensim.dispatchers.greedy import GreedyDispatcher
from engstellensim.dispatchers.constraint_dispatcher import ConstraintDispatcher
from engstellensim.dispatchers.adaptive_dispatcher import AdaptiveDispatcher


class SimpleGreedyDispatcher:
    """Simple FCFS dispatcher for comparison."""
    def decide(self, env):
        # Check if bottleneck is free
        first_bn_id = env.bottlenecks[0].id if env.bottlenecks else 0
        if env.bottleneck_occupied_until[first_bn_id] >= env.time:
            return -1
        waiting = [t for t in env.trains if t.status == TrainStatus.WAITING]
        return min(waiting, key=lambda t: t.release_time).id if waiting else -1


class SimpleLDDDispatcher:
    """Simple EDD dispatcher for comparison."""
    def decide(self, env):
        # Check if bottleneck is free
        first_bn_id = env.bottlenecks[0].id if env.bottlenecks else 0
        if env.bottleneck_occupied_until[first_bn_id] >= env.time:
            return -1
        waiting = [t for t in env.trains if t.status == TrainStatus.WAITING]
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
            max_steps = 10000  # Increased to allow full simulation
            
            # Run full simulation until all trains done or time horizon reached
            while not done and steps < max_steps:
                action = dispatcher.decide(env)
                
                # Convert -1 to None for env.step()
                action_for_env = None if action == -1 else action
                obs, reward, done, info = env.step(action_for_env)
                
                steps += 1
            
            # Get final stats
            stats = env.get_completion_stats()
            
            return {
                "status": "OK",
                "dispatcher": dispatcher_name,
                "scenario": scenario_name,
                "steps": steps,
                "completed_trains": stats["completed_trains"],
                "total_trains": stats["total_trains"],
                "max_delay": stats["max_delay"],
                "avg_delay": stats["avg_delay"],
                "final_time": stats["final_time"],
            }
        
        except Exception as e:
            import traceback
            return {
                "status": "ERR",
                "dispatcher": dispatcher_name,
                "scenario": scenario_name,
                "error": str(e)[:100],
                "traceback": traceback.format_exc()[:200],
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
                    print(f"  {disp_name:12s}: completed={result['completed_trains']:2d}/{result['total_trains']:2d} "
                          f"max_delay={result['max_delay']:7.1f} "
                          f"avg_delay={result['avg_delay']:7.1f} "
                          f"steps={result['steps']:4d}")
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
                        "completed_trains_total": 0,
                        "total_trains": 0,
                        "avg_delay_sum": 0.0,
                        "max_delay_max": 0.0,
                    }
                
                dispatcher_stats[disp_name]["total"] += 1
                
                if result["status"] == "OK":
                    dispatcher_stats[disp_name]["successful"] += 1
                    dispatcher_stats[disp_name]["completed_trains_total"] += result["completed_trains"]
                    dispatcher_stats[disp_name]["total_trains"] += result["total_trains"]
                    dispatcher_stats[disp_name]["avg_delay_sum"] += result["avg_delay"]
                    dispatcher_stats[disp_name]["max_delay_max"] = max(
                        dispatcher_stats[disp_name]["max_delay_max"],
                        result["max_delay"]
                    )
        
        # Print dispatcher comparison
        print("Dispatcher Performance Summary:")
        print(f"\n{'Dispatcher':<15} {'Success':<10} {'Completed':<15} {'Avg Delay':<12} {'Max Delay':<12}")
        print("-" * 70)
        
        for disp_name in sorted(dispatcher_stats.keys()):
            stats = dispatcher_stats[disp_name]
            success_rate = (stats["successful"] / stats["total"]) * 100 if stats["total"] > 0 else 0
            
            if stats["successful"] > 0:
                completed_rate = (stats["completed_trains_total"] / stats["total_trains"]) * 100 if stats["total_trains"] > 0 else 0
                avg_delay = stats["avg_delay_sum"] / stats["successful"]
                max_delay = stats["max_delay_max"]
            else:
                completed_rate = 0.0
                avg_delay = 0.0
                max_delay = 0.0
            
            print(f"{disp_name:<15} {success_rate:>7.1f}%   {completed_rate:>11.1f}% "
                  f"{avg_delay:>10.2f}      {max_delay:>10.2f}")
        
        print(f"\n{'='*80}\n")


def main():
    """Main evaluation function."""
    evaluator = DispatcherEvaluator()
    evaluator.run_all_evaluations()
    evaluator.print_summary()


if __name__ == "__main__":
    main()

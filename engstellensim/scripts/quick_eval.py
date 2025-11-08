"""Quick evaluation: Check all scenarios and dispatchers work together."""

from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.scenario import TrainStatus
from engstellensim.dispatchers.constraint_dispatcher import ConstraintDispatcher
from engstellensim.dispatchers.adaptive_dispatcher import AdaptiveDispatcher
from pathlib import Path


class SimpleGreedyDispatcher:
    """Simple FCFS dispatcher."""
    def decide(self, env):
        # Check if bottleneck is free
        first_bn_id = env.bottlenecks[0].id if env.bottlenecks else 0
        if env.bottleneck_occupied_until[first_bn_id] >= env.time:
            return -1
        waiting = [t for t in env.trains if t.status == TrainStatus.WAITING]
        return min(waiting, key=lambda t: t.release_time).id if waiting else -1


class SimpleLDDDispatcher:
    """Simple EDD dispatcher."""
    def decide(self, env):
        # Check if bottleneck is free
        first_bn_id = env.bottlenecks[0].id if env.bottlenecks else 0
        if env.bottleneck_occupied_until[first_bn_id] >= env.time:
            return -1
        waiting = [t for t in env.trains if t.status == TrainStatus.WAITING]
        return min(waiting, key=lambda t: t.scheduled_slot).id if waiting else -1


def main():
    """Quick evaluation of all scenarios and dispatchers."""
    
    # Load scenarios - use absolute path
    import os
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_dir = os.path.join(os.path.dirname(script_dir), "config", "scenarios")
    loader = YAMLScenarioLoader(config_dir)
    
    scenarios = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"]
    dispatchers = {
        "FCFS": SimpleGreedyDispatcher(),
        "EDD": SimpleLDDDispatcher(),
        "Constraint": ConstraintDispatcher(),
        "Adaptive": AdaptiveDispatcher(),
    }
    
    print("\n" + "="*80)
    print("OPTION 3 QUICK EVALUATION")
    print("="*80 + "\n")
    
    print(f"Testing {len(scenarios)} scenarios with {len(dispatchers)} dispatchers...\n")
    
    total_tests = len(scenarios) * len(dispatchers)
    successful = 0
    
    for scenario_name in scenarios:
        print(f"Scenario {scenario_name.upper()}: ", end="")
        
        try:
            scenario = loader.load_scenario(scenario_name, seed=42)
            
            # Test each dispatcher can make a decision
            for disp_name, dispatcher in dispatchers.items():
                from engstellensim.env.core_env import BottleneckEnv
                env = BottleneckEnv(scenario)
                env.reset()
                
                # Try to make a decision
                action = dispatcher.decide(env)
                
                # Action should be -1 or valid train ID
                assert action == -1 or (0 <= action < len(scenario.trains)), f"Invalid action: {action}"
                
                successful += 1
            
            print("[OK] All dispatchers work")
        
        except Exception as e:
            print(f"[ERROR] {str(e)[:50]}")
    
    print(f"\n{'-'*80}")
    print(f"RESULTS: {successful}/{total_tests} tests passed")
    print(f"{'='*80}\n")
    
    if successful == total_tests:
        print("SUCCESS: All scenarios and dispatchers compatible!")
        print("Ready for full evaluation and documentation.")
        return 0
    else:
        print("FAILURE: Some tests failed.")
        return 1


if __name__ == "__main__":
    exit(main())

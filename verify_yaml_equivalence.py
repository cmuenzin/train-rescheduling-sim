"""Verify that YAML scenarios match Python generator scenarios."""

from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env import scenario as scenario_module
from pathlib import Path


def verify_scenario_equivalence():
    """
    Load same scenario from both YAML and Python generators.
    Compare if they produce identical results with same seed.
    """
    
    # Map scenario names to generator functions
    scenario_generators = {
        "a": scenario_module.create_realistic_scenario,
        "b": scenario_module.create_scenario_b,
        "c": scenario_module.create_scenario_c,
        "d": scenario_module.create_scenario_d,
        "e": scenario_module.create_scenario_e,
        "f": scenario_module.create_scenario_f,
        "g": scenario_module.create_scenario_g,
        "h": scenario_module.create_scenario_h,
    }
    
    # Initialize loader
    config_dir = Path(__file__).parent / "engstellensim" / "config" / "scenarios"
    loader = YAMLScenarioLoader(str(config_dir))
    
    results = {}
    
    for name, generator_func in scenario_generators.items():
        # Load from YAML
        yaml_scenario = loader.load_scenario(name, seed=42)
        
        # Generate from Python
        py_scenario = generator_func()
        
        # Compare
        yaml_trains = sorted([(t.release_time, t.scheduled_slot) for t in yaml_scenario.trains])
        py_trains = sorted([(t.release_time, t.scheduled_slot) for t in py_scenario.trains])
        
        matches = yaml_trains == py_trains
        num_trains_match = len(yaml_scenario.trains) == len(py_scenario.trains)
        
        results[name] = {
            "yaml_trains": len(yaml_scenario.trains),
            "py_trains": len(py_scenario.trains),
            "num_match": num_trains_match,
            "trains_match": matches,
            "status": "✓ PASS" if (num_trains_match and matches) else "✗ FAIL"
        }
        
        print(f"Scenario {name.upper()}:")
        print(f"  YAML trains: {len(yaml_scenario.trains)}")
        print(f"  Python trains: {len(py_scenario.trains)}")
        print(f"  Train distributions match: {matches}")
        print(f"  {results[name]['status']}")
        print()
    
    # Summary
    passed = sum(1 for r in results.values() if r["trains_match"] and r["num_match"])
    total = len(results)
    print(f"\n{'='*50}")
    print(f"SUMMARY: {passed}/{total} scenarios match perfectly")
    print(f"{'='*50}")
    
    return results


if __name__ == "__main__":
    verify_scenario_equivalence()

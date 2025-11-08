"""Test YAML scenarios can be loaded and executed."""

from engstellensim.config.scenario_loader import YAMLScenarioLoader
from pathlib import Path


def test_yaml_scenarios_load():
    """Test loading all YAML scenarios."""
    
    config_dir = Path(__file__).parent / "engstellensim" / "config" / "scenarios"
    loader = YAMLScenarioLoader(str(config_dir))
    
    scenarios = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"]
    
    print(f"\n{'='*60}")
    print("YAML Scenario Loading Test")
    print(f"{'='*60}\n")
    
    results = {}
    
    for scenario_name in scenarios:
        try:
            scenario = loader.load_scenario(scenario_name, seed=42)
            
            # Validate scenario
            assert len(scenario.trains) > 0, "No trains loaded"
            assert len(scenario.bottlenecks) > 0, "No bottlenecks"
            assert scenario.time_horizon > 0, "Invalid time horizon"
            
            # Check train validity
            for train in scenario.trains:
                assert train.release_time >= 0, "Invalid release time"
                assert train.scheduled_slot >= train.release_time, "Deadline before release"
            
            results[scenario_name] = {
                "status": "✓ SUCCESS",
                "trains": len(scenario.trains),
                "time_horizon": scenario.time_horizon,
                "max_release": max(t.release_time for t in scenario.trains),
                "max_deadline": max(t.scheduled_slot for t in scenario.trains),
            }
            
            print(f"Scenario {scenario_name.upper()}: ✓")
            print(f"  Trains: {len(scenario.trains)}")
            print(f"  Horizon: {scenario.time_horizon}")
            print(f"  Release: [0, {max(t.release_time for t in scenario.trains)}]")
            print(f"  Deadline: [0, {max(t.scheduled_slot for t in scenario.trains)}]")
            
        except Exception as e:
            results[scenario_name] = {
                "status": f"✗ FAILED: {str(e)[:60]}",
            }
            print(f"Scenario {scenario_name.upper()}: ✗ - {str(e)[:60]}")
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    
    successful = sum(1 for r in results.values() if r["status"].startswith("✓"))
    total = len(scenarios)
    print(f"\n✓ {successful}/{total} scenarios loaded successfully")
    
    return results


if __name__ == "__main__":
    test_yaml_scenarios_load()

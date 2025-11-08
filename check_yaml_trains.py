"""Check YAML scenario train counts."""
from engstellensim.config.scenario_loader import YAMLScenarioLoader

loader = YAMLScenarioLoader('engstellensim/config/scenarios')

for name in ['A', 'B', 'H']:
    try:
        s = loader.load_scenario(f'scenario_{name}', 42)
        print(f"Scenario {name}: {len(s.trains):2d} trains (shape {len(s.trains)*4+1:3d})")
    except Exception as e:
        print(f"Scenario {name}: ERROR - {e}")

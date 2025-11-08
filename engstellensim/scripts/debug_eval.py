"""Debug evaluation - detailed trace of one scenario."""

import os
from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.constraint_dispatcher import ConstraintDispatcher

# Setup
script_dir = os.path.dirname(os.path.abspath(__file__))
config_dir = os.path.join(os.path.dirname(script_dir), "config", "scenarios")
loader = YAMLScenarioLoader(config_dir)

# Load scenario A
print("Loading Scenario A...")
scenario = loader.load_scenario("a", seed=42)

print(f"Scenario loaded:")
print(f"  Trains: {len(scenario.trains)}")
print(f"  Time horizon: {scenario.time_horizon}")
print(f"  Bottlenecks: {len(scenario.bottlenecks)}")
print()

# Create environment
env = BottleneckEnv(scenario)
env.reset()

print(f"Environment after reset:")
print(f"  env.trains count: {len(env.trains)}")
print(f"  scenario.trains count: {len(env.scenario.trains)}")
print(f"  Current time: {env.time}")

# Check first train
if env.trains:
    t = env.trains[0]
    print(f"  First train status: {t.status} (type: {type(t.status)})")
    print(f"  First train release_time: {t.release_time}")

if env.scenario.trains:
    t = env.scenario.trains[0]
    print(f"  Scenario first train status: {t.status} (type: {type(t.status)})")
    print(f"  Scenario first train release_time: {t.release_time}")

print()

# Run 10 steps with trace
dispatcher = ConstraintDispatcher()

for step in range(200):
    # Check status BEFORE action
    waiting = sum(1 for t in env.trains if t.status.value == "WAITING")
    in_bn = sum(1 for t in env.trains if t.status.value == "IN_BOTTLENECK")
    done = sum(1 for t in env.trains if t.status.value == "DONE")
    not_arrived = sum(1 for t in env.trains if t.status.value == "NOT_ARRIVED")
    
    action = dispatcher.decide(env)
    
    # Convert -1 to None for env.step()
    action_for_env = None if action == -1 else action
    
    # Always use env.step() to advance time
    obs, reward, episode_done, info = env.step(action_for_env)
    
    if step % 20 == 0 or waiting > 0:
        action_str = f"train {action}" if action != -1 else "NO DISPATCH"
        print(f"Step {step:3d}: time={env.time:3d}, waiting={waiting}, in_bn={in_bn}, done={done}, not_arrived={not_arrived} - {action_str}")
    
    if episode_done:
        print(f"Episode done at step {step}")
        break

print()
print(f"Final status:")
print(f"  Current time: {env.time}")
print(f"  Time horizon: {scenario.time_horizon}")
for status in ["NOT_ARRIVED", "WAITING", "IN_BOTTLENECK", "DONE"]:
    trains = [t for t in env.trains if t.status.value == status]
    print(f"  {status}: {len(trains)}")
    if status == "DONE" and trains:
        for t in trains[:3]:
            delay = max(0, t.exit_time - t.scheduled_slot)
            print(f"    Train {t.id}: exit_time={t.exit_time}, scheduled={t.scheduled_slot}, delay={delay}")

# Get stats
stats = env.get_completion_stats()
print()
print(f"Final statistics:")
for key, value in stats.items():
    print(f"  {key}: {value}")

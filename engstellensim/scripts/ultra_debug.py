"""Ultra-simple debug - just check what happens to trains."""

import os
from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus

# Load scenario A
script_dir = os.path.dirname(os.path.abspath(__file__))
config_dir = os.path.join(os.path.dirname(script_dir), "config", "scenarios")
loader = YAMLScenarioLoader(config_dir)
scenario = loader.load_scenario("a", seed=42)

print("=== SCENARIO LOADED ===")
print(f"scenario.trains: {len(scenario.trains)}")
for i, t in enumerate(scenario.trains[:3]):
    print(f"  Train {i}: id={t.id}, release={t.release_time}, status={t.status}")

# Create env
env = BottleneckEnv(scenario)
print("\n=== AFTER ENV CREATION ===")
print(f"env.trains: {len(env.trains)}")
print(f"env.scenario.trains: {len(env.scenario.trains)}")
print(f"Are they the same object? {env.trains is env.scenario.trains}")
print(f"env.trains[0] is scenario.trains[0]? {env.trains[0] is scenario.trains[0]}")

# Reset
obs = env.reset()
print("\n=== AFTER RESET ===")
print(f"env.trains: {len(env.trains)}")
print(f"env.scenario.trains: {len(env.scenario.trains)}")
for i, t in enumerate(env.trains[:3]):
    print(f"  env.trains[{i}]: id={t.id}, release={t.release_time}, status={t.status}")
for i, t in enumerate(env.scenario.trains[:3]):
    print(f"  scenario.trains[{i}]: id={t.id}, release={t.release_time}, status={t.status}")

# Check dispatcher access
print("\n=== DISPATCHER VIEW ===")
waiting_in_env = [t for t in env.trains if t.status == TrainStatus.WAITING]
waiting_in_scenario = [t for t in env.scenario.trains if t.status == TrainStatus.WAITING]
not_arrived_in_env = [t for t in env.trains if t.status == TrainStatus.NOT_ARRIVED]
not_arrived_in_scenario = [t for t in env.scenario.trains if t.status == TrainStatus.NOT_ARRIVED]

print(f"Waiting in env.trains: {len(waiting_in_env)}")
print(f"Waiting in scenario.trains: {len(waiting_in_scenario)}")
print(f"Not arrived in env.trains: {len(not_arrived_in_env)}")
print(f"Not arrived in scenario.trains: {len(not_arrived_in_scenario)}")

# Now step once with None
print("\n=== AFTER FIRST STEP (time=0->1) ===")
obs, reward, done, info = env.step(None)
print(f"env.time: {env.time}")
print(f"env.trains: {len(env.trains)}")

waiting_in_env = [t for t in env.trains if t.status == TrainStatus.WAITING]
not_arrived_in_env = [t for t in env.trains if t.status == TrainStatus.NOT_ARRIVED]
print(f"Waiting: {len(waiting_in_env)}")
print(f"Not arrived: {len(not_arrived_in_env)}")

if waiting_in_env:
    print(f"First waiting train: id={waiting_in_env[0].id}, release={waiting_in_env[0].release_time}")
if not_arrived_in_env:
    print(f"First not-arrived train: id={not_arrived_in_env[0].id}, release={not_arrived_in_env[0].release_time}")

# Step until time=5 (should have trains by then)
print("\n=== STEPPING TO TIME=5 ===")
for _ in range(4):
    obs, reward, done, info = env.step(None)
    waiting = [t for t in env.trains if t.status == TrainStatus.WAITING]
    print(f"time={env.time}: waiting={len(waiting)}, not_arrived={len([t for t in env.trains if t.status == TrainStatus.NOT_ARRIVED])}")
    if waiting:
        print(f"  First waiting: id={waiting[0].id}")
        break

# Now test with actual dispatcher
print("\n=== TESTING WITH CONSTRAINT DISPATCHER ===")
from engstellensim.dispatchers.constraint_dispatcher import ConstraintDispatcher

env2 = BottleneckEnv(scenario)
env2.reset()
dispatcher = ConstraintDispatcher()

for step in range(50):
    action = dispatcher.decide(env2)
    action_for_env = None if action == -1 else action
    obs, reward, done, info = env2.step(action_for_env)
    
    if step % 10 == 0 or action != -1:
        waiting = len([t for t in env2.trains if t.status == TrainStatus.WAITING])
        in_bn = len([t for t in env2.trains if t.status == TrainStatus.IN_BOTTLENECK])
        completed = len([t for t in env2.trains if t.status == TrainStatus.DONE])
        print(f"Step {step:2d} (t={env2.time:2d}): action={action:2d}, waiting={waiting}, in_bn={in_bn}, done={completed}")
    
    if done:
        print(f"Episode done at step {step}")
        break

stats = env2.get_completion_stats()
print(f"\nFinal stats: {stats['completed_trains']}/{stats['total_trains']} completed")
print(f"  avg_delay: {stats['avg_delay']:.1f}, max_delay: {stats['max_delay']:.1f}")

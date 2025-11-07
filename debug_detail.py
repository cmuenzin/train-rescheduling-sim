from engstellensim.env.scenario import create_linear_network_scenario
from engstellensim.env.core_env import BottleneckEnv, TrainStatus

scenario = create_linear_network_scenario(num_trains=15, num_bottlenecks=3, seed=42)
env = BottleneckEnv(scenario)

obs = env.reset()
print(f"After reset:\n  obs['waiting_trains']={obs['waiting_trains']}\n  train_current_bottleneck={env.train_current_bottleneck}\n")

# Step 0
print("=== Calling step(0) (dispatch train 0) ===")
obs, _, _, info = env.step(0)
print(f"After step(0):\n  obs['waiting_trains']={obs['waiting_trains']}\n  train_current_bottleneck={env.train_current_bottleneck}")
train0 = env.trains[0]
print(f"  Train 0: status={train0.status}, entry_time={train0.entry_time}, exit_time={train0.exit_time}\n")

# Step 1
print("=== Calling step(None) ===")
obs, _, _, info = env.step(None)
print(f"After step(1):\n  obs['waiting_trains']={obs['waiting_trains']}\n  train_current_bottleneck={env.train_current_bottleneck}")
print(f"  Train 0: status={train0.status}, entry_time={train0.entry_time}, exit_time={train0.exit_time}\n")

# Step 2
print("=== Calling step(None) ===")
obs, _, _, info = env.step(None)
print(f"After step(2):\n  obs['waiting_trains']={obs['waiting_trains']}\n  train_current_bottleneck={env.train_current_bottleneck}")
print(f"  Train 0: status={train0.status}, entry_time={train0.entry_time}, exit_time={train0.exit_time}\n")

# Step 3 - THIS IS WHERE IT FAILS
print("=== Calling step(None) since obs says no waiting trains ===")
obs, _, _, info = env.step(None)
print(f"After step(3):\n  obs['waiting_trains']={obs['waiting_trains']}\n  train_current_bottleneck={env.train_current_bottleneck}")
print(f"  Train 0: status={train0.status}, entry_time={train0.entry_time}, exit_time={train0.exit_time}\n")

# Step 4 - NOW train should be at BN 1
print("=== Step 4 - Train arrives at BN 1 ===")
obs, _, _, info = env.step(None)
print(f"After step(4):\n  obs['waiting_trains']={obs['waiting_trains']}\n  train_current_bottleneck={env.train_current_bottleneck}")
print(f"  Train 0: status={train0.status}")

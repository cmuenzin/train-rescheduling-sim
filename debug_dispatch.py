from engstellensim.env.scenario import create_linear_network_scenario
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher

scenario = create_linear_network_scenario(num_trains=15, num_bottlenecks=3, seed=42)
env = BottleneckEnv(scenario)
dispatcher = GreedyDispatcher(env, strategy="fcfs")

obs = env.reset()
print(f"After reset: time={env.time}, bottleneck_free={obs['bottleneck_free']}")
print(f"Obs waiting trains: {obs['waiting_trains']}")
print(f"Train current bottleneck: {env.train_current_bottleneck}")

for step in range(10):
    print(f"\n=== Step {step} ===")
    print(f"Before action - obs waiting: {obs['waiting_trains']}")
    for train_id in obs['waiting_trains']:
        train = env._get_train_by_id(train_id)
        print(f"  Train {train_id}: current_bn={env.train_current_bottleneck.get(train_id)}")
    
    # Select action
    waiting_at_first_bn = obs.get("waiting_trains", [])
    if waiting_at_first_bn:
        trains_to_consider = [t for t in env.trains if t.id in waiting_at_first_bn]
        selected = min(trains_to_consider, key=lambda t: (t.release_time, t.id))
        action = selected.id
        print(f"Selected action: {action}")
    else:
        action = None
        print(f"No waiting trains, action=None")
    
    # Check bottleneck free
    if action is not None and not obs["bottleneck_free"]:
        action = None
        print(f"Bottleneck occupied, setting action=None")
    
    obs, reward, done, info = env.step(action)
    print(f"After step: time={env.time}, obs waiting={obs['waiting_trains']}")
    
    if done:
        print("Episode done")
        break


from engstellensim.env.scenario import create_simple_scenario, create_linear_network_scenario

s1 = create_simple_scenario(num_trains=15, seed=42)
s2 = create_linear_network_scenario(num_trains=15, num_bottlenecks=3, seed=42)

print(f'Simple: {len(s1.bottlenecks)} bottleneck(s)')
print(f'Linear: {len(s2.bottlenecks)} bottleneck(s), {len(s2.links)} link(s)')

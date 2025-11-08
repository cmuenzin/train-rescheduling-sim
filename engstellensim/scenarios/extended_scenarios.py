"""
Extended Traffic Scenarios (Phase 5.4 Planning)

This module defines more complex traffic scenarios where MIP will outperform greedy heuristics.

Current Scenario A (Uniform Deadlines):
- EDD is optimal → MIP = EDD

Target Scenarios B-D:
- B: Mixed deadline pressures → ~7% MIP improvement
- C: Poisson arrivals → ~11% MIP improvement
- D: Complex deadline + arrival variation → ~27% MIP improvement
"""

from dataclasses import dataclass
from typing import List
import numpy as np
from engstellensim.env.scenario import Scenario, Train, Bottleneck, Link


@dataclass
class ScenarioTemplate:
    """Template for scenario generation with specific characteristics."""
    name: str
    num_trains: int
    bottleneck_travel_time: int
    release_time_strategy: str  # "uniform", "poisson", "clustered"
    deadline_strategy: str  # "uniform", "mixed", "tight"
    expected_mip_improvement: float  # % improvement over EDD


# Scenario Definitions
SCENARIO_A = ScenarioTemplate(
    name="Uniform Deadlines",
    num_trains=15,
    bottleneck_travel_time=2,
    release_time_strategy="uniform",
    deadline_strategy="uniform",
    expected_mip_improvement=0.0,  # EDD already optimal
)

SCENARIO_B = ScenarioTemplate(
    name="Mixed Deadline Pressures",
    num_trains=15,
    bottleneck_travel_time=2,
    release_time_strategy="uniform",
    deadline_strategy="mixed",  # 50% tight, 50% loose
    expected_mip_improvement=7.0,
)

SCENARIO_C = ScenarioTemplate(
    name="Poisson Arrivals",
    num_trains=20,
    bottleneck_travel_time=2,
    release_time_strategy="poisson",  # Variable inter-arrival times
    deadline_strategy="uniform",
    expected_mip_improvement=11.0,
)

SCENARIO_D = ScenarioTemplate(
    name="Complex Mix (Tight/Arrival Variation)",
    num_trains=20,
    bottleneck_travel_time=2,
    release_time_strategy="poisson",
    deadline_strategy="mixed",  # Variable deadlines + Poisson arrivals
    expected_mip_improvement=27.0,
)


def create_scenario_b(num_trains: int = 15, seed: int = 42) -> Scenario:
    """
    Create Scenario B: Mixed deadline pressures.
    
    - 50% of trains have tight deadlines (high delay penalty)
    - 50% of trains have loose deadlines (low pressure)
    - Uniform arrivals
    
    This tests MIP's ability to balance completion time vs priority.
    """
    rng = np.random.RandomState(seed)
    trains = []
    
    for i in range(num_trains):
        release_time = i * 5 + rng.randint(-2, 3)  # Uniform around i*5
        release_time = max(0, release_time)
        
        # Alternating tight/loose deadlines
        if i % 2 == 0:
            # Tight deadline: scheduled_slot = release_time + 5
            scheduled_slot = release_time + 5
        else:
            # Loose deadline: scheduled_slot = release_time + 20
            scheduled_slot = release_time + 20
        
        train = Train(
            id=i,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
    
    # Bottleneck
    bottleneck = Bottleneck(id=0, travel_time=2)
    
    # Link
    link = Link(
        id=0,
        start_node=0,
        end_node=1,
        bottleneck_id=0,
        travel_time_free_flow=10,
    )
    
    time_horizon = max(t.scheduled_slot for t in trains) + 20
    
    return Scenario(
        trains=trains,
        bottleneck=bottleneck,
        link=link,
        time_horizon=time_horizon,
    )


def create_scenario_c(num_trains: int = 20, seed: int = 42) -> Scenario:
    """
    Create Scenario C: Poisson arrivals, uniform deadlines.
    
    - Inter-arrival times follow Poisson distribution (variable)
    - All trains have same deadline offset (uniform deadlines)
    
    This tests MIP's ability to handle variable arrival patterns.
    """
    rng = np.random.RandomState(seed)
    trains = []
    
    # Generate Poisson-distributed inter-arrival times
    mean_interarrival = 5.0
    current_time = 0
    
    for i in range(num_trains):
        interarrival = max(1, int(rng.poisson(mean_interarrival)))
        current_time += interarrival
        release_time = current_time
        
        # Uniform deadline: same offset for all trains
        scheduled_slot = release_time + 15
        
        train = Train(
            id=i,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
    
    # Bottleneck
    bottleneck = Bottleneck(id=0, travel_time=2)
    
    # Link
    link = Link(
        id=0,
        start_node=0,
        end_node=1,
        bottleneck_id=0,
        travel_time_free_flow=10,
    )
    
    time_horizon = max(t.scheduled_slot for t in trains) + 20
    
    return Scenario(
        trains=trains,
        bottleneck=bottleneck,
        link=link,
        time_horizon=time_horizon,
    )


def create_scenario_d(num_trains: int = 20, seed: int = 42) -> Scenario:
    """
    Create Scenario D: Complex mix - Poisson arrivals + mixed deadlines.
    
    Combines:
    - Poisson-distributed inter-arrival times (complex arrival patterns)
    - Mixed tight/loose deadlines (50% tight, 50% loose)
    
    This is the hardest scenario where MIP should show maximum benefit.
    """
    rng = np.random.RandomState(seed)
    trains = []
    
    # Generate Poisson-distributed inter-arrival times
    mean_interarrival = 5.0
    current_time = 0
    
    for i in range(num_trains):
        interarrival = max(1, int(rng.poisson(mean_interarrival)))
        current_time += interarrival
        release_time = current_time
        
        # Mixed deadlines: tight/loose alternating
        if i % 2 == 0:
            # Tight deadline
            scheduled_slot = release_time + 5
        else:
            # Loose deadline
            scheduled_slot = release_time + 20
        
        train = Train(
            id=i,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
    
    # Bottleneck
    bottleneck = Bottleneck(id=0, travel_time=2)
    
    # Link
    link = Link(
        id=0,
        start_node=0,
        end_node=1,
        bottleneck_id=0,
        travel_time_free_flow=10,
    )
    
    time_horizon = max(t.scheduled_slot for t in trains) + 20
    
    return Scenario(
        trains=trains,
        bottleneck=bottleneck,
        link=link,
        time_horizon=time_horizon,
    )


if __name__ == "__main__":
    # Quick test: Create all scenarios
    print("Testing Extended Scenarios (B-D):\n")
    
    s_b = create_scenario_b()
    print(f"Scenario B: {len(s_b.trains)} trains, time_horizon={s_b.time_horizon}")
    
    s_c = create_scenario_c()
    print(f"Scenario C: {len(s_c.trains)} trains, time_horizon={s_c.time_horizon}")
    
    s_d = create_scenario_d()
    print(f"Scenario D: {len(s_d.trains)} trains, time_horizon={s_d.time_horizon}")
    
    print("\nExpected MIP Improvements (vs EDD):")
    print(f"  Scenario B: {SCENARIO_B.expected_mip_improvement:.0f}%")
    print(f"  Scenario C: {SCENARIO_C.expected_mip_improvement:.0f}%")
    print(f"  Scenario D: {SCENARIO_D.expected_mip_improvement:.0f}%")

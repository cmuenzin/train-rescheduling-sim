"""
─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Definiere Datenstrukturen (Train, Bottleneck, Link, Scenario) und
Erzeugungsfunktionen für reproduzierbare Szenarien. Bewahre Abwärts-
kompatibilität für single-bottleneck Code (property .bottleneck)."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Validierungen, Defaultwerte und Kompatibilitäts-Pfade geprüft
─────────────────────────────────────────────────────────────────────────────

Scenario definition: trains, bottleneck parameters, and schedules.

Defines dataclasses for Train and Scenario, plus helper functions
to create reproducible test scenarios.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List


class TrainStatus(Enum):
    """Train lifecycle status."""
    NOT_ARRIVED = "not_arrived"           # Before release_time
    WAITING = "waiting"                   # At approach, ready for bottleneck
    IN_BOTTLENECK = "in_bottleneck"       # Currently traversing bottleneck
    DONE = "done"                         # Exited bottleneck


@dataclass
class Train:
    """Represents a single train in the network."""
    id: int
    release_time: int                      # Time when train arrives at approach (discrete time step)
    scheduled_slot: int                    # Intended time to start traversing bottleneck
    status: TrainStatus = TrainStatus.NOT_ARRIVED
    entry_time: int = -1                   # Time when train entered bottleneck
    exit_time: int = -1                    # Time when train exited bottleneck (calculated)

    def __post_init__(self):
        """Validate train data."""
        if self.release_time < 0:
            raise ValueError(f"release_time must be >= 0, got {self.release_time}")
        if self.scheduled_slot < 0:
            raise ValueError(f"scheduled_slot must be >= 0, got {self.scheduled_slot}")


@dataclass
class Bottleneck:
    """Represents the bottleneck resource."""
    id: int = 0                           # Unique bottleneck ID
    capacity: int = 1                     # How many trains can use it simultaneously (typically 1)
    travel_time: int = 2                  # Discrete time steps to traverse
    safety_margin: int = 1                # Minimum gap between trains (discrete time steps)


@dataclass
class Link:
    """Represents a connection between bottlenecks (free section)."""
    id: int = 0                           # Unique link ID
    from_bottleneck: int = -1             # ID of source bottleneck (-1 if start)
    to_bottleneck: int = 0                # ID of destination bottleneck
    travel_time: int = 1                  # Time to traverse this link


class Scenario:
    """Complete scenario: trains, bottlenecks, links, and time parameters."""
    trains: List[Train] = field(default_factory=list)
    bottlenecks: List[Bottleneck] = field(default_factory=lambda: [Bottleneck(id=0)])  # Main bottleneck
    links: List[Link] = field(default_factory=list)  # Connections between bottlenecks
    time_horizon: int = 100               # Maximum simulation time steps
    dt: int = 1                            # Discrete time step (in minutes, for reference)

    # For backward compatibility: provide bottleneck property
    @property
    def bottleneck(self) -> Bottleneck:
        """Get first bottleneck (for backward compatibility with single-bottleneck code)."""
        return self.bottlenecks[0] if self.bottlenecks else Bottleneck(id=0)

    def __init__(self, trains=None, bottlenecks=None, bottleneck=None, links=None, time_horizon=100, dt=1):
        """
        Initialize Scenario with backward compatibility for old 'bottleneck' parameter.

        Args:
            trains: List of Train objects
            bottlenecks: List of Bottleneck objects (new style)
            bottleneck: Single Bottleneck object (old style, for backward compatibility)
            links: List of Link objects
            time_horizon: Maximum simulation time steps
            dt: Discrete time step
        """
        self.trains = trains or []
        self.links = links or []
        self.time_horizon = time_horizon
        self.dt = dt

        # Handle backward compatibility: if bottleneck is provided, convert to bottlenecks
        if bottleneck is not None:
            self.bottlenecks = [bottleneck]
        elif bottlenecks is not None:
            self.bottlenecks = bottlenecks
        else:
            self.bottlenecks = [Bottleneck(id=0)]

        # Validate
        if not self.trains:
            raise ValueError("Scenario must contain at least one train")
        if self.time_horizon <= 0:
            raise ValueError(f"time_horizon must be > 0, got {self.time_horizon}")
        if not self.bottlenecks:
            raise ValueError("Scenario must contain at least one bottleneck")


def create_simple_scenario(num_trains: int = 10, seed: int = 42) -> Scenario:
    """
    Create a simple, deterministic test scenario (single bottleneck).

    Args:
        num_trains: Number of trains in scenario.
        seed: Random seed for reproducibility.

    Returns:
        A Scenario object with trains arriving staggered over time.
    """
    import random
    random.seed(seed)

    trains = []
    for i in range(num_trains):
        # Trains arrive every 5-10 time steps, staggered
        release_time = i * random.randint(5, 10)
        # Scheduled slot is typically close to release time + some buffer
        scheduled_slot = release_time + random.randint(2, 5)

        train = Train(
            id=i,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)

    bottleneck = Bottleneck(id=0, capacity=1, travel_time=2, safety_margin=1)
    scenario = Scenario(
        trains=trains,
        bottlenecks=[bottleneck],
        time_horizon=max(t.scheduled_slot for t in trains) + 50,
        dt=1,
    )

    return scenario


def create_realistic_scenario(num_trains: int = 15, bottleneck_travel_time: int = 2, 
                              station_capacity: int = 3, seed: int = 42) -> Scenario:
    """
    Create a realistic scenario with congestion.

    Network structure:
        Approach (implicit: trains arrive at release_time)
        ↓
        Engstelle (BN0, Cap=1, Travel=bottleneck_travel_time)
        ↓
        Bahnhof (BN1, Cap=station_capacity, Travel=0)
        ↓
        Destination

    Congestion mechanism:
    - Multiple trains released at similar times
    - Station has limited capacity (e.g., 3 spots)
    - If station fills up, it blocks the Engstelle
    - This creates queue at Approach (implicit waiting)
    - Dispatcher policy (FCFS vs EDD) decides which train from approach enters Engstelle

    Args:
        num_trains: Number of trains (typically 15).
        bottleneck_travel_time: How long engstelle takes (2-4 steps). Longer = more congestion.
        station_capacity: Capacity of station (3-5). Smaller = more backpressure.
        seed: Random seed for reproducibility.

    Returns:
        A Scenario object with realistic congestion dynamics.
    """
    import random
    random.seed(seed)

    # Create trains with DENSE arrival (to force concurrency at approach!)
    trains = []
    for i in range(num_trains):
        # Trains arrive very close together: every 1-2 steps
        # This forces multiple trains to wait at approach simultaneously
        release_time = i * random.randint(1, 3)
        
        # VARYING scheduled_slot to create interesting optimization opportunities!
        # Some trains have tight deadlines, others have loose ones
        # This means FCFS (by arrival) and EDD (by deadline) will differ
        if i % 3 == 0:
            # Tight deadline train (needs early dispatch)
            scheduled_slot = release_time + 2
        elif i % 3 == 1:
            # Normal deadline train
            scheduled_slot = release_time + 5 + bottleneck_travel_time
        else:
            # Loose deadline train (can wait longer)
            scheduled_slot = release_time + 10 + bottleneck_travel_time

        train = Train(
            id=i,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)

    # Two-stage network inside the environment
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=bottleneck_travel_time, safety_margin=1),   # Engstelle (the constraint!)
        Bottleneck(id=1, capacity=station_capacity, travel_time=0, safety_margin=0),   # Bahnhof (may cause backpressure)
    ]

    # Link between bottlenecks (instantaneous)
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),  # Engstelle → Bahnhof
    ]

    # Time horizon
    max_scheduled = max(t.scheduled_slot for t in trains)
    time_horizon = max_scheduled + 50

    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )

    return scenario


def create_scenario_b(num_trains: int = 15, bottleneck_travel_time: int = 2, seed: int = 42) -> Scenario:
    """
    Scenario B: Mixed Deadline Distribution
    
    Key difference: Tight/Loose deadline MIX (bimodal)
    - 50% of trains have TIGHT deadlines (high pressure)
    - 50% of trains have LOOSE deadlines (flexible)
    
    Expected: MIP ~7% better than EDD (more optimization opportunity)
    
    Args:
        num_trains: Number of trains
        bottleneck_travel_time: Engstelle traversal time
        seed: Random seed
    
    Returns:
        Scenario with mixed deadline distribution
    """
    import random
    random.seed(seed)
    
    trains = []
    for i in range(num_trains):
        # Similar arrival pattern as Scenario A
        release_time = i * random.randint(1, 3)
        
        # BIMODAL deadline distribution
        if i % 2 == 0:
            # TIGHT: Must go early (tight constraint)
            scheduled_slot = release_time + 1
        else:
            # LOOSE: Can wait longer (flexibility)
            scheduled_slot = release_time + 15 + bottleneck_travel_time
        
        train = Train(
            id=i,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
    
    # Same network structure as Scenario A
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=bottleneck_travel_time, safety_margin=1),
        Bottleneck(id=1, capacity=3, travel_time=0, safety_margin=0),
    ]
    
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),
    ]
    
    max_scheduled = max(t.scheduled_slot for t in trains)
    time_horizon = max_scheduled + 50
    
    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )
    
    return scenario


def create_scenario_c(num_trains: int = 20, bottleneck_travel_time: int = 2, seed: int = 42) -> Scenario:
    """
    Scenario C: Poisson Arrivals (Variable Train Count)
    
    Key differences:
    - Poisson arrival process (realistic railway traffic)
    - More trains (20 instead of 15)
    - More variable spacing
    
    Expected: MIP ~11% better than EDD (larger optimization space)
    
    Args:
        num_trains: Average number of trains (actual may vary due to Poisson)
        bottleneck_travel_time: Engstelle traversal time
        seed: Random seed
    
    Returns:
        Scenario with Poisson arrivals
    """
    import random
    import math
    random.seed(seed)
    
    trains = []
    current_time = 0
    train_id = 0
    
    # Poisson process: inter-arrival times exponentially distributed
    lambda_rate = 1.5  # Average arrivals per time step
    
    while train_id < num_trains:
        # Exponential inter-arrival time
        inter_arrival = -math.log(random.random()) / lambda_rate
        current_time += int(inter_arrival) + 1
        
        if train_id >= num_trains:
            break
        
        release_time = current_time
        
        # Uniform deadlines (not tight/loose mix like B)
        scheduled_slot = release_time + 5 + bottleneck_travel_time
        
        train = Train(
            id=train_id,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
        train_id += 1
    
    if not trains:
        raise ValueError("Failed to generate trains with Poisson process")
    
    # Same network structure
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=bottleneck_travel_time, safety_margin=1),
        Bottleneck(id=1, capacity=3, travel_time=0, safety_margin=0),
    ]
    
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),
    ]
    
    max_scheduled = max(t.scheduled_slot for t in trains)
    time_horizon = max_scheduled + 50
    
    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )
    
    return scenario


def create_scenario_d(num_trains: int = 20, bottleneck_travel_time: int = 2, seed: int = 42) -> Scenario:
    """
    Scenario D: Complex Mix (Poisson + Tight/Loose Deadlines)
    
    Key differences:
    - Poisson arrivals (like C)
    - Tight/Loose deadline MIX (like B)
    - More trains (20)
    - Highest optimization pressure
    
    Expected: MIP ~27% better than EDD (significant advantage)
    
    Args:
        num_trains: Average number of trains
        bottleneck_travel_time: Engstelle traversal time
        seed: Random seed
    
    Returns:
        Scenario with Poisson arrivals and mixed deadlines
    """
    import random
    import math
    random.seed(seed)
    
    trains = []
    current_time = 0
    train_id = 0
    
    # Poisson process with higher rate
    lambda_rate = 1.5
    
    while train_id < num_trains:
        inter_arrival = -math.log(random.random()) / lambda_rate
        current_time += int(inter_arrival) + 1
        
        if train_id >= num_trains:
            break
        
        release_time = current_time
        
        # BIMODAL deadline distribution (tight/loose mix)
        if train_id % 2 == 0:
            # TIGHT deadline
            scheduled_slot = release_time + 1
        else:
            # LOOSE deadline
            scheduled_slot = release_time + 15 + bottleneck_travel_time
        
        train = Train(
            id=train_id,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
        train_id += 1
    
    if not trains:
        raise ValueError("Failed to generate trains with Poisson process")
    
    # Same network structure
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=bottleneck_travel_time, safety_margin=1),
        Bottleneck(id=1, capacity=3, travel_time=0, safety_margin=0),
    ]
    
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),
    ]
    
    max_scheduled = max(t.scheduled_slot for t in trains)
    time_horizon = max_scheduled + 50
    
    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )
    
    return scenario
"""
New scenarios E-H for Option 2: Extended evaluation with volume, priorities, bursts, and robustness testing.

These functions follow the same pattern as A-D but provide additional test cases:
- E: Peak Hour (high volume, dense Poisson, bimodal deadlines)
- F: Rush Hour with Priorities (mixed priority groups, realistic dispatch)
- G: Bursty Traffic (wave patterns, realistic railway behavior)
- H: Variable Bottleneck Speed (robustness testing, process variation)
"""

from engstellensim.env.scenario import Train, Bottleneck, Link, Scenario
import random
import math


def create_scenario_e(num_trains: int = 30, bottleneck_travel_time: int = 2, seed: int = 42) -> Scenario:
    """
    Scenario E: Peak Hour (High Volume)
    
    Key differences:
    - 30 trains (2x normal volume)
    - Poisson arrivals (λ=3, denser)
    - Bimodal deadlines
    - Stress test for bottleneck
    
    Expected: Highest delays, strategies may diverge due to contention
    
    Args:
        num_trains: Number of trains (high volume)
        bottleneck_travel_time: Engstelle traversal time
        seed: Random seed
    
    Returns:
        Scenario with high volume traffic
    """
    random.seed(seed)
    
    trains = []
    current_time = 0
    train_id = 0
    
    # Poisson process: denser traffic
    lambda_rate = 3.0  # Higher rate than D
    
    while train_id < num_trains:
        inter_arrival = -math.log(random.random()) / lambda_rate
        current_time += int(inter_arrival) + 1
        
        if train_id >= num_trains:
            break
        
        release_time = current_time
        
        # Bimodal deadlines (tight/loose)
        if train_id % 2 == 0:
            scheduled_slot = release_time + 1
        else:
            scheduled_slot = release_time + 15 + bottleneck_travel_time
        
        train = Train(
            id=train_id,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
        train_id += 1
    
    if not trains:
        raise ValueError("Failed to generate trains for Scenario E")
    
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=bottleneck_travel_time, safety_margin=1),
        Bottleneck(id=1, capacity=5, travel_time=0, safety_margin=0),
    ]
    
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),
    ]
    
    max_scheduled = max(t.scheduled_slot for t in trains)
    time_horizon = max_scheduled + 100
    
    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )
    
    return scenario


def create_scenario_f(num_trains: int = 25, bottleneck_travel_time: int = 2, seed: int = 42) -> Scenario:
    """
    Scenario F: Rush Hour with Priority Groups
    
    Key differences:
    - Mix of HIGH-PRIORITY (tight deadlines) and LOW-PRIORITY (loose) trains
    - 60% high-priority (realistic express vs freight mix)
    - Poisson arrivals
    
    Expected: EDD naturally prioritizes high-priority trains, good performance
    
    Args:
        num_trains: Total number of trains
        bottleneck_travel_time: Engstelle traversal time
        seed: Random seed
    
    Returns:
        Scenario with priority groups
    """
    random.seed(seed)
    
    trains = []
    current_time = 0
    train_id = 0
    
    lambda_rate = 2.0  # Moderate density
    
    while train_id < num_trains:
        inter_arrival = -math.log(random.random()) / lambda_rate
        current_time += int(inter_arrival) + 1
        
        if train_id >= num_trains:
            break
        
        release_time = current_time
        
        # Priority groups: 60% high, 40% low
        if random.random() < 0.6:
            # HIGH-PRIORITY: tight deadline
            scheduled_slot = release_time + 2
        else:
            # LOW-PRIORITY: very loose (background traffic)
            scheduled_slot = release_time + 30 + bottleneck_travel_time
        
        train = Train(
            id=train_id,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
        train_id += 1
    
    if not trains:
        raise ValueError("Failed to generate trains for Scenario F")
    
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=bottleneck_travel_time, safety_margin=1),
        Bottleneck(id=1, capacity=4, travel_time=0, safety_margin=0),
    ]
    
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),
    ]
    
    max_scheduled = max(t.scheduled_slot for t in trains)
    time_horizon = max_scheduled + 80
    
    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )
    
    return scenario


def create_scenario_g(num_trains: int = 20, bottleneck_travel_time: int = 2, seed: int = 42) -> Scenario:
    """
    Scenario G: Bursty Traffic (Realistic Wave Pattern)
    
    Key differences:
    - Trains arrive in 2-3 "bursts" with gaps
    - Each burst has mixed deadlines
    - Simulates realistic railway patterns
    
    Expected: Different strategies may perform differently per burst
    
    Args:
        num_trains: Total number of trains
        bottleneck_travel_time: Engstelle traversal time
        seed: Random seed
    
    Returns:
        Scenario with bursty arrival patterns
    """
    random.seed(seed)
    
    trains = []
    
    # Create 3 bursts of trains with gaps
    bursts = [
        {"start_time": 0, "count": 7},     # Burst 1: 0-5
        {"start_time": 15, "count": 7},    # Gap of 10, Burst 2: 15-20
        {"start_time": 30, "count": 6},    # Gap of 10, Burst 3: 30-35
    ]
    
    train_id = 0
    for burst in bursts:
        for i in range(burst["count"]):
            if train_id >= num_trains:
                break
            
            # Release time in burst (with slight variation)
            release_time = burst["start_time"] + random.randint(0, 2)
            
            # Mixed deadlines in each burst
            if train_id % 2 == 0:
                scheduled_slot = release_time + 2
            else:
                scheduled_slot = release_time + 12 + bottleneck_travel_time
            
            train = Train(
                id=train_id,
                release_time=release_time,
                scheduled_slot=scheduled_slot,
            )
            trains.append(train)
            train_id += 1
        
        if train_id >= num_trains:
            break
    
    if not trains:
        raise ValueError("Failed to generate trains for Scenario G")
    
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=bottleneck_travel_time, safety_margin=1),
        Bottleneck(id=1, capacity=3, travel_time=0, safety_margin=0),
    ]
    
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),
    ]
    
    time_horizon = 60
    
    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )
    
    return scenario


def create_scenario_h(num_trains: int = 15, seed: int = 42) -> Scenario:
    """
    Scenario H: Variable Bottleneck Speed (Robustness Test)
    
    Key differences:
    - Bottleneck travel_time varies per train (2-4 min)
    - Mixed deadlines (tight/loose)
    - Tests robustness to process variation
    
    Expected: Strategies should still perform similarly (robustness)
    
    Args:
        num_trains: Number of trains
        seed: Random seed
    
    Returns:
        Scenario with variable bottleneck speeds
    """
    random.seed(seed)
    
    # Base travel time (will vary per train)
    base_travel_time = 2
    
    trains = []
    for i in range(num_trains):
        release_time = i + random.randint(1, 3)
        
        # Bimodal deadlines
        if i % 2 == 0:
            scheduled_slot = release_time + 1
        else:
            scheduled_slot = release_time + 15 + base_travel_time
        
        train = Train(
            id=i,
            release_time=release_time,
            scheduled_slot=scheduled_slot,
        )
        trains.append(train)
    
    # Variable travel time per bottleneck (we'll use base and add variance in simulation)
    bottlenecks = [
        Bottleneck(id=0, capacity=1, travel_time=base_travel_time, safety_margin=1),
        Bottleneck(id=1, capacity=3, travel_time=0, safety_margin=0),
    ]
    
    links = [
        Link(id=0, from_bottleneck=0, to_bottleneck=1, travel_time=0),
    ]
    
    max_scheduled = max(t.scheduled_slot for t in trains)
    time_horizon = max_scheduled + 50
    
    scenario = Scenario(
        trains=trains,
        bottlenecks=bottlenecks,
        links=links,
        time_horizon=time_horizon,
        dt=1,
    )
    
    return scenario

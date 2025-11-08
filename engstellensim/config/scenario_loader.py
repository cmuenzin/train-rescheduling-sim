"""Load scenarios from YAML config files."""

import yaml
from pathlib import Path
from typing import Dict, Any, List
from engstellensim.env.scenario import Scenario, Train, Bottleneck
import random
import math


class YAMLScenarioLoader:
    """Load scenario definitions from YAML files."""
    
    def __init__(self, config_dir: str = None):
        if config_dir is None:
            # Default: engstellensim/config/scenarios
            config_dir = Path(__file__).parent / "scenarios"
        self.config_dir = Path(config_dir)
    
    def load_scenario(self, scenario_name: str, seed: int = 42) -> Scenario:
        """
        Load scenario from YAML file.
        
        Args:
            scenario_name: Name like "a", "b", "scenario_a", etc.
            seed: Random seed for reproducibility
        
        Returns:
            Scenario object ready for simulation
        """
        # Normalize name
        name = scenario_name.lower().replace("scenario_", "")
        yaml_file = self.config_dir / f"scenario_{name}.yml"
        
        if not yaml_file.exists():
            raise FileNotFoundError(f"Scenario config not found: {yaml_file}")
        
        with open(yaml_file, "r") as f:
            config = yaml.safe_load(f)
        
        # Validate config
        self._validate_config(config)
        
        # Parse and generate scenario
        return self._build_scenario(config, seed)
    
    def _validate_config(self, config: Dict) -> None:
        """Validate YAML config structure."""
        required_sections = ["scenario", "arrivals", "deadlines", "bottleneck"]
        for section in required_sections:
            if section not in config:
                raise ValueError(f"Missing required section: {section}")
        
        scenario_cfg = config["scenario"]
        if "num_trains" not in scenario_cfg:
            raise ValueError("scenario section must have 'num_trains'")
    
    def _build_scenario(self, config: Dict, seed: int) -> Scenario:
        """Build Scenario object from YAML config."""
        scenario_cfg = config["scenario"]
        arrivals_cfg = config["arrivals"]
        deadlines_cfg = config["deadlines"]
        bottleneck_cfg = config["bottleneck"]
        
        num_trains = scenario_cfg["num_trains"]
        
        # Generate trains
        trains = self._generate_trains(
            num_trains,
            arrivals_cfg,
            deadlines_cfg,
            seed
        )
        
        # Create bottleneck(s)
        bottlenecks = [Bottleneck(
            id=0,
            capacity=bottleneck_cfg.get("capacity", 1),
            travel_time=bottleneck_cfg.get("travel_time", 2),
            safety_margin=bottleneck_cfg.get("safety_margin", 1),
        )]
        
        # Calculate time horizon
        if trains:
            max_scheduled = max(t.scheduled_slot for t in trains)
            buffer = config.get("time_horizon_buffer", 50)
            time_horizon = max_scheduled + buffer
        else:
            time_horizon = 100
        
        return Scenario(
            trains=trains,
            bottlenecks=bottlenecks,
            links=[],  # Single bottleneck for now
            time_horizon=time_horizon,
            dt=1,
        )
    
    def _generate_trains(
        self, 
        num_trains: int, 
        arrivals_cfg: Dict, 
        deadlines_cfg: Dict, 
        seed: int
    ) -> List[Train]:
        """Generate trains based on YAML config."""
        random.seed(seed)
        
        # Generate arrivals
        release_times = self._generate_arrivals(num_trains, arrivals_cfg)
        
        # Generate deadlines
        deadlines = self._generate_deadlines(num_trains, release_times, deadlines_cfg)
        
        # Create train objects
        trains = []
        for i in range(num_trains):
            trains.append(Train(
                id=i,
                release_time=release_times[i],
                scheduled_slot=deadlines[i],
            ))
        
        return trains
    
    def _generate_arrivals(self, num_trains: int, cfg: Dict) -> List[int]:
        """Generate arrival times based on config."""
        arrival_type = cfg["type"].lower()
        params = cfg.get("parameters", {})
        
        if arrival_type == "uniform":
            min_gap = params.get("min_gap", 1)
            max_gap = params.get("max_gap", 3)
            times = []
            current_time = 0
            for i in range(num_trains):
                gap = random.randint(min_gap, max_gap)
                current_time += gap
                times.append(current_time)
            return times
        
        elif arrival_type == "poisson":
            lambda_rate = params.get("lambda", 2.0)
            times = []
            current_time = 0
            for i in range(num_trains):
                inter_arrival = -math.log(random.random()) / lambda_rate
                current_time += int(inter_arrival) + 1
                times.append(current_time)
            return times
        
        else:
            raise ValueError(f"Unknown arrival type: {arrival_type}")
    
    def _generate_deadlines(
        self, 
        num_trains: int, 
        release_times: List[int], 
        cfg: Dict
    ) -> List[int]:
        """Generate deadlines based on config."""
        deadline_type = cfg["type"].lower()
        params = cfg.get("parameters", {})
        
        if deadline_type == "uniform":
            offset = params.get("offset", 5)
            return [rt + offset for rt in release_times]
        
        elif deadline_type == "bimodal":
            high_prob = params.get("high_prob", 0.5)
            high_offset = params.get("high_offset", 1)
            low_offset = params.get("low_offset", 15)
            base = params.get("base_offset", 0)
            
            deadlines = []
            for rt in release_times:
                if random.random() < high_prob:
                    deadlines.append(rt + high_offset + base)
                else:
                    deadlines.append(rt + low_offset + base)
            return deadlines
        
        elif deadline_type == "priority_groups":
            high_ratio = params.get("high_priority_ratio", 0.6)
            high_dl = params.get("high_deadline", 2)
            low_dl = params.get("low_deadline", 30)
            base = params.get("base_offset", 2)
            
            deadlines = []
            for rt in release_times:
                if random.random() < high_ratio:
                    deadlines.append(rt + high_dl)
                else:
                    deadlines.append(rt + low_dl + base)
            return deadlines
        
        else:
            raise ValueError(f"Unknown deadline type: {deadline_type}")

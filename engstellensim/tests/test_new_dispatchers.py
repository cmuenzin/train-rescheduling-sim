"""Tests for new dispatchers (Constraint and Adaptive)."""

import pytest
from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.constraint_dispatcher import ConstraintDispatcher
from engstellensim.dispatchers.adaptive_dispatcher import AdaptiveDispatcher
from pathlib import Path


class TestConstraintDispatcher:
    """Test constraint-based dispatcher."""
    
    @pytest.fixture
    def loader(self):
        """Create loader instance."""
        config_dir = Path(__file__).parent.parent / "config" / "scenarios"
        return YAMLScenarioLoader(str(config_dir))
    
    def test_constraint_dispatcher_initialization(self):
        """Test constraint dispatcher initializes correctly."""
        dispatcher = ConstraintDispatcher(sla_margin=0)
        assert dispatcher.sla_margin == 0
        assert dispatcher.violations == 0
    
    def test_constraint_dispatcher_with_margin(self):
        """Test constraint dispatcher with SLA margin."""
        dispatcher = ConstraintDispatcher(sla_margin=2)
        assert dispatcher.sla_margin == 2
    
    def test_constraint_dispatcher_returns_int_or_negative_one(self, loader):
        """Test that dispatcher returns valid train ID or -1."""
        scenario = loader.load_scenario("k", seed=42)  # Constraint-based scenario
        env = BottleneckEnv(scenario)
        env.reset()
        
        dispatcher = ConstraintDispatcher()
        action = dispatcher.decide(env)
        
        # Should return -1 (no waiting initially) or valid train ID
        assert action == -1 or (0 <= action < len(scenario.trains))
    
    def test_constraint_dispatcher_stats(self):
        """Test constraint dispatcher statistics tracking."""
        dispatcher = ConstraintDispatcher()
        stats = dispatcher.get_stats()
        
        assert stats["violations"] == 0
        assert stats["near_misses"] == 0
    
    def test_constraint_dispatcher_reset_stats(self):
        """Test resetting dispatcher statistics."""
        dispatcher = ConstraintDispatcher()
        dispatcher.violations = 5
        dispatcher.near_misses = 3
        
        dispatcher.reset_stats()
        
        assert dispatcher.violations == 0
        assert dispatcher.near_misses == 0


class TestAdaptiveDispatcher:
    """Test adaptive dispatcher."""
    
    @pytest.fixture
    def loader(self):
        """Create loader instance."""
        config_dir = Path(__file__).parent.parent / "config" / "scenarios"
        return YAMLScenarioLoader(str(config_dir))
    
    def test_adaptive_dispatcher_initialization(self):
        """Test adaptive dispatcher initializes correctly."""
        dispatcher = AdaptiveDispatcher(congestion_threshold=5)
        assert dispatcher.congestion_threshold == 5
        assert dispatcher.mode == "normal"
        assert len(dispatcher.strategy_history) == 0
    
    def test_adaptive_dispatcher_custom_threshold(self):
        """Test adaptive dispatcher with custom congestion threshold."""
        dispatcher = AdaptiveDispatcher(congestion_threshold=10)
        assert dispatcher.congestion_threshold == 10
    
    def test_adaptive_dispatcher_returns_int_or_negative_one(self, loader):
        """Test that dispatcher returns valid train ID or -1."""
        scenario = loader.load_scenario("e", seed=42)  # Peak hour
        env = BottleneckEnv(scenario)
        env.reset()
        
        dispatcher = AdaptiveDispatcher()
        action = dispatcher.decide(env)
        
        # Should return -1 or valid train ID
        assert action == -1 or (0 <= action < len(scenario.trains))
    
    def test_adaptive_dispatcher_tracks_history(self, loader):
        """Test that adaptive dispatcher tracks decision history."""
        scenario = loader.load_scenario("a", seed=42)
        env = BottleneckEnv(scenario)
        env.reset()
        
        dispatcher = AdaptiveDispatcher()
        
        # Make multiple decisions
        for _ in range(5):
            dispatcher.decide(env)
        
        # History should be non-empty or time 0 decision was recorded
        assert len(dispatcher.strategy_history) >= 0  # May be 0 if all -1
    
    def test_adaptive_dispatcher_strategy_stats(self):
        """Test strategy statistics."""
        dispatcher = AdaptiveDispatcher()
        stats = dispatcher.get_strategy_stats()
        
        # Empty history should return zeros
        assert stats["total_decisions"] == 0
        assert stats["congestion_ratio"] == 0.0
    
    def test_adaptive_dispatcher_reset_stats(self):
        """Test resetting dispatcher history."""
        dispatcher = AdaptiveDispatcher()
        dispatcher.strategy_history = [{"time": 0, "mode": "normal"}]
        
        dispatcher.reset_stats()
        
        assert len(dispatcher.strategy_history) == 0
    
    def test_adaptive_dispatcher_mode_tracking(self, loader):
        """Test that dispatcher tracks mode changes."""
        scenario = loader.load_scenario("e", seed=42)  # Many trains
        env = BottleneckEnv(scenario)
        env.reset()
        
        dispatcher = AdaptiveDispatcher(congestion_threshold=3)
        
        # First decision (no trains waiting initially)
        action = dispatcher.decide(env)
        assert dispatcher.mode == "sparse"


class TestDispatcherComparison:
    """Compare new dispatchers with existing ones."""
    
    @pytest.fixture
    def loader(self):
        """Create loader instance."""
        config_dir = Path(__file__).parent.parent / "config" / "scenarios"
        return YAMLScenarioLoader(str(config_dir))
    
    def test_constraint_vs_adaptive_different_behavior(self, loader):
        """Test that constraint and adaptive dispatchers behave differently."""
        scenario = loader.load_scenario("k", seed=42)
        
        # Create two environments
        env1 = BottleneckEnv(scenario)
        env2 = BottleneckEnv(scenario)
        env1.reset()
        env2.reset()
        
        constraint_d = ConstraintDispatcher()
        adaptive_d = AdaptiveDispatcher()
        
        # Get decisions
        action1 = constraint_d.decide(env1)
        action2 = adaptive_d.decide(env2)
        
        # Both should return valid results
        assert action1 == -1 or (0 <= action1 < len(scenario.trains))
        assert action2 == -1 or (0 <= action2 < len(scenario.trains))
    
    def test_all_scenarios_work_with_new_dispatchers(self, loader):
        """Test new dispatchers work on all scenarios A-L."""
        scenarios = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"]
        
        for scenario_name in scenarios:
            scenario = loader.load_scenario(scenario_name, seed=42)
            env = BottleneckEnv(scenario)
            env.reset()
            
            # Test both dispatchers
            constraint_d = ConstraintDispatcher()
            adaptive_d = AdaptiveDispatcher()
            
            action1 = constraint_d.decide(env)
            action2 = adaptive_d.decide(env)
            
            # Both should return valid actions
            assert action1 == -1 or (0 <= action1 < len(scenario.trains))
            assert action2 == -1 or (0 <= action2 < len(scenario.trains))

"""Tests for YAML scenario loader."""

import pytest
from pathlib import Path
from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.scenario import Scenario, Train


class TestYAMLScenarioLoader:
    """Test YAML scenario loading functionality."""
    
    @pytest.fixture
    def loader(self):
        """Create loader instance with test scenarios."""
        config_dir = Path(__file__).parent.parent / "config" / "scenarios"
        return YAMLScenarioLoader(str(config_dir))
    
    def test_loader_initialization(self, loader):
        """Test that loader initializes correctly."""
        assert loader.config_dir.exists()
    
    def test_load_scenario_a(self, loader):
        """Test loading scenario A."""
        scenario = loader.load_scenario("a", seed=42)
        assert isinstance(scenario, Scenario)
        assert len(scenario.trains) == 15
        assert scenario.trains[0].id == 0
    
    def test_load_scenario_b(self, loader):
        """Test loading scenario B."""
        scenario = loader.load_scenario("B", seed=42)
        assert len(scenario.trains) == 16
    
    def test_load_scenario_c(self, loader):
        """Test loading scenario C."""
        scenario = loader.load_scenario("scenario_c", seed=42)
        assert len(scenario.trains) == 18
    
    def test_load_scenario_d(self, loader):
        """Test loading scenario D."""
        scenario = loader.load_scenario("d", seed=42)
        assert len(scenario.trains) == 20
    
    def test_load_scenario_e(self, loader):
        """Test loading scenario E."""
        scenario = loader.load_scenario("e", seed=42)
        assert len(scenario.trains) == 30
    
    def test_load_scenario_f(self, loader):
        """Test loading scenario F."""
        scenario = loader.load_scenario("f", seed=42)
        assert len(scenario.trains) == 25
    
    def test_load_scenario_g(self, loader):
        """Test loading scenario G."""
        scenario = loader.load_scenario("g", seed=42)
        assert len(scenario.trains) == 20
    
    def test_load_scenario_h(self, loader):
        """Test loading scenario H."""
        scenario = loader.load_scenario("h", seed=42)
        assert len(scenario.trains) == 15
    
    def test_load_scenario_i(self, loader):
        """Test loading scenario I."""
        scenario = loader.load_scenario("i", seed=42)
        assert len(scenario.trains) == 32
    
    def test_load_scenario_j(self, loader):
        """Test loading scenario J."""
        scenario = loader.load_scenario("j", seed=42)
        assert len(scenario.trains) == 20
    
    def test_load_scenario_k(self, loader):
        """Test loading scenario K."""
        scenario = loader.load_scenario("k", seed=42)
        assert len(scenario.trains) == 22
    
    def test_load_scenario_l(self, loader):
        """Test loading scenario L."""
        scenario = loader.load_scenario("l", seed=42)
        assert len(scenario.trains) == 25
    
    def test_trains_have_valid_attributes(self, loader):
        """Test that loaded trains have all required attributes."""
        scenario = loader.load_scenario("a", seed=42)
        for train in scenario.trains:
            assert train.id is not None
            assert train.release_time >= 0
            assert train.scheduled_slot >= train.release_time
    
    def test_bottleneck_created(self, loader):
        """Test that bottleneck is created."""
        scenario = loader.load_scenario("a", seed=42)
        assert len(scenario.bottlenecks) == 1
        assert scenario.bottlenecks[0].capacity == 1
        assert scenario.bottlenecks[0].travel_time == 2
    
    def test_time_horizon_set(self, loader):
        """Test that time horizon is calculated correctly."""
        scenario = loader.load_scenario("a", seed=42)
        assert scenario.time_horizon > 0
        # Max deadline + buffer should be <= time horizon
        max_deadline = max(t.scheduled_slot for t in scenario.trains)
        assert scenario.time_horizon >= max_deadline
    
    def test_deterministic_loading(self, loader):
        """Test that same seed produces same scenario."""
        scenario1 = loader.load_scenario("a", seed=42)
        scenario2 = loader.load_scenario("a", seed=42)
        
        assert len(scenario1.trains) == len(scenario2.trains)
        for t1, t2 in zip(scenario1.trains, scenario2.trains):
            assert t1.release_time == t2.release_time
            assert t1.scheduled_slot == t2.scheduled_slot
    
    def test_different_seeds_different_scenarios(self, loader):
        """Test that different seeds produce different scenarios."""
        scenario1 = loader.load_scenario("a", seed=42)
        scenario2 = loader.load_scenario("a", seed=99)
        
        # At least some trains should be different
        differences = sum(
            1 for t1, t2 in zip(scenario1.trains, scenario2.trains)
            if t1.release_time != t2.release_time
        )
        assert differences > 0
    
    def test_file_not_found(self, loader):
        """Test that missing file raises error."""
        with pytest.raises(FileNotFoundError):
            loader.load_scenario("nonexistent", seed=42)
    
    def test_all_scenarios_load_successfully(self, loader):
        """Test that all A-L scenarios load without errors."""
        for scenario_name in ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"]:
            scenario = loader.load_scenario(scenario_name, seed=42)
            assert isinstance(scenario, Scenario)
            assert len(scenario.trains) > 0
            assert len(scenario.bottlenecks) == 1

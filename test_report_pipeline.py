"""
Quick test: Validate scenario report generation after benchmark.
Tests the automatic pipeline integration.
"""
from pathlib import Path
from engstellensim.evaluation.scenario_reports import generate_all_scenario_reports

# Paths
results_dir = Path("engstellensim/results")
results_file = results_dir / "benchmark_results.json"
reports_dir = results_dir / "scenario_reports"

print("Testing scenario report generation...")
print(f"Input: {results_file}")
print(f"Output: {reports_dir}")
print()

# Generate
count = generate_all_scenario_reports(results_file, reports_dir)

print(f"\n✅ Test successful - {count} reports generated")
print("\nSample output:")
print("-" * 60)

# Show first report
sample_file = reports_dir / "scenario_A_comparison.csv"
if sample_file.exists():
    with open(sample_file) as f:
        print(f.read())

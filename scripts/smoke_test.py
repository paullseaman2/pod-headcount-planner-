#!/usr/bin/env python3
"""
Smoke test for Pod Headcount Planner.

Verifies that core functionality works:
1. YAML templates load correctly
2. Scenarios can be created from templates
3. Charts can be generated
4. PNG export works (if Kaleido is available)

Run from project root:
    python scripts/smoke_test.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

OUTPUT_DIR = project_root / "tmp_smoke"


def main():
    print("Pod Headcount Planner - Smoke Test")
    print("=" * 40)

    # Test 1: Load templates
    print("\n[1/5] Loading YAML templates...")
    try:
        from src.logic import load_lanes, load_pod_templates
        lanes = load_lanes()
        templates = load_pod_templates()
        print(f"      Loaded {len(lanes)} lanes: {list(lanes.keys())}")
        print(f"      Loaded {len(templates)} templates: {list(templates.keys())}")
    except Exception as e:
        print(f"      FAILED: {e}")
        return 1

    # Test 2: Create scenario
    print("\n[2/5] Creating scenario from template...")
    try:
        from src.logic import create_scenario_from_template

        lane_id = list(lanes.keys())[0]
        template_id = list(templates.keys())[0]

        scenario = create_scenario_from_template(
            name="Smoke Test Scenario",
            lane_id=lane_id,
            template_id=template_id,
            lanes=lanes,
            templates=templates,
        )
        print(f"      Created scenario: {scenario.name}")
        print(f"      Pods: {len(scenario.pods)}")
        print(f"      Total headcount: {scenario.total_headcount()}")
    except Exception as e:
        print(f"      FAILED: {e}")
        return 1

    # Test 3: Generate topology chart
    print("\n[3/5] Generating topology chart...")
    try:
        from src.charts import create_topology_chart
        fig = create_topology_chart(scenario)
        print(f"      Chart created with {len(fig.data)} traces")
    except Exception as e:
        print(f"      FAILED: {e}")
        return 1

    # Test 4: PNG export (optional - may fail without Kaleido)
    print("\n[4/5] Testing PNG export...")
    try:
        OUTPUT_DIR.mkdir(exist_ok=True)
        png_path = OUTPUT_DIR / "topology_smoke_test.png"
        fig.write_image(str(png_path), width=800, height=600)
        print(f"      PNG exported: {png_path}")
    except Exception as e:
        print(f"      SKIPPED (Kaleido not available or failed): {e}")

    # Test 5: XLSX export
    print("\n[5/5] Testing XLSX export...")
    try:
        from src.export import export_scenarios_xlsx
        xlsx_path = export_scenarios_xlsx([scenario], "smoke_test.xlsx")
        print(f"      XLSX exported: {xlsx_path}")
    except Exception as e:
        print(f"      FAILED: {e}")
        return 1

    print("\n" + "=" * 40)
    print("Smoke test PASSED")
    print(f"Outputs saved to: {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

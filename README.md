# Pod Headcount Planner

A lane-aware headcount planning tool for startups (10-20 people). Generates deck-ready graphics and spreadsheet plans.

## What It Does

- Select a **lane** (Reliability / Velocity / Mismatch) to prefill sensible defaults
- Model headcount as **pods** (wheel/spoke topology), not top-down org charts
- Edit roles: title, level, count, AI density, time-to-hire, comp bands
- Export **PNG images** for decks and **XLSX spreadsheets** for planning

## Quick Start

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e .

# Run the app
streamlit run app.py
```

## Features

### Lane Selection
- **Reliability / Trust** - High cost of failure; skews senior, slower hiring
- **Velocity / Exploration** - Fast iteration; more junior/mid, higher AI density
- **Mismatch / Risk** - Conservative stress-test scenario

### Pod Topology
- Visual diagram of pods arranged in a wheel
- Edges show coordination links between pods
- Per-pod headcount totals

### Charts
- Seniority mix (Junior / Mid / Senior)
- Time-to-hire ranges by role

### Exports
- PNG images (topology, charts)
- XLSX spreadsheet (one sheet per scenario)

## Customization

Edit YAML templates to customize for your org:
- `src/templates/lanes.yaml` - Lane definitions and defaults
- `src/templates/pod_templates.yaml` - Pod structures and roles

No code changes required.

## No Tracking

This tool makes no network calls, collects no telemetry, and stores no data beyond your exports.

## License

MIT

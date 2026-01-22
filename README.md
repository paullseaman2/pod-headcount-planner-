# Pod Headcount Planner

A local-first headcount planning tool for early-stage startups (10–20 people). Generates deck-ready graphics and spreadsheet plans.

## What This Is

- A **thinking surface** for exploring staffing scenarios
- A tool that models headcount as **pods** (cross-functional execution units), not org charts
- A way to make coordination cost, hiring timelines, and AI leverage visible
- Exports PNG images for decks and XLSX spreadsheets for planning

## What This Is Not

- A recommendation engine
- A productivity calculator
- A hiring decision-maker
- An AI-powered advisor

All values are editable. No scores, alerts, or suggested actions.

---

## Security & Privacy

This application is designed to be obviously safe and fully inspectable.

### No Network Calls

- This app does not phone home
- It does not create network connections during normal operation
- It does not collect or transmit user data
- It runs entirely locally

### No Telemetry

- No analytics
- No tracking
- No usage metrics
- No marketing instrumentation

### Data Storage

- The app stores no user data
- Files are only created when you explicitly export PNG or XLSX
- Exported files are saved locally to your machine

### How to Verify

Run these commands from the project root to confirm no network usage:

```bash
# Search for network library imports
grep -rn "import requests\|import urllib\|import httpx\|import socket" --include="*.py" .

# Search for network library usage
grep -rn "from requests\|from urllib\|from httpx\|from socket" --include="*.py" .

# Static analysis (requires pip install bandit)
bandit -r . -x ./venv

# Check for known vulnerabilities (requires pip install pip-audit)
pip-audit

# Compile check
python -m compileall . -q
```

Expected result: No network libraries found in application code.

### Dependency Transparency

Dependencies are declared in two places:

- `pyproject.toml` — canonical source (7 runtime dependencies)
- `requirements.txt` — pinned versions for reproducibility

To audit dependencies:

```bash
# List all installed packages
pip list

# Show dependency tree (requires pip install pipdeptree)
pipdeptree

# Check for vulnerabilities
pip-audit
```

---

## Quick Start

### macOS / Linux

```bash
# Clone the repository
git clone https://github.com/paullseaman2/pod-headcount-planner-.git
cd pod-headcount-planner-

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

---

## Features

### Lane Selection

Lanes apply initial defaults only. They do not lock values or recommend actions.

- **Reliability / Trust** — High cost of failure; skews senior, slower hiring
- **Velocity / Exploration** — Fast iteration; more junior/mid, higher AI density
- **Stress-test** — Conservative scenario with extended timelines

### Pod Topology

- Visual diagram of pods arranged in a wheel
- Edge thickness indicates coordination intensity between pods
- Per-pod headcount and AI density summaries

### Charts

- Seniority mix breakdown (Junior / Mid / Senior)
- Time-to-hire ranges by role

### Exports

- **PNG images** — topology diagrams, charts (requires Kaleido)
- **XLSX spreadsheet** — one sheet per scenario with full role details

---

## Export Notes

PNG export requires [Kaleido](https://github.com/nickerso/kaleido), which is included in the dependencies. If PNG export fails:

```bash
pip install --upgrade kaleido
```

On some systems, you may need to install additional fonts or set the `KALEIDO_CHROMIUM_ARGS` environment variable.

---

## Customization

Edit YAML templates to customize for your organization:

- `src/templates/lanes.yaml` — Lane definitions and defaults
- `src/templates/pod_templates.yaml` — Pod structures and roles

No code changes required.

---

## Design Rationale & Intended Use

This application is intentionally narrow in scope.
Its structure reflects how early-stage AI startups actually execute work, rather than how teams are described on paper.

### Why pods (not org charts)

At ~10–20 headcount, execution typically happens in small, cross-functional units that:

- Own outcomes rather than titles
- Change composition frequently
- Coordinate informally across boundaries

Modeling headcount as **pods** makes coordination cost, staffing pressure, and dependency load visible without implying reporting structure, career paths, or long-term organization design.

Org charts tend to hide these tradeoffs at this stage; pods expose them.

### Why lanes exist (and what they do not do)

Lanes (Reliability / Velocity / Stress-test) apply **initial defaults only**.

They do not:

- Lock values
- Recommend actions
- Score decisions
- Encode best practices

All values remain editable at all times.
Lanes exist to make it easier to explore _how assumptions change outcomes_, not to suggest which assumptions are correct.

### Why AI Density is explicit

Most planning tools treat AI implicitly or as a binary input.

This tool makes AI a **first-class, mechanical variable** by assigning an AI Density value (0–3) to each role:

- 0 — No meaningful AI leverage
- 1 — Assistive
- 2 — Co-productive
- 3 — Highly automated / agent-heavy

AI Density does **not** model productivity gains, cost savings, or headcount reduction.

Instead, it surfaces:

- Orchestration complexity
- Seniority pressure
- Hiring friction introduced by hybrid skill requirements

The intent is visibility, not optimization.

### Why seniority and time-to-hire are explicit

Early teams frequently underestimate:

- The impact of seniority mix on execution speed
- How hiring delays compound across pods
- How sequencing constraints emerge from staffing timelines

By keeping seniority (J/M/S), headcount, and time-to-hire ranges explicit, the app makes scheduling pressure legible without converting it into advice or alerts.

### Why there are no recommendations

The application intentionally avoids:

- "Insights"
- Scores
- Alerts
- Suggested actions
- AI-generated commentary

These features would collapse multiple value judgments into opaque outputs.

Instead, the tool focuses on **making tradeoffs visible** so founders can apply their own judgment, context, and constraints.

---

## How Founders Typically Use This Tool

This app works best as a **thinking surface**, not a planning authority.

### Common uses

- Compare multiple staffing scenarios side-by-side
- Visualize coordination load across pods
- Surface hiring bottlenecks early
- Communicate headcount assumptions clearly to cofounders, early executives, or investors (via exported PNGs)
- Pressure-test AI-heavy designs without committing to them

### Non-goals

- Deciding the "right" team structure
- Justifying headcount numbers after the fact
- Replacing judgment with metrics
- Treating AI Density as a productivity multiplier

---

## Typical Workflow

1. Select a lane to seed defaults
2. Define pods based on real execution units
3. Assign roles with realistic seniority and AI Density
4. Duplicate scenarios to explore alternatives
5. Export visuals for discussion, not decision

---

## Summary

- Declarative, not prescriptive
- Mechanical, not strategic
- Transparent, not intelligent
- Local, inspectable, and forkable

If a tradeoff feels uncomfortable, the system is doing its job.

---

## Local Verification

Run the smoke test to verify the app works correctly:

```bash
python scripts/smoke_test.py
```

This loads templates, creates a minimal scenario, and tests PNG export (if Kaleido is available).

---

## License

MIT — see [LICENSE](LICENSE) for details.

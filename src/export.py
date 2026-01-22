"""Export functions for PNG images and XLSX spreadsheets."""

from pathlib import Path
from typing import List
import pandas as pd
import plotly.graph_objects as go

from .model import Scenario


OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"


def ensure_outputs_dir():
    """Ensure outputs directory exists."""
    OUTPUTS_DIR.mkdir(exist_ok=True)


def export_chart_png(fig: go.Figure, filename: str) -> Path:
    """Export a Plotly figure to PNG."""
    ensure_outputs_dir()
    filepath = OUTPUTS_DIR / filename
    fig.write_image(str(filepath), format="png", scale=2)
    return filepath


def export_scenarios_xlsx(scenarios: List[Scenario], filename: str = "headcount_plan.xlsx") -> Path:
    """Export scenarios to XLSX with one sheet per scenario."""
    ensure_outputs_dir()
    filepath = OUTPUTS_DIR / filename

    with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
        for scenario in scenarios:
            rows = []
            for pod in scenario.pods:
                for role in pod.roles:
                    rows.append({
                        "scenario": scenario.name,
                        "pod": pod.label,
                        "pod_id": pod.pod_id,
                        "role_title": role.title,
                        "role_family": role.family,
                        "level": role.level,
                        "count": role.count,
                        "ai_density": role.ai_density,
                        "tth_min_weeks": role.tth_min,
                        "tth_typ_weeks": role.tth_typ,
                        "tth_max_weeks": role.tth_max,
                        "comp_low": role.comp_low,
                        "comp_typ": role.comp_typ,
                        "comp_high": role.comp_high,
                        "notes": role.notes,
                    })

            df = pd.DataFrame(rows)

            # Clean sheet name (Excel has restrictions)
            sheet_name = scenario.name[:31].replace("/", "-").replace("\\", "-")

            df.to_excel(writer, sheet_name=sheet_name, index=False)

            # Auto-fit columns
            worksheet = writer.sheets[sheet_name]
            for i, col in enumerate(df.columns):
                max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                worksheet.set_column(i, i, min(max_len, 30))

    return filepath


def get_export_summary(scenarios: List[Scenario]) -> dict:
    """Get summary statistics for export."""
    total_headcount = sum(s.total_headcount() for s in scenarios)
    total_roles = sum(
        len(role.id) > 0 for s in scenarios for pod in s.pods for role in pod.roles
    )

    return {
        "scenarios": len(scenarios),
        "total_headcount": total_headcount,
        "total_roles": sum(len(pod.roles) for s in scenarios for pod in s.pods),
    }

"""Business logic for loading templates and applying defaults."""

from pathlib import Path
from typing import Dict, Tuple
import yaml
import uuid

from .model import (
    Lane, LaneDefaults, TimeToHire, CompRange,
    PodTemplate, PodDefinition, RoleDefault,
    Scenario, Pod, Role
)


TEMPLATES_DIR = Path(__file__).parent / "templates"


def load_lanes() -> Dict[str, Lane]:
    """Load lane definitions from YAML."""
    lanes_file = TEMPLATES_DIR / "lanes.yaml"
    with open(lanes_file) as f:
        data = yaml.safe_load(f)

    lanes = {}
    for lane_id, lane_data in data.get("lanes", {}).items():
        defaults_data = lane_data.get("defaults", {})

        # Parse nested structures
        tth_by_family = {}
        for family, tth in defaults_data.get("time_to_hire_weeks_by_family", {}).items():
            tth_by_family[family] = TimeToHire(**tth)

        comp_by_family = {}
        for family, comp in defaults_data.get("comp_placeholders_by_family", {}).items():
            comp_by_family[family] = CompRange(**comp)

        defaults = LaneDefaults(
            hiring_horizon_months=defaults_data.get("hiring_horizon_months", 3),
            seniority_mix=defaults_data.get("seniority_mix", {}),
            ai_density_by_family=defaults_data.get("ai_density_by_family", {}),
            time_to_hire_weeks_by_family=tth_by_family,
            comp_placeholders_by_family=comp_by_family,
        )

        lanes[lane_id] = Lane(
            label=lane_data.get("label", lane_id),
            description=lane_data.get("description", ""),
            defaults=defaults,
            recommended_templates=lane_data.get("recommended_templates", []),
        )

    return lanes


def load_pod_templates() -> Dict[str, PodTemplate]:
    """Load pod templates from YAML."""
    templates_file = TEMPLATES_DIR / "pod_templates.yaml"
    with open(templates_file) as f:
        data = yaml.safe_load(f)

    templates = {}
    for template_id, template_data in data.get("pod_templates", {}).items():
        pods = []
        for pod_data in template_data.get("pods", []):
            role_defaults = [
                RoleDefault(**rd) for rd in pod_data.get("role_defaults", [])
            ]
            pods.append(PodDefinition(
                pod_id=pod_data.get("pod_id", ""),
                label=pod_data.get("label", ""),
                role_defaults=role_defaults,
            ))

        templates[template_id] = PodTemplate(
            label=template_data.get("label", template_id),
            description=template_data.get("description", ""),
            pods=pods,
            edges=template_data.get("edges", []),
        )

    return templates


def create_scenario_from_template(
    name: str,
    lane_id: str,
    template_id: str,
    lanes: Dict[str, Lane],
    templates: Dict[str, PodTemplate],
) -> Scenario:
    """Create a new scenario by applying lane defaults to a pod template."""
    lane = lanes.get(lane_id)
    template = templates.get(template_id)

    if not lane or not template:
        raise ValueError(f"Invalid lane_id={lane_id} or template_id={template_id}")

    defaults = lane.defaults
    pods = []

    for pod_def in template.pods:
        roles = []
        for role_def in pod_def.role_defaults:
            family = role_def.family

            # Get lane defaults for this family
            ai_density = defaults.ai_density_by_family.get(family, 1)
            tth = defaults.time_to_hire_weeks_by_family.get(
                family, TimeToHire(min=4, typ=8, max=12)
            )
            comp = defaults.comp_placeholders_by_family.get(
                family, CompRange(low=150000, typ=200000, high=250000)
            )

            roles.append(Role(
                id=str(uuid.uuid4())[:8],
                pod_id=pod_def.pod_id,
                family=family,
                title=role_def.title,
                level=role_def.level,
                count=role_def.count,
                ai_density=ai_density,
                tth_min=tth.min,
                tth_typ=tth.typ,
                tth_max=tth.max,
                comp_low=comp.low,
                comp_typ=comp.typ,
                comp_high=comp.high,
            ))

        pods.append(Pod(
            pod_id=pod_def.pod_id,
            label=pod_def.label,
            roles=roles,
        ))

    return Scenario(
        name=name,
        lane_id=lane_id,
        template_id=template_id,
        pods=pods,
        edges=template.edges,
    )


def get_lane_options(lanes: Dict[str, Lane]) -> list:
    """Get lane options for dropdown."""
    return [(lane_id, lane.label) for lane_id, lane in lanes.items()]


def get_template_options(templates: Dict[str, PodTemplate]) -> list:
    """Get template options for dropdown."""
    return [(tid, t.label) for tid, t in templates.items()]

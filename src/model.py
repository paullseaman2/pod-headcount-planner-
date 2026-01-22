"""Pydantic data models for pod headcount planner."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class TimeToHire(BaseModel):
    """Time-to-hire range in weeks."""
    min: int
    typ: int
    max: int


class CompRange(BaseModel):
    """Compensation range."""
    low: int
    typ: int
    high: int


class LaneDefaults(BaseModel):
    """Default values for a lane."""
    hiring_horizon_months: int = 3
    seniority_mix: Dict[str, float]  # junior, mid, senior
    ai_density_by_family: Dict[str, int]
    time_to_hire_weeks_by_family: Dict[str, TimeToHire]
    comp_placeholders_by_family: Dict[str, CompRange]


class Lane(BaseModel):
    """A lane profile (Reliability/Velocity/Mismatch)."""
    label: str
    description: str
    defaults: LaneDefaults
    recommended_templates: List[str] = []


class RoleDefault(BaseModel):
    """Default role within a pod template."""
    family: str
    title: str
    level: str  # J, M, S
    count: int = 1


class PodDefinition(BaseModel):
    """A pod within a template."""
    pod_id: str
    label: str
    role_defaults: List[RoleDefault] = []


class PodTemplate(BaseModel):
    """A pod template with structure and edges."""
    label: str
    description: str
    pods: List[PodDefinition] = []
    edges: List[List[str]] = []  # pairs of pod_ids


class Role(BaseModel):
    """An editable role in a scenario."""
    id: str = ""
    pod_id: str
    family: str
    title: str
    level: str  # J, M, S
    count: int = 1
    ai_density: int = 0  # 0-3
    tth_min: int = 4
    tth_typ: int = 8
    tth_max: int = 12
    comp_low: int = 150000
    comp_typ: int = 200000
    comp_high: int = 250000
    notes: str = ""


class Pod(BaseModel):
    """A pod in a scenario."""
    pod_id: str
    label: str
    roles: List[Role] = []


class Scenario(BaseModel):
    """A complete scenario plan."""
    name: str
    lane_id: str
    template_id: str
    pods: List[Pod] = []
    edges: List[List[str]] = []

    def total_headcount(self) -> int:
        """Calculate total headcount across all pods."""
        return sum(role.count for pod in self.pods for role in pod.roles)

    def headcount_by_level(self) -> Dict[str, int]:
        """Get headcount by seniority level."""
        counts = {"J": 0, "M": 0, "S": 0}
        for pod in self.pods:
            for role in pod.roles:
                if role.level in counts:
                    counts[role.level] += role.count
        return counts

    def pod_headcount(self, pod_id: str) -> int:
        """Get headcount for a specific pod."""
        for pod in self.pods:
            if pod.pod_id == pod_id:
                return sum(role.count for role in pod.roles)
        return 0

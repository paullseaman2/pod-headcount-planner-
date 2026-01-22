"""Pod Headcount Planner - Streamlit Application."""

import streamlit as st
import uuid

from src.logic import (
    load_lanes,
    load_pod_templates,
    create_scenario_from_template,
    get_lane_options,
    get_template_options,
)
from src.charts import (
    create_topology_chart,
    create_seniority_chart,
    create_time_to_hire_chart,
)
from src.export import export_chart_png, export_scenarios_xlsx
from src.model import Scenario, Pod, Role


# Page config
st.set_page_config(
    page_title="Pod Headcount Planner",
    page_icon="📊",
    layout="wide",
)

# Initialize session state
if "lanes" not in st.session_state:
    st.session_state.lanes = load_lanes()

if "templates" not in st.session_state:
    st.session_state.templates = load_pod_templates()

if "scenarios" not in st.session_state:
    st.session_state.scenarios = {}

if "active_scenario" not in st.session_state:
    st.session_state.active_scenario = None


def main():
    st.title("Pod Headcount Planner")
    st.caption("Lane-aware headcount planning for startups. Defaults applied based on lane selection (editable).")

    # Sidebar - Scenario Management
    with st.sidebar:
        st.header("Scenarios")

        # Create new scenario
        with st.expander("Create New Scenario", expanded=len(st.session_state.scenarios) == 0):
            scenario_name = st.text_input("Scenario Name", value="Baseline")

            lane_options = get_lane_options(st.session_state.lanes)
            lane_id = st.selectbox(
                "Lane",
                options=[l[0] for l in lane_options],
                format_func=lambda x: dict(lane_options).get(x, x),
            )
            st.caption("Lane selection applies default assumptions for seniority mix, AI density, and time-to-hire. All values remain editable.")

            # Show lane description
            if lane_id:
                lane = st.session_state.lanes.get(lane_id)
                if lane:
                    st.caption(f"*{lane.description}*")

            template_options = get_template_options(st.session_state.templates)
            template_id = st.selectbox(
                "Pod Template",
                options=[t[0] for t in template_options],
                format_func=lambda x: dict(template_options).get(x, x),
            )

            if st.button("Create Scenario", type="primary"):
                if scenario_name and lane_id and template_id:
                    scenario = create_scenario_from_template(
                        name=scenario_name,
                        lane_id=lane_id,
                        template_id=template_id,
                        lanes=st.session_state.lanes,
                        templates=st.session_state.templates,
                    )
                    scenario_key = f"{scenario_name}_{uuid.uuid4().hex[:4]}"
                    st.session_state.scenarios[scenario_key] = scenario
                    st.session_state.active_scenario = scenario_key
                    st.rerun()

        # Scenario list
        st.divider()
        for key, scenario in st.session_state.scenarios.items():
            col1, col2 = st.columns([3, 1])
            with col1:
                if st.button(
                    f"📋 {scenario.name}",
                    key=f"select_{key}",
                    use_container_width=True,
                    type="primary" if key == st.session_state.active_scenario else "secondary",
                ):
                    st.session_state.active_scenario = key
                    st.rerun()
            with col2:
                if st.button("🗑️", key=f"delete_{key}"):
                    del st.session_state.scenarios[key]
                    if st.session_state.active_scenario == key:
                        st.session_state.active_scenario = None
                    st.rerun()

        # Export section
        if st.session_state.scenarios:
            st.divider()
            st.subheader("Export")

            if st.button("📥 Export All to XLSX", use_container_width=True):
                scenarios = list(st.session_state.scenarios.values())
                filepath = export_scenarios_xlsx(scenarios)
                st.success(f"Exported to {filepath}")

    # Main content
    if st.session_state.active_scenario and st.session_state.active_scenario in st.session_state.scenarios:
        scenario = st.session_state.scenarios[st.session_state.active_scenario]
        render_scenario_editor(scenario)
    else:
        st.info("Create a scenario using the sidebar to get started.")


def render_scenario_editor(scenario: Scenario):
    """Render the scenario editor with charts and role table."""

    # Header with stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Headcount", scenario.total_headcount())
    with col2:
        levels = scenario.headcount_by_level()
        st.metric("Junior / Mid / Senior", f"{levels['J']} / {levels['M']} / {levels['S']}")
    with col3:
        st.metric("Pods", len(scenario.pods))
    with col4:
        lane = st.session_state.lanes.get(scenario.lane_id)
        st.metric("Lane", lane.label if lane else scenario.lane_id)

    # Charts
    st.divider()
    chart_tabs = st.tabs(["🔗 Topology", "📊 Seniority Mix", "⏱️ Time to Hire"])

    with chart_tabs[0]:
        fig = create_topology_chart(scenario)
        st.plotly_chart(fig, use_container_width=True)
        if st.button("Export Topology PNG", key="export_topology"):
            filepath = export_chart_png(fig, f"{scenario.name}_topology.png")
            st.success(f"Exported to {filepath}")

    with chart_tabs[1]:
        fig = create_seniority_chart(scenario)
        st.plotly_chart(fig, use_container_width=True)
        if st.button("Export Seniority PNG", key="export_seniority"):
            filepath = export_chart_png(fig, f"{scenario.name}_seniority.png")
            st.success(f"Exported to {filepath}")

    with chart_tabs[2]:
        fig = create_time_to_hire_chart(scenario)
        st.plotly_chart(fig, use_container_width=True)
        if st.button("Export TTH PNG", key="export_tth"):
            filepath = export_chart_png(fig, f"{scenario.name}_tth.png")
            st.success(f"Exported to {filepath}")

    # Role editor
    st.divider()
    st.subheader("Edit Roles")

    for pod_idx, pod in enumerate(scenario.pods):
        # Calculate pod-level AI density summary
        pod_headcount = sum(r.count for r in pod.roles)
        if pod.roles:
            avg_ai = sum(r.ai_density * r.count for r in pod.roles) / max(pod_headcount, 1)
            ai_label = "Low" if avg_ai <= 1.0 else "Med" if avg_ai <= 2.0 else "High"
        else:
            ai_label = "-"

        with st.expander(f"📦 {pod.label} ({pod_headcount} HC) · AI: {ai_label}", expanded=True):
            # Column headers
            hdr_cols = st.columns([2, 1, 1, 1, 1, 1, 1, 1, 0.5])
            hdr_cols[0].caption("Title")
            hdr_cols[1].caption("Level")
            hdr_cols[2].caption("Count")
            hdr_cols[3].caption("AI Density")
            hdr_cols[4].caption("TTH Min")
            hdr_cols[5].caption("TTH Typ")
            hdr_cols[6].caption("TTH Max")
            hdr_cols[7].caption("Comp")

            for role_idx, role in enumerate(pod.roles):
                render_role_editor(scenario, pod_idx, role_idx, role)

            # Add role button
            if st.button(f"➕ Add Role to {pod.label}", key=f"add_role_{pod.pod_id}"):
                lane = st.session_state.lanes.get(scenario.lane_id)
                new_role = Role(
                    id=str(uuid.uuid4())[:8],
                    pod_id=pod.pod_id,
                    family="eng_product",
                    title="New Role",
                    level="M",
                    count=1,
                    ai_density=lane.defaults.ai_density_by_family.get("eng_product", 1) if lane else 1,
                    tth_min=4,
                    tth_typ=8,
                    tth_max=12,
                    comp_low=150000,
                    comp_typ=200000,
                    comp_high=250000,
                )
                scenario.pods[pod_idx].roles.append(new_role)
                st.rerun()


def render_role_editor(scenario: Scenario, pod_idx: int, role_idx: int, role: Role):
    """Render an editable role row."""
    cols = st.columns([2, 1, 1, 1, 1, 1, 1, 1, 0.5])

    with cols[0]:
        new_title = st.text_input("Title", value=role.title, key=f"title_{role.id}", label_visibility="collapsed")
        if new_title != role.title:
            scenario.pods[pod_idx].roles[role_idx].title = new_title

    with cols[1]:
        new_level = st.selectbox(
            "Level",
            options=["J", "M", "S"],
            index=["J", "M", "S"].index(role.level),
            key=f"level_{role.id}",
            label_visibility="collapsed",
        )
        if new_level != role.level:
            scenario.pods[pod_idx].roles[role_idx].level = new_level

    with cols[2]:
        new_count = st.number_input(
            "Count",
            min_value=1,
            max_value=20,
            value=role.count,
            key=f"count_{role.id}",
            label_visibility="collapsed",
        )
        if new_count != role.count:
            scenario.pods[pod_idx].roles[role_idx].count = new_count

    with cols[3]:
        new_ai = st.selectbox(
            "AI Density",
            options=[0, 1, 2, 3],
            index=role.ai_density,
            key=f"ai_{role.id}",
            format_func=lambda x: ["None", "Low", "Med", "High"][x],
            label_visibility="collapsed",
            help="AI Density (Force Multiplier / Risk Lever): Relative reliance on AI systems for this role's execution. Higher values increase throughput but increase verification and orchestration risk.",
        )
        if new_ai != role.ai_density:
            scenario.pods[pod_idx].roles[role_idx].ai_density = new_ai

    with cols[4]:
        new_tth_min = st.number_input(
            "TTH Min",
            min_value=1,
            max_value=52,
            value=role.tth_min,
            key=f"tth_min_{role.id}",
            label_visibility="collapsed",
        )
        if new_tth_min != role.tth_min:
            scenario.pods[pod_idx].roles[role_idx].tth_min = new_tth_min

    with cols[5]:
        new_tth_typ = st.number_input(
            "TTH Typ",
            min_value=1,
            max_value=52,
            value=role.tth_typ,
            key=f"tth_typ_{role.id}",
            label_visibility="collapsed",
        )
        if new_tth_typ != role.tth_typ:
            scenario.pods[pod_idx].roles[role_idx].tth_typ = new_tth_typ

    with cols[6]:
        new_tth_max = st.number_input(
            "TTH Max",
            min_value=1,
            max_value=52,
            value=role.tth_max,
            key=f"tth_max_{role.id}",
            label_visibility="collapsed",
        )
        if new_tth_max != role.tth_max:
            scenario.pods[pod_idx].roles[role_idx].tth_max = new_tth_max

    with cols[7]:
        st.caption(f"${role.comp_typ:,}")

    with cols[8]:
        if st.button("🗑️", key=f"delete_role_{role.id}"):
            scenario.pods[pod_idx].roles.pop(role_idx)
            st.rerun()


if __name__ == "__main__":
    main()

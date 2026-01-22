"""Plotly charts for pod headcount planner."""

import math
from typing import List, Dict
import plotly.graph_objects as go

from .model import Scenario


def create_topology_chart(scenario: Scenario) -> go.Figure:
    """Create a wheel-and-spoke pod topology diagram."""
    pods = scenario.pods
    edges = scenario.edges
    n_pods = len(pods)

    if n_pods == 0:
        fig = go.Figure()
        fig.add_annotation(text="No pods defined", x=0.5, y=0.5, showarrow=False)
        return fig

    # Calculate positions in a circle
    pod_positions = {}
    pod_headcounts = {}
    for i, pod in enumerate(pods):
        angle = 2 * math.pi * i / n_pods - math.pi / 2  # Start from top
        x = math.cos(angle)
        y = math.sin(angle)
        pod_positions[pod.pod_id] = (x, y)
        pod_headcounts[pod.pod_id] = sum(role.count for role in pod.roles)

    # Calculate edge coordination loads (headcount product)
    edge_loads = []
    for edge in edges:
        if len(edge) == 2 and edge[0] in pod_positions and edge[1] in pod_positions:
            hc1 = pod_headcounts.get(edge[0], 1)
            hc2 = pod_headcounts.get(edge[1], 1)
            load = hc1 * hc2
            edge_loads.append((edge, load))

    # Determine thickness thresholds (3 levels: thin/default/thick)
    if edge_loads:
        loads = [l for _, l in edge_loads]
        min_load, max_load = min(loads), max(loads)
        load_range = max_load - min_load if max_load > min_load else 1
        low_thresh = min_load + load_range / 3
        high_thresh = min_load + 2 * load_range / 3
    else:
        low_thresh, high_thresh = 0, 0

    # Group edges by thickness level
    thin_edges = {"x": [], "y": []}   # width=1
    med_edges = {"x": [], "y": []}    # width=2
    thick_edges = {"x": [], "y": []}  # width=4

    for edge, load in edge_loads:
        x0, y0 = pod_positions[edge[0]]
        x1, y1 = pod_positions[edge[1]]
        if load <= low_thresh:
            thin_edges["x"].extend([x0, x1, None])
            thin_edges["y"].extend([y0, y1, None])
        elif load <= high_thresh:
            med_edges["x"].extend([x0, x1, None])
            med_edges["y"].extend([y0, y1, None])
        else:
            thick_edges["x"].extend([x0, x1, None])
            thick_edges["y"].extend([y0, y1, None])

    # Create node data
    node_x = []
    node_y = []
    node_text = []
    node_hover = []
    node_sizes = []

    for pod in pods:
        x, y = pod_positions[pod.pod_id]
        node_x.append(x)
        node_y.append(y)

        headcount = sum(role.count for role in pod.roles)

        # Calculate pod-level AI density
        if pod.roles and headcount > 0:
            avg_ai = sum(r.ai_density * r.count for r in pod.roles) / headcount
            ai_label = "Low" if avg_ai <= 1.0 else "Med" if avg_ai <= 2.0 else "High"
        else:
            ai_label = "-"

        node_text.append(f"{pod.label}<br>({headcount}) AI:{ai_label}")

        # Build hover text with role details
        hover_lines = [f"<b>{pod.label}</b>", f"Total: {headcount}", f"AI Density: {ai_label}"]
        for role in pod.roles:
            ai_str = "●" * role.ai_density if role.ai_density > 0 else "-"
            hover_lines.append(f"• {role.title} ({role.level}): {role.count} [AI: {ai_str}]")
        node_hover.append("<br>".join(hover_lines))

        # Size based on headcount
        node_sizes.append(30 + headcount * 8)

    # Create figure
    fig = go.Figure()

    # Add edges with varying thickness based on coordination intensity
    if thin_edges["x"]:
        fig.add_trace(go.Scatter(
            x=thin_edges["x"], y=thin_edges["y"],
            mode='lines',
            line=dict(width=1, color='#888'),
            hoverinfo='none',
            showlegend=False,
        ))
    if med_edges["x"]:
        fig.add_trace(go.Scatter(
            x=med_edges["x"], y=med_edges["y"],
            mode='lines',
            line=dict(width=2, color='#888'),
            hoverinfo='none',
            showlegend=False,
        ))
    if thick_edges["x"]:
        fig.add_trace(go.Scatter(
            x=thick_edges["x"], y=thick_edges["y"],
            mode='lines',
            line=dict(width=4, color='#888'),
            hoverinfo='none',
            showlegend=False,
        ))

    # Add nodes
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        marker=dict(
            size=node_sizes,
            color='#4A90D9',
            line=dict(width=2, color='white'),
        ),
        text=node_text,
        textposition='bottom center',
        hovertext=node_hover,
        hoverinfo='text',
        name='Pods',
    ))

    fig.update_layout(
        title=dict(text=f"Pod Topology: {scenario.name}", x=0.5),
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.5, 1.5]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.5, 1.5]),
        margin=dict(l=20, r=20, t=60, b=20),
        height=500,
        plot_bgcolor='white',
    )

    return fig


def create_seniority_chart(scenario: Scenario) -> go.Figure:
    """Create a stacked bar chart of seniority mix by pod."""
    pods = scenario.pods

    if not pods:
        fig = go.Figure()
        fig.add_annotation(text="No pods defined", x=0.5, y=0.5, showarrow=False)
        return fig

    pod_labels = []
    junior_counts = []
    mid_counts = []
    senior_counts = []

    for pod in pods:
        pod_labels.append(pod.label)
        j, m, s = 0, 0, 0
        for role in pod.roles:
            if role.level == "J":
                j += role.count
            elif role.level == "M":
                m += role.count
            elif role.level == "S":
                s += role.count
        junior_counts.append(j)
        mid_counts.append(m)
        senior_counts.append(s)

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name='Junior',
        x=pod_labels,
        y=junior_counts,
        marker_color='#7CB342',
    ))
    fig.add_trace(go.Bar(
        name='Mid',
        x=pod_labels,
        y=mid_counts,
        marker_color='#FFA726',
    ))
    fig.add_trace(go.Bar(
        name='Senior',
        x=pod_labels,
        y=senior_counts,
        marker_color='#5C6BC0',
    ))

    fig.update_layout(
        title=dict(text=f"Seniority Mix: {scenario.name}", x=0.5),
        barmode='stack',
        xaxis_title="Pod",
        yaxis_title="Headcount",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        margin=dict(l=40, r=20, t=80, b=40),
        height=400,
    )

    return fig


def create_time_to_hire_chart(scenario: Scenario) -> go.Figure:
    """Create a bar chart showing time-to-hire ranges by role."""
    roles = []
    for pod in scenario.pods:
        for role in pod.roles:
            roles.append({
                "label": f"{role.title} ({pod.label})",
                "min": role.tth_min,
                "typ": role.tth_typ,
                "max": role.tth_max,
            })

    if not roles:
        fig = go.Figure()
        fig.add_annotation(text="No roles defined", x=0.5, y=0.5, showarrow=False)
        return fig

    labels = [r["label"] for r in roles]
    mins = [r["min"] for r in roles]
    typs = [r["typ"] for r in roles]
    maxs = [r["max"] for r in roles]

    fig = go.Figure()

    # Show typical with error bars for min/max
    fig.add_trace(go.Bar(
        name='Time to Hire (weeks)',
        y=labels,
        x=typs,
        orientation='h',
        marker_color='#4A90D9',
        error_x=dict(
            type='data',
            symmetric=False,
            array=[m - t for m, t in zip(maxs, typs)],
            arrayminus=[t - n for t, n in zip(typs, mins)],
            color='#333',
            thickness=1.5,
            width=4,
        ),
        hovertemplate='%{y}<br>Min: %{customdata[0]}w, Typ: %{x}w, Max: %{customdata[1]}w<extra></extra>',
        customdata=list(zip(mins, maxs)),
    ))

    fig.update_layout(
        title=dict(text=f"Time to Hire: {scenario.name}", x=0.5),
        xaxis_title="Weeks",
        yaxis_title="",
        margin=dict(l=200, r=20, t=60, b=40),
        height=max(300, len(roles) * 35 + 100),
    )

    return fig

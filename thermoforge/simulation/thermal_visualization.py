"""Interactive thermal-cycle visualization for ThermoForge."""

import plotly.graph_objects as go

from thermoforge.simulation.thermal_profile import ThermalProfile


PHASE_COLORS = {
    "Heating": "#38BDF8",
    "Holding": "#818CF8",
    "Cooling": "#34D399",
    "Complete": "#94A3B8",
}


def create_thermal_cycle_figure(
    profile: ThermalProfile,
    target_temperature_c: float,
) -> go.Figure:
    """Create a continuous temperature-time chart with colored phases."""

    figure = go.Figure()

    times = list(profile.time_min)
    temperatures = list(profile.temperature_c)
    phases = list(profile.phase)

    # Draw one continuous curve so phase boundaries remain connected.
    figure.add_trace(
        go.Scatter(
            x=times,
            y=temperatures,
            mode="lines",
            name="Thermal cycle",
            line={"color": "#CBD5E1", "width": 2},
            hovertemplate=(
                "Time: %{x:.1f} min"
                "<br>Temperature: %{y:.1f} °C"
                "<extra></extra>"
            ),
        )
    )

    # Overlay each phase, including its neighboring boundary point.
    for phase_name in ("Heating", "Holding", "Cooling"):
        indices = [
            index
            for index, phase in enumerate(phases)
            if phase == phase_name
        ]

        if not indices:
            continue

        start = max(0, indices[0] - 1)
        end = min(len(times) - 1, indices[-1] + 1)
        phase_indices = list(range(start, end + 1))

        figure.add_trace(
            go.Scatter(
                x=[times[index] for index in phase_indices],
                y=[temperatures[index] for index in phase_indices],
                mode="lines",
                name=phase_name,
                line={
                    "color": PHASE_COLORS[phase_name],
                    "width": 3,
                },
                customdata=[
                    [phases[index]] for index in phase_indices
                ],
                hovertemplate=(
                    "Time: %{x:.1f} min"
                    "<br>Temperature: %{y:.1f} °C"
                    "<br>Phase: %{customdata[0]}"
                    "<extra></extra>"
                ),
            )
        )

    figure.add_hline(
        y=target_temperature_c,
        line_dash="dash",
        line_color="#F59E0B",
        annotation_text=f"Target: {target_temperature_c:.1f} °C",
        annotation_position="top left",
    )

    figure.update_layout(
        title={
            "text": "THERMAL CYCLE PROFILE",
            "x": 0.02,
            "xanchor": "left",
        },
        template="plotly_dark",
        paper_bgcolor="#0B1020",
        plot_bgcolor="#0B1020",
        font={
            "family": "Arial, sans-serif",
            "color": "#F1F5F9",
        },
        xaxis_title="Time (minutes)",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        legend_title="Process Phase",
        margin={"l": 65, "r": 30, "t": 75, "b": 60},
    )

    figure.update_xaxes(
        showgrid=True,
        gridcolor="rgba(148, 163, 184, 0.15)",
        zeroline=False,
    )

    figure.update_yaxes(
        showgrid=True,
        gridcolor="rgba(148, 163, 184, 0.15)",
        zeroline=False,
    )

    return figure

"""Interactive thermal-cycle visualization for ThermoForge."""

import plotly.graph_objects as go

from thermoforge.simulation.thermal_profile import ThermalProfile


PHASE_COLORS = {
    "Heating": "#B4835A",
    "Holding": "#AA8154",
    "Cooling": "#7D8B97",
    "Complete": "#938B80",
}


def create_thermal_cycle_figure(
    profile: ThermalProfile,
    target_temperature_c: float,
    *,
    theme_mode: str = "dark",
) -> go.Figure:
    """Create a continuous interactive temperature-time chart."""
    is_light = theme_mode == "light"
    line_copper = "#92623D" if is_light else "#B4835A"
    line_amber = "#8A623C" if is_light else "#AA8154"
    marker_border = "#FAF6F0" if is_light else "#131518"
    paper_bg = "#FAF6F0" if is_light else "#1D1B18"
    plot_bg = "#F4EEE5" if is_light else "#161513"
    text_col = "#231F1B" if is_light else "#EFEAE2"
    tick_col = "#4A433B" if is_light else "#CBC3B7"
    grid_col = "rgba(116, 106, 95, 0.16)" if is_light else "rgba(196, 154, 114, 0.12)"

    figure = go.Figure()

    # Draw the complete thermal cycle as one continuous line.
    figure.add_trace(
        go.Scatter(
            x=profile.time_min,
            y=profile.temperature_c,
            mode="lines",
            name="Thermal Cycle",
            line={
                "color": line_copper,
                "width": 3,
            },
            fill="tozeroy",
            fillcolor="rgba(146, 98, 61, 0.11)" if is_light else "rgba(180, 131, 90, 0.10)",
            customdata=[[phase] for phase in profile.phase],
            hovertemplate=(
                "Time: %{x:.1f} min"
                "<br>Temperature: %{y:.1f} °C"
                "<br>Phase: %{customdata[0]}"
                "<extra></extra>"
            ),
        )
    )

    # Mark the transitions between process phases.
    for index in range(1, len(profile.phase)):
        if profile.phase[index] != profile.phase[index - 1]:
            figure.add_trace(
                go.Scatter(
                    x=[profile.time_min[index]],
                    y=[profile.temperature_c[index]],
                    mode="markers",
                    name=f"{profile.phase[index - 1]} -> {profile.phase[index]}",
                    marker={
                        "size": 9,
                        "color": PHASE_COLORS.get(
                            profile.phase[index], "#989DA6"
                        ),
                        "line": {"width": 1.2, "color": marker_border},
                    },
                    showlegend=True,
                    hovertemplate=(
                        "Time: %{x:.1f} min"
                        "<br>Temperature: %{y:.1f} °C"
                        "<extra></extra>"
                    ),
                )
            )

    figure.add_hline(
        y=target_temperature_c,
        line_dash="dash",
        line_color=line_amber,
        annotation_text=f"Target: {target_temperature_c:.1f} °C",
        annotation_position="top left",
        annotation_font={"color": text_col},
    )

    serif_font = '"EB Garamond", "Garamond", "Times New Roman", serif'
    mono_font = '"JetBrains Mono", "IBM Plex Mono", monospace'

    figure.update_layout(
        autosize=True,
        title={
            "text": "Programmed Thermal Cycle Profile",
            "x": 0.0,
            "xanchor": "left",
            "automargin": True,
            "font": {"family": serif_font, "size": 17, "color": text_col},
        },
        template="plotly_white" if is_light else "plotly_dark",
        paper_bgcolor=paper_bg,
        plot_bgcolor=plot_bg,
        font={
            "family": serif_font,
            "color": text_col,
            "size": 14,
        },
        xaxis_title="Elapsed Time, t (min)",
        yaxis_title="Temperature, T (°C)",
        hovermode="x unified",
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.24,
            "xanchor": "left",
            "x": 0,
            "font": {"family": serif_font, "size": 12.5, "color": text_col},
        },
        margin={"l": 52, "r": 24, "t": 54, "b": 98},
    )

    figure.update_xaxes(
        automargin=True,
        showgrid=True,
        gridcolor=grid_col,
        zeroline=False,
        title_font={"family": serif_font, "size": 14, "color": text_col},
        tickfont={"family": mono_font, "size": 11, "color": tick_col},
    )

    figure.update_yaxes(
        automargin=True,
        showgrid=True,
        gridcolor=grid_col,
        zeroline=False,
        title_font={"family": serif_font, "size": 14, "color": text_col},
        tickfont={"family": mono_font, "size": 11, "color": tick_col},
    )

    return figure

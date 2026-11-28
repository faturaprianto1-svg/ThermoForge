"""Three-mode Blast Furnace Thermal Sankey diagram builders for ThermoForge.

Type 1: Creative & Humorous ("Dapur Raksasa Krusibel" playful narrative)
Type 2: Professional Engineering (restrained muted-copper/charcoal SI ledger)
Type 3: Flexible Interactive Builder (custom units, orientation, filtering, palettes)
"""

from __future__ import annotations

from typing import Sequence

import plotly.graph_objects as go

from app.ui.theme import THERMOFORGE_MONO_STACK, THERMOFORGE_SERIF_STACK, apply_editorial_plotly_layout
from thermoforge.thermodynamics.furnace_balance import BlastFurnaceBalanceResult


def build_creative_fun_sankey(
    result: BlastFurnaceBalanceResult,
    *,
    theme_mode: str = "dark",
) -> go.Figure:
    """Build Type 1: Playful, colorful, humorous character-driven blast furnace Sankey."""
    is_light = theme_mode == "light"
    paper_bg = "#FAF6F0" if is_light else "#1D1B18"
    text_col = "#231F1B" if is_light else "#EFEAE2"

    hi = result.heat_input_mj
    ho = result.heat_output_mj
    total_in = max(1e-6, result.total_heat_input_mj)

    # Center node connects inputs (0..3) -> furnace hub (4) -> humorous output sinks (5..11)
    labels = [
        f"☕ Kopi & Kokas Ngegas (C→CO)\n{hi['Primary C to CO Oxidation']:,.0f} MJ",
        f"💨 Oksidasi Lanjutan (CO→CO₂)\n{hi['Secondary CO to CO2 Oxidation']:,.0f} MJ",
        f"🔥 Tiupan Angin Hangat (Hot Blast)\n{hi['Hot Blast Sensible Heat']:,.0f} MJ",
        f"🪨 Pelukan Terak Eksoterm\n{hi['Slag Silicate Formation Heat']:,.0f} MJ",
        f"🌋 Tanur Krusibel (1500°C)\n{total_in:,.0f} MJ/tHM",
        f"⚔️ Putus Cinta Oksigen & Besi\n{ho['Oxide Reduction (Fe2O3 & SiO2)']:,.0f} MJ ({ho['Oxide Reduction (Fe2O3 & SiO2)']/total_in*100:.1f}%)",
        f"🫠 Besi Cair Sultan Minta Dituang\n{ho['Hot Metal Sensible & Latent']:,.0f} MJ ({ho['Hot Metal Sensible & Latent']/total_in*100:.1f}%)",
        f"🛁 Terak Nyantai di Kolam Atas\n{ho['Molten Slag Enthalpy']:,.0f} MJ ({ho['Molten Slag Enthalpy']/total_in*100:.1f}%)",
        f"🧂 Batu Kapur Masuk Angin\n{ho['Limestone Calcination']:,.0f} MJ ({ho['Limestone Calcination']/total_in*100:.1f}%)",
        f"💧 Keringat Uap Kokas\n{ho['Moisture Evaporation']:,.0f} MJ ({ho['Moisture Evaporation']/total_in*100:.1f}%)",
        f"🎈 Gas Cerobong Numpang Lewat\n{ho['Top Gas Sensible Heat']:,.0f} MJ ({ho['Top Gas Sensible Heat']/total_in*100:.1f}%)",
        f"🥵 Bocor Halus Dinding Tanur\n{ho['Wall, Cooling & Shell Loss']:,.0f} MJ ({ho['Wall, Cooling & Shell Loss']/total_in*100:.1f}%)",
    ]

    node_colors = [
        "#E07A5F", "#F2CC8F", "#F4A261", "#81B29A",
        "#D4834E",
        "#C8553D", "#E9B44C", "#9B7E5E", "#7D9B76", "#5E8C9E", "#8E9AAF", "#B56576",
    ]
    link_colors = [
        "rgba(224,122,95,0.42)", "rgba(242,204,143,0.42)", "rgba(244,162,97,0.42)", "rgba(129,178,154,0.42)",
        "rgba(200,85,61,0.42)", "rgba(233,180,76,0.42)", "rgba(155,126,94,0.42)", "rgba(125,155,118,0.42)",
        "rgba(94,140,158,0.42)", "rgba(142,154,175,0.42)", "rgba(181,101,118,0.42)",
    ]

    sources = [0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4]
    targets = [4, 4, 4, 4, 5, 6, 7, 8, 9, 10, 11]
    values = [
        hi["Primary C to CO Oxidation"],
        hi["Secondary CO to CO2 Oxidation"],
        hi["Hot Blast Sensible Heat"],
        hi["Slag Silicate Formation Heat"],
        ho["Oxide Reduction (Fe2O3 & SiO2)"],
        ho["Hot Metal Sensible & Latent"],
        ho["Molten Slag Enthalpy"],
        ho["Limestone Calcination"],
        ho["Moisture Evaporation"],
        ho["Top Gas Sensible Heat"],
        ho["Wall, Cooling & Shell Loss"],
    ]
    custom_jokes = [
        "Kokas + PCI dibakar jadi CO di raceway. Semangat kerja awal shift!",
        "Gas CO naik dan ikutan menyumbang panas saat bereaksi jadi CO2.",
        "Udara bertekanan dipanaskan Cowper Stove biar tanur nggak masuk angin.",
        "CaO dan SiO2 bersatu membentuk silikat terak sambil melepaskan hangatnya cinta.",
        "Energi terbesar habis buat memaksa oksigen cerai dari bijih besi!",
        "Investasi utama pabrik: 1 ton besi cair 1480°C siap masuk ladang cuan.",
        "Impuritas ikut meleleh santai dan mengapung di atas logam cair.",
        "CaCO3 pecah jadi CaO + CO2 karena kebanyakan tekanan batin dan panas.",
        "Sisa air kokas/PCI langsung nguap sebelum sempat bikin kopi.",
        "Masih bawa sisa panas kabur ke puncak cerobong buat dipanen lagi nanti.",
        "Sebagian panas kabur lewat dinding bata dan pipa pendingin (kulkas tanur).",
    ]

    fig = go.Figure(
        data=[
            go.Sankey(
                arrangement="snap",
                node=dict(
                    pad=18,
                    thickness=20,
                    line=dict(color="rgba(255,255,255,0.22)", width=0.8),
                    label=labels,
                    color=node_colors,
                    hovertemplate="%{label}<extra></extra>",
                ),
                link=dict(
                    source=sources,
                    target=targets,
                    value=[max(0.1, float(v)) for v in values],
                    color=link_colors,
                    customdata=custom_jokes,
                    hovertemplate="%{source.label} -> %{target.label}<br><b>%{value:,.1f} MJ/tHM</b><br><i>%{customdata}</i><extra></extra>",
                ),
            )
        ]
    )

    fig.update_layout(
        autosize=True,
        title={
            "text": "Mode 1: Dapur Raksasa Krusibel (Creative & Playful Thermal Flow)",
            "font": {"family": THERMOFORGE_SERIF_STACK, "size": 17, "color": text_col},
            "x": 0.0,
            "automargin": True,
        },
        paper_bgcolor=paper_bg,
        plot_bgcolor=paper_bg,
        font={"family": THERMOFORGE_SERIF_STACK, "size": 12.5, "color": text_col},
        height=490,
        margin=dict(l=12, r=12, t=54, b=20),
    )
    return fig


def build_professional_sankey(
    result: BlastFurnaceBalanceResult,
    *,
    theme_mode: str = "dark",
) -> go.Figure:
    """Build Type 2: Formal muted-copper & charcoal First-Law thermal ledger Sankey."""
    is_light = theme_mode == "light"
    hi = result.heat_input_mj
    ho = result.heat_output_mj
    total_in = max(1e-6, result.total_heat_input_mj)

    labels = [
        f"Primary Oxidation C → CO ({hi['Primary C to CO Oxidation']:,.0f} MJ · {hi['Primary C to CO Oxidation']/total_in*100:.1f}%)",
        f"Indirect Oxidation CO → CO₂ ({hi['Secondary CO to CO2 Oxidation']:,.0f} MJ · {hi['Secondary CO to CO2 Oxidation']/total_in*100:.1f}%)",
        f"Hot Blast Sensible Heat ({hi['Hot Blast Sensible Heat']:,.0f} MJ · {hi['Hot Blast Sensible Heat']/total_in*100:.1f}%)",
        f"Slag Silicate Formation ({hi['Slag Silicate Formation Heat']:,.0f} MJ · {hi['Slag Silicate Formation Heat']/total_in*100:.1f}%)",
        f"Control Volume\n({total_in:,.0f} MJ/tHM)",
        f"Oxide Reduction Endotherm ({ho['Oxide Reduction (Fe2O3 & SiO2)']:,.0f} MJ · {ho['Oxide Reduction (Fe2O3 & SiO2)']/total_in*100:.1f}%)",
        f"Hot Metal Enthalpy ({ho['Hot Metal Sensible & Latent']:,.0f} MJ · {ho['Hot Metal Sensible & Latent']/total_in*100:.1f}%)",
        f"Molten Slag Enthalpy ({ho['Molten Slag Enthalpy']:,.0f} MJ · {ho['Molten Slag Enthalpy']/total_in*100:.1f}%)",
        f"Limestone Calcination ({ho['Limestone Calcination']:,.0f} MJ · {ho['Limestone Calcination']/total_in*100:.1f}%)",
        f"Moisture Evaporation ({ho['Moisture Evaporation']:,.0f} MJ · {ho['Moisture Evaporation']/total_in*100:.1f}%)",
        f"Top Gas Sensible Heat ({ho['Top Gas Sensible Heat']:,.0f} MJ · {ho['Top Gas Sensible Heat']/total_in*100:.1f}%)",
        f"Wall, Cooling & Shell Loss ({ho['Wall, Cooling & Shell Loss']:,.0f} MJ · {ho['Wall, Cooling & Shell Loss']/total_in*100:.1f}%)",
    ]

    node_colors = [
        "#B4835A", "#9B714D", "#C99A70", "#6F8E72",
        "#8D6949",
        "#A85D4E", "#C99A70", "#AA8154", "#7D8B97", "#6E7A84", "#8F877D", "#5E564F",
    ]
    link_colors = [
        "rgba(180,131,90,0.34)", "rgba(155,113,77,0.34)", "rgba(201,154,112,0.34)", "rgba(111,142,114,0.34)",
        "rgba(168,93,78,0.34)", "rgba(201,154,112,0.34)", "rgba(170,129,84,0.34)", "rgba(125,139,151,0.34)",
        "rgba(110,122,132,0.34)", "rgba(143,135,125,0.34)", "rgba(94,86,79,0.34)",
    ]

    sources = [0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4]
    targets = [4, 4, 4, 4, 5, 6, 7, 8, 9, 10, 11]
    values = [
        hi["Primary C to CO Oxidation"],
        hi["Secondary CO to CO2 Oxidation"],
        hi["Hot Blast Sensible Heat"],
        hi["Slag Silicate Formation Heat"],
        ho["Oxide Reduction (Fe2O3 & SiO2)"],
        ho["Hot Metal Sensible & Latent"],
        ho["Molten Slag Enthalpy"],
        ho["Limestone Calcination"],
        ho["Moisture Evaporation"],
        ho["Top Gas Sensible Heat"],
        ho["Wall, Cooling & Shell Loss"],
    ]

    fig = go.Figure(
        data=[
            go.Sankey(
                arrangement="perpendicular",
                node=dict(
                    pad=16,
                    thickness=18,
                    line=dict(color="rgba(196,154,114,0.38)" if not is_light else "rgba(74,67,59,0.28)", width=0.8),
                    label=labels,
                    color=node_colors,
                ),
                link=dict(
                    source=sources,
                    target=targets,
                    value=[max(0.1, float(v)) for v in values],
                    color=link_colors,
                    hovertemplate="%{source.label} -> %{target.label}<br>Enthalpy Flux: %{value:,.1f} MJ/tHM<extra></extra>",
                ),
            )
        ]
    )

    apply_editorial_plotly_layout(
        fig,
        title="Mode 2: First-Law Blast Furnace Energy & Enthalpy Ledger (MJ/tHM)",
        height=490,
        margin=dict(l=12, r=12, t=54, b=20),
        theme_mode=theme_mode,
    )
    fig.update_layout(font={"family": THERMOFORGE_SERIF_STACK, "size": 12.2})
    return fig


def build_flexible_sankey(
    result: BlastFurnaceBalanceResult,
    *,
    unit_mode: str = "MJ/tHM",
    orientation: str = "h",
    palette_name: str = "Bronze & Charcoal",
    min_share_pct: float = 0.0,
    link_opacity: float = 0.38,
    node_thickness: int = 20,
    node_pad: int = 16,
    excluded_outputs: Sequence[str] = (),
    custom_title: str = "Mode 3: Custom Interactive Thermal Sankey",
    theme_mode: str = "dark",
) -> tuple[go.Figure, list[dict[str, float | str]]]:
    """Build Type 3: Flexible user-configured Sankey with unit scaling, grouping, and table rows."""
    total_in = max(1e-6, result.total_heat_input_mj)

    scale = 1.0
    unit_suffix = "MJ/tHM"
    fmt = ",.1f"
    if unit_mode == "GJ/tHM":
        scale = 0.001
        unit_suffix = "GJ/tHM"
        fmt = ".3f"
    elif unit_mode == "% Total Input":
        scale = 100.0 / total_in
        unit_suffix = "%"
        fmt = ".2f"

    palette_bank = {
        "Bronze & Charcoal": (["#B4835A", "#9B714D", "#C99A70", "#6F8E72"], "#8D6949", ["#A85D4E", "#C99A70", "#AA8154", "#7D8B97", "#6E7A84", "#8F877D", "#5E564F"]),
        "Mineral Slate Blueprint": (["#5E8099", "#7D96AF", "#6F8E72", "#9A8F82"], "#4E667A", ["#B4835A", "#7D96AF", "#6F8E72", "#8E7F94", "#6B7C88", "#9D8B74", "#545B63"]),
        "Warm Thermal Ramp": (["#D98245", "#E5A45C", "#C1663D", "#8DA67B"], "#BA5A31", ["#C94C38", "#D98245", "#E5A45C", "#A68C69", "#7D8B97", "#9C7B63", "#645750"]),
    }
    in_cols, hub_col, out_cols = palette_bank.get(palette_name, palette_bank["Bronze & Charcoal"])

    def _rgba(hex_c: str, alpha: float) -> str:
        clean = hex_c.lstrip("#")
        r, g, b = int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16)
        return f"rgba({r},{g},{b},{alpha:.2f})"

    # Gather input streams
    labels: list[str] = []
    node_colors: list[str] = []
    sources: list[int] = []
    targets: list[int] = []
    values: list[float] = []
    link_colors: list[str] = []
    rows_export: list[dict[str, float | str]] = []

    in_items = list(result.heat_input_mj.items())
    for i, (k, mj_val) in enumerate(in_items):
        disp_val = mj_val * scale
        labels.append(f"{k} ({format(disp_val, fmt)} {unit_suffix})")
        node_colors.append(in_cols[i % len(in_cols)])

    hub_idx = len(labels)
    labels.append(f"Blast Furnace Volume ({format(total_in * scale, fmt)} {unit_suffix})")
    node_colors.append(hub_col)

    for i, (k, mj_val) in enumerate(in_items):
        disp_val = max(1e-6, mj_val * scale)
        sources.append(i)
        targets.append(hub_idx)
        values.append(disp_val)
        link_colors.append(_rgba(in_cols[i % len(in_cols)], link_opacity))
        rows_export.append(
            {
                "Direction": "Heat Input",
                "Source": k,
                "Target": "Blast Furnace Volume",
                "MJ/tHM": round(mj_val, 2),
                "Share (%)": round((mj_val / total_in) * 100.0, 2),
            }
        )

    # Filter & group minor output streams below min_share_pct
    grouped_other_mj = 0.0
    kept_outputs: list[tuple[str, float]] = []
    excluded_set = set(excluded_outputs)

    for k, mj_val in result.heat_output_mj.items():
        if k in excluded_set:
            continue
        pct = (mj_val / total_in) * 100.0
        if min_share_pct > 0.0 and pct < min_share_pct:
            grouped_other_mj += mj_val
        else:
            kept_outputs.append((k, mj_val))

    if grouped_other_mj > 0.0:
        kept_outputs.append((f"Grouped Minor Streams (<{min_share_pct:.1f}%)", grouped_other_mj))

    for j, (k, mj_val) in enumerate(kept_outputs):
        out_idx = len(labels)
        disp_val = max(1e-6, mj_val * scale)
        col_hex = out_cols[j % len(out_cols)]
        labels.append(f"{k} ({format(disp_val, fmt)} {unit_suffix})")
        node_colors.append(col_hex)
        sources.append(hub_idx)
        targets.append(out_idx)
        values.append(disp_val)
        link_colors.append(_rgba(col_hex, link_opacity))
        rows_export.append(
            {
                "Direction": "Heat Output",
                "Source": "Blast Furnace Volume",
                "Target": k,
                "MJ/tHM": round(mj_val, 2),
                "Share (%)": round((mj_val / total_in) * 100.0, 2),
            }
        )

    fig = go.Figure(
        data=[
            go.Sankey(
                orientation=orientation,
                arrangement="snap",
                node=dict(
                    pad=int(node_pad),
                    thickness=int(node_thickness),
                    line=dict(color="rgba(196,154,114,0.35)", width=0.8),
                    label=labels,
                    color=node_colors,
                ),
                link=dict(
                    source=sources,
                    target=targets,
                    value=values,
                    color=link_colors,
                    hovertemplate=f"%{{source.label}} -> %{{target.label}}<br>Flow: %{{value:{fmt}}} {unit_suffix}<extra></extra>",
                ),
            )
        ]
    )

    apply_editorial_plotly_layout(
        fig,
        title=custom_title.strip() or "Mode 3: Custom Interactive Thermal Sankey",
        height=520 if orientation == "h" else 600,
        margin=dict(l=12, r=12, t=54, b=20),
        theme_mode=theme_mode,
    )
    fig.update_layout(font={"family": THERMOFORGE_SERIF_STACK, "size": 12.2})
    return fig, rows_export

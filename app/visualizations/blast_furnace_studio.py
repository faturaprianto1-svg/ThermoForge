"""Advanced interactive Three.js Blast Furnace Studio component for ThermoForge."""

from __future__ import annotations

import json
from typing import Any

import streamlit.components.v1 as components

BLAST_FURNACE_STUDIO_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
<style>
  :root {
    --bg: #151413;
    --panel: rgba(27, 25, 22, 0.94);
    --panel-alt: rgba(36, 33, 29, 0.96);
    --border: rgba(196, 154, 114, 0.22);
    --border-accent: rgba(180, 131, 90, 0.58);
    --text: #efeae2;
    --muted: #938b80;
    --steel-blue: #7d8b97;
    --amber: #b4835a;
    --cyan: #6f8e72;
    --emerald: #6f8e72;
    --font-display: "EB Garamond", "Garamond", "Times New Roman", serif;
    --font-sans: "EB Garamond", "Garamond", "Times New Roman", serif;
    --font-mono: "JetBrains Mono", "IBM Plex Mono", monospace;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    font-size: 12px;
    user-select: none;
  }

  #studio-root {
    position: relative;
    width: 100%;
    height: 100%;
    background: radial-gradient(circle at 48% 42%, #211e1b 0%, #161412 56%, #11100f 100%);
    overflow: hidden;
  }

  canvas {
    display: block;
    width: 100%;
    height: 100%;
    touch-action: none;
  }

  .mono {
    font-family: var(--font-mono);
    font-variant-numeric: tabular-nums;
  }

  /* Top-Left Telemetry & Integrity Banner */
  #hud-header {
    position: absolute;
    top: 14px;
    left: 14px;
    z-index: 8;
    max-width: 440px;
    pointer-events: none;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .eyebrow-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .eyebrow {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    color: var(--amber);
  }

  .honesty-pill {
    font-size: 9.5px;
    font-weight: 600;
    letter-spacing: 0.6px;
    padding: 2px 7px;
    border-radius: 4px;
    background: rgba(111, 142, 114, 0.14);
    border: 1px solid rgba(111, 142, 114, 0.36);
    color: #c9d5c8;
  }

  #hud-header h2 {
    font-family: var(--font-display);
    font-size: 19px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #f1efea;
  }

  #hud-subtitle {
    font-size: 11px;
    color: var(--muted);
    line-height: 1.4;
  }

  /* Component Quick-Selector Strip (flows directly under header) */
  #quick-comp-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    max-width: 420px;
    margin-top: 4px;
    pointer-events: auto;
  }

  .comp-chip {
    background: rgba(29, 27, 24, 0.88);
    border: 1px solid var(--border);
    color: var(--muted);
    padding: 3px 7px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .comp-chip:hover {
    color: var(--text);
    border-color: var(--amber);
  }

  .comp-chip.active {
    background: rgba(180, 131, 90, 0.22);
    border-color: var(--amber);
    color: #efeae2;
  }

  /* Bottom-Left Legend & Live Scenario Context */
  #legend-box {
    position: absolute;
    left: 14px;
    bottom: 76px;
    z-index: 8;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 8px 10px;
    width: 230px;
    box-shadow: 0 6px 18px rgba(8, 7, 6, 0.32);
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .legend-title {
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 1.1px;
    color: #c99a70;
    text-transform: uppercase;
  }

  .legend-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px 8px;
    font-size: 10px;
    color: #cbc3b7;
  }

  .leg-item {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .swatch {
    width: 8px;
    height: 8px;
    border-radius: 2px;
    flex-shrink: 0;
  }

  .scenario-sync {
    border-top: 1px solid var(--border);
    padding-top: 6px;
    font-size: 10px;
    color: var(--muted);
    line-height: 1.45;
  }

  .scenario-sync strong {
    color: var(--text);
  }

  /* Right Component Explorer Panel */
  #explorer-panel {
    position: absolute;
    top: 14px;
    right: 14px;
    bottom: 76px;
    width: 318px;
    z-index: 9;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    box-shadow: 0 8px 24px rgba(8, 7, 6, 0.36);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    transition: transform 0.2s ease, opacity 0.2s ease;
  }

  #explorer-panel.collapsed {
    height: 36px;
    bottom: auto;
    width: 170px;
  }

  #explorer-panel.collapsed #explorer-scroll {
    display: none;
  }

  .panel-top {
    height: 36px;
    padding: 0 11px;
    background: rgba(20, 18, 16, 0.85);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;
  }

  .panel-top span {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    color: #c99a70;
    text-transform: uppercase;
  }

  .mini-btn {
    background: rgba(38, 34, 29, 0.9);
    border: 1px solid var(--border);
    color: var(--text);
    border-radius: 4px;
    padding: 3px 7px;
    font-size: 10px;
    cursor: pointer;
  }

  .mini-btn:hover {
    border-color: var(--amber);
  }

  #explorer-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  #explorer-scroll::-webkit-scrollbar { width: 5px; }
  #explorer-scroll::-webkit-scrollbar-thumb {
    background: rgba(180, 131, 90, 0.28);
    border-radius: 4px;
  }

  .comp-zone-badge {
    display: inline-block;
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #c99a70;
    margin-bottom: 3px;
  }

  #comp-title {
    font-size: 16px;
    font-weight: 700;
    color: #efeae2;
    margin-bottom: 4px;
  }

  #comp-summary {
    font-size: 11.5px;
    color: #cbc3b7;
    line-height: 1.5;
  }

  .exp-block {
    background: rgba(22, 20, 18, 0.72);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 8px 10px;
  }

  .exp-label {
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    color: #c99a70;
    margin-bottom: 4px;
  }

  .exp-text {
    font-size: 11px;
    color: #dcd5ca;
    line-height: 1.5;
  }

  .exp-warn {
    background: rgba(170, 129, 84, 0.11);
    border: 1px solid rgba(180, 131, 90, 0.32);
    border-radius: 6px;
    padding: 8px 10px;
    font-size: 10.5px;
    color: #e4d4be;
    line-height: 1.45;
  }

  .exp-actions {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }

  .btn-action {
    padding: 7px 8px;
    border-radius: 5px;
    border: 1px solid var(--border);
    background: rgba(34, 30, 26, 0.92);
    color: var(--text);
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .btn-action:hover {
    border-color: var(--amber);
    background: rgba(45, 40, 35, 0.96);
  }

  .btn-action.primary {
    background: rgba(146, 98, 61, 0.44);
    border-color: var(--amber);
    color: #efeae2;
  }

  /* Bottom Control Dock */
  #bottom-dock {
    position: absolute;
    left: 14px;
    right: 14px;
    bottom: 12px;
    z-index: 10;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 7px 10px;
    box-shadow: 0 8px 22px rgba(8, 7, 6, 0.34);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
  }

  .dock-group {
    display: flex;
    align-items: center;
    gap: 4px;
    flex-wrap: wrap;
  }

  .dock-divider {
    width: 1px;
    height: 22px;
    background: var(--border);
    margin: 0 2px;
  }

  .dock-btn {
    background: rgba(34, 30, 26, 0.88);
    border: 1px solid var(--border);
    color: #cbc3b7;
    border-radius: 5px;
    padding: 5px 9px;
    font-size: 10.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .dock-btn:hover {
    color: #efeae2;
    border-color: var(--amber);
  }

  .dock-btn.active {
    background: rgba(180, 131, 90, 0.24);
    border-color: var(--amber);
    color: #efeae2;
  }

  .dock-btn.blue-active {
    background: rgba(111, 142, 114, 0.22);
    border-color: var(--cyan);
    color: #dce6dc;
  }

  /* Hover Tooltip */
  #hover-tip {
    position: absolute;
    pointer-events: none;
    z-index: 20;
    background: rgba(22, 20, 18, 0.95);
    border: 1px solid var(--amber);
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 11px;
    color: #efeae2;
    display: none;
    white-space: nowrap;
  }

  #mobile-legend-toggle {
    display: none;
    pointer-events: auto;
  }

  @media (max-width: 768px) {
    #hud-header {
      top: 8px;
      left: 8px;
      right: 8px;
      max-width: none;
      gap: 4px;
    }

    #hud-header h2 {
      font-size: 15px;
      line-height: 1.15;
    }

    #hud-subtitle {
      font-size: 10px;
    }

    .honesty-pill {
      font-size: 9px;
      padding: 2px 6px;
    }

    #mobile-legend-toggle {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: rgba(29, 27, 24, 0.9);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 9.5px;
      font-weight: 600;
      cursor: pointer;
    }

    #mobile-legend-toggle.active {
      border-color: var(--amber);
      background: rgba(180, 131, 90, 0.25);
    }

    /* Keep all 12 quick zone chips swipeable horizontally on phones */
    #quick-comp-strip {
      display: flex !important;
      flex-wrap: nowrap !important;
      overflow-x: auto !important;
      overflow-y: hidden !important;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
      max-width: 100%;
      gap: 5px;
      padding-bottom: 2px;
    }

    #quick-comp-strip::-webkit-scrollbar {
      display: none;
    }

    .comp-chip {
      flex: 0 0 auto;
      white-space: nowrap;
      padding: 5px 9px;
      font-size: 10.5px;
    }

    /* Floating toggleable Key & Scenario card on mobile */
    #legend-box {
      display: none;
      left: 8px;
      right: auto;
      top: 96px;
      bottom: auto;
      width: min(260px, calc(100% - 16px));
      z-index: 14;
    }

    #legend-box.mobile-open {
      display: flex;
    }

    /* Turn Component Explorer into a compact bottom sheet above the full dock */
    #explorer-panel {
      top: auto;
      left: 8px;
      right: 8px;
      bottom: 132px;
      width: auto;
      height: auto;
      max-height: calc(100% - 245px);
      z-index: 12;
    }

    #explorer-panel.collapsed {
      left: auto;
      right: 8px;
      top: auto;
      bottom: 132px;
      height: 34px;
      width: auto;
      min-width: 165px;
      border-radius: 999px;
    }

    #explorer-panel.collapsed .panel-top {
      height: 34px;
      border-bottom: none;
      border-radius: 999px;
      gap: 8px;
    }

    #bottom-dock {
      left: 8px;
      right: 8px;
      bottom: 8px;
      padding: 6px 8px;
      gap: 5px;
    }

    .dock-divider {
      display: none;
    }

    .dock-group {
      flex-wrap: nowrap;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
      width: 100%;
      gap: 4px;
    }

    .dock-group::-webkit-scrollbar {
      display: none;
    }

    .dock-btn {
      flex: 0 0 auto;
      white-space: nowrap;
      padding: 6px 10px;
      font-size: 10.5px;
    }
  }
</style>
</head>
<body>
<div id="studio-root">
  <div id="hover-tip"></div>

  <div id="hud-header">
    <div class="eyebrow-row">
      <span class="eyebrow">ThermoForge · Blast Furnace Studio</span>
      <span id="mode-honesty-pill" class="honesty-pill">ILLUSTRATIVE 3D + NIST-JANAF SCENARIO</span>
      <button id="mobile-legend-toggle" type="button">Key &amp; Scenario</button>
    </div>
    <h2>Interactive Blast Furnace Process Explorer</h2>
    <div id="hud-subtitle">Drag: orbit · Right-drag: pan · Scroll: zoom · Click zones or chips</div>
    <div id="quick-comp-strip"></div>
  </div>

  <div id="legend-box">
    <div class="legend-title">Material &amp; Process Key</div>
    <div class="legend-grid">
      <div class="leg-item"><span class="swatch" style="background:#8a99a8"></span>Steel Shell</div>
      <div class="leg-item"><span class="swatch" style="background:#b0683c"></span>Refractory</div>
      <div class="leg-item"><span class="swatch" style="background:#d6984b"></span>Cu Staves/Tuyeres</div>
      <div class="leg-item"><span class="swatch" style="background:#ff6b1a"></span>Hot Metal / Raceway</div>
      <div class="leg-item"><span class="swatch" style="background:#eab308"></span>Molten Slag</div>
      <div class="leg-item"><span class="swatch" style="background:#38bdf8"></span>Reducing Gas</div>
    </div>
    <div id="scenario-sync" class="scenario-sync"></div>
  </div>

  <aside id="explorer-panel">
    <div class="panel-top">
      <span>Component Explorer</span>
      <button id="toggle-explorer-btn" class="mini-btn" title="Collapse/Expand">▾</button>
    </div>
    <div id="explorer-scroll">
      <div>
        <div id="comp-zone" class="comp-zone-badge">12 SELECTABLE ZONES</div>
        <div id="comp-title">Blast Furnace Overview</div>
        <div id="comp-summary">
          Click any structural zone or peripheral unit on the 3D furnace to inspect its metallurgy, typical operating window, and physical simplifications.
        </div>
      </div>

      <div class="exp-block">
        <div class="exp-label">Primary Engineering Function</div>
        <div id="comp-function" class="exp-text">Counter-current high-temperature shaft reactor reducing iron oxides into molten hot metal.</div>
      </div>

      <div class="exp-block">
        <div class="exp-label">Key Physical Features</div>
        <div id="comp-features" class="exp-text">Steel shell, refractory lining, copper cooling staves, bell-less top chute, bustle pipe, tuyeres, and cast house runners.</div>
      </div>

      <div class="exp-block">
        <div class="exp-label">Metallurgical Phenomena</div>
        <div id="comp-phenomena" class="exp-text">Gas-solid heat transfer, stepwise indirect reduction (Fe₂O₃ → Fe₃O₄ → FeO → Fe), Boudouard gasification, softening/melting, and slag-metal separation.</div>
      </div>

      <div class="exp-block">
        <div class="exp-label">Indicative Temperature Range</div>
        <div id="comp-temp" class="exp-text">~100 °C (top gas) up to ~2,000 °C (raceway flame), indicative only; depends on burden &amp; blast practice.</div>
      </div>

      <div class="exp-block">
        <div class="exp-label">Representative Reactions</div>
        <div id="comp-reactions" class="exp-text mono">3Fe₂O₃ + CO → 2Fe₃O₄ + CO₂ · C + CO₂ → 2CO</div>
      </div>

      <div class="exp-block">
        <div class="exp-label">Operational Significance</div>
        <div id="comp-significance" class="exp-text">Stable burden permeability, cohesive zone geometry, and hearth thermal state govern hot metal quality and coke consumption.</div>
      </div>

      <div id="comp-limitation" class="exp-warn">
        Conceptual 3D visualization. Temperature ranges and particle streams are indicative/illustrative unless explicitly linked to the NIST-JANAF Reaction Workbench.
      </div>

      <div class="exp-actions">
        <button id="focus-comp-btn" class="btn-action primary">Focus Camera</button>
        <button id="clear-comp-btn" class="btn-action">Clear Selection</button>
      </div>
    </div>
  </aside>

  <div id="bottom-dock">
    <div class="dock-group" id="mode-buttons">
      <button class="dock-btn active" data-mode="structural">1. Structural</button>
      <button class="dock-btn" data-mode="cutaway">2. Cutaway Detail</button>
      <button class="dock-btn" data-mode="burden">3. Burden Flow</button>
      <button class="dock-btn" data-mode="gas">4. Gas &amp; Blast</button>
      <button class="dock-btn" data-mode="thermal">5. Thermal Map</button>
      <button class="dock-btn" data-mode="reduction">6. Reduction Zones</button>
      <button class="dock-btn" data-mode="tapping">7. Tapping</button>
    </div>

    <div class="dock-divider"></div>

    <div class="dock-group">
      <button id="cutaway-toggle-btn" class="dock-btn blue-active">Cutaway: ON</button>
      <button id="play-toggle-btn" class="dock-btn blue-active">❚❚ Pause</button>
      <button id="speed-btn" class="dock-btn mono">1.0×</button>
      <button id="rotate-toggle-btn" class="dock-btn">Auto-Spin: OFF</button>
    </div>

    <div class="dock-divider"></div>

    <div class="dock-group">
      <button class="dock-btn view-btn" data-view="iso">Iso</button>
      <button class="dock-btn view-btn" data-view="front">Front</button>
      <button class="dock-btn view-btn" data-view="side">Side</button>
      <button class="dock-btn view-btn" data-view="top">Top</button>
      <button id="reset-cam-btn" class="dock-btn">Reset</button>
    </div>
  </div>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.180.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.180.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const SCENARIO_CTX = __SCENARIO_CONTEXT_JSON__;

// Render scenario telemetry note in bottom-left
const syncEl = document.getElementById("scenario-sync");
if (SCENARIO_CTX && SCENARIO_CTX.blast_temperature_c !== undefined) {
  syncEl.innerHTML =
    `<strong>Synced Scenario (User / Calculated):</strong><br>` +
    `Blast: <span class="mono">${SCENARIO_CTX.blast_temperature_c.toFixed(0)} °C</span> · ` +
    `P_top: <span class="mono">${SCENARIO_CTX.top_pressure_bar_abs.toFixed(1)} bar</span><br>` +
    `Zone T: <span class="mono">${SCENARIO_CTX.zone_temperature_k.toFixed(0)} K</span> · ` +
    `CO/(CO+CO₂): <span class="mono">${(SCENARIO_CTX.gas_co_fraction_of_co_co2 * 100).toFixed(0)}%</span><br>` +
    `Wüstite ΔrG: <span class="mono" style="color:${SCENARIO_CTX.wustite_dg < 0 ? '#34d399' : '#fca5a5'}">${SCENARIO_CTX.wustite_dg.toFixed(1)} kJ/mol</span>`;
} else {
  syncEl.textContent = "Illustrative 3D explorer. Adjust operating scenarios in the Operating Scenario tab.";
}

// ==================================================
// COMPONENT KNOWLEDGE BASE (12 INDUSTRIAL COMPONENTS)
// ==================================================
const COMPONENTS = {
  throat: {
    chip: "Throat",
    name: "Furnace Throat",
    zone: "TOP ZONE · y = 9.45–10.45 m (scaled)",
    summary: "Uppermost cylindrical neck receiving descending burden and directing top gas toward the uptakes.",
    func: "Maintains uniform top burden geometry and protects the upper shell from abrasive charge impact.",
    features: "Cylindrical steel armor plates (throat wear plates) lined against impact from charged sinter, pellets, and coke.",
    phenomena: "Rapid preheating of cold wet charge, moisture evaporation, and initial gas exit distribution.",
    temp: "~100–350 °C (indicative top-gas regime; varies with burden moisture & blast practice).",
    reactions: "Primarily drying and preheating; negligible iron-oxide reduction.",
    significance: "Throat burden profile controls central vs. wall gas permeability throughout the entire stack.",
    limitation: "Wear armor geometry and burden surface profile are represented schematically.",
    focus: [0, 9.9, 0],
    camOffset: [6.8, 2.8, 7.6]
  },
  charging: {
    chip: "Charging",
    name: "Bell-Less Charging System",
    zone: "MATERIAL DISTRIBUTION · TOP TOWER",
    summary: "Paul Wurth-style rotating chute and dual pressure-lock hoppers feeding iron burden, coke, and fluxes without gas loss.",
    func: "Distributes alternating layers of iron-bearing burden and metallurgical coke across controlled radial rings.",
    features: "Twin sealable lock hoppers, central vertical feed pipe, gearbox housing, and tilting rotating distribution chute.",
    phenomena: "Radial ore-to-coke ratio control; suppresses channeling and wall heat loss.",
    temp: "~80–250 °C (indicative; isolated by pressure-equalization lock valves).",
    reactions: "Mechanical charging only; no primary metallurgical reactions.",
    significance: "Precise radial burden distribution is one of the primary operator levers for fuel efficiency and campaign life.",
    limitation: "Lock valve sequencing and rotating chute kinematics are shown illustratively.",
    focus: [0, 11.7, 0],
    camOffset: [7.5, 2.5, 8.2]
  },
  uptake_downcomer: {
    chip: "Uptakes",
    name: "Gas Uptakes & Downcomer",
    zone: "TOP-GAS EXHAUST SYSTEM",
    summary: "Four vertical gas uptakes converging through a bleeder manifold into an inclined downcomer leading to primary dust cleaning.",
    func: "Collects CO-rich top gas safely from the furnace top and routes it to the dustcatcher and scrubber.",
    features: "Four symmetrical steel uptake risers, elevated bleeder valve stack, inclined refractory-lined downcomer, and dustcatcher cylinder.",
    phenomena: "Gas pressure drop management and coarse flue-dust gravitational separation.",
    temp: "~110–300 °C (indicative top gas temperature).",
    reactions: "Gas transport only; top gas retains significant CO heating value for hot-blast stoves.",
    significance: "Maintains stable top pressure (typically 1.5–3.0 bar abs in modern units) and enables energy recovery.",
    limitation: "Dustcatcher internals and downstream wet scrubbers are omitted.",
    focus: [-2.4, 10.6, 0],
    camOffset: [9.5, 3.2, 11.5]
  },
  stack: {
    chip: "Stack",
    name: "Furnace Stack (Shaft)",
    zone: "UPPER & MID REDUCTION ZONE",
    summary: "Tall outward-flaring frustum allowing descending solid burden to expand thermally without hanging or scaffolding.",
    func: "Provides residence time for counter-current gas-solid heat exchange and stepwise indirect reduction.",
    features: "Thick riveted/welded steel shell, stepped aluminosilicate refractory lining, and multi-row cooling plates/staves.",
    phenomena: "Burden heating, thermal reserve zone (~900–1,000 °C), and indirect reduction by rising CO/H₂ gas.",
    temp: "~350–1,050 °C (indicative gradient; depends on driving rate & gas utilization).",
    reactions: "3Fe₂O₃ + CO → 2Fe₃O₄ + CO₂;  Fe₃O₄ + CO → 3FeO + CO₂;  FeO + CO → Fe + CO₂",
    significance: "Maximizing indirect reduction in the stack minimizes endothermic carbon solution loss in the lower furnace.",
    limitation: "Real radial/axial temperature isotherms vary with burden layering and are shown only illustratively.",
    focus: [0, 7.3, 0],
    camOffset: [8.8, 1.8, 10.2]
  },
  belly: {
    chip: "Belly",
    name: "Furnace Belly & Mantle",
    zone: "TRANSITION ZONE",
    summary: "Cylindrical widest section joining the diverging stack and converging bosh, supported externally by the mantle ring.",
    func: "Supports upper stack weight on structural columns and bridges solid-state reduction to high-temperature softening.",
    features: "Maximum furnace barrel diameter, heavy external mantle ring girder, and high-density stave cooling.",
    phenomena: "Transition from porous granular burden toward incipient softening; active wüstite reduction and Boudouard onset.",
    temp: "~1,000–1,300 °C (indicative transition band; exact cohesive zone height shifts with operation).",
    reactions: "FeO(cr) + CO(g) → Fe(s) + CO₂(g);  C(s) + CO₂(g) → 2CO(g)",
    significance: "Avoids rigid single-line reaction boundaries while stabilizing burden descent velocity.",
    limitation: "Cohesive zone position is dynamic in real furnaces and shown conceptually.",
    focus: [0, 4.85, 0],
    camOffset: [8.5, 1.5, 9.8]
  },
  bosh: {
    chip: "Bosh",
    name: "Furnace Bosh",
    zone: "SOFTENING, MELTING & DRIPPING ZONE",
    summary: "Inward-tapering lower frustum accommodating the sharp volume contraction as iron-bearing burden softens and melts.",
    func: "Channels molten iron droplets and primary slag downward through a permeable coke bed (coke grid).",
    features: "High-conductivity copper cooling staves, carbon/SiC refractory lining, and steeply tapered shell.",
    phenomena: "Softening & melting of reduced iron + gangue, direct reduction of residual FeO, and slag-metal trickling over coke.",
    temp: "~1,300–1,650 °C+ (indicative; refractory wall faces intense heat flux).",
    reactions: "FeO + C → Fe + CO;  C + CO₂ → 2CO (strongly endothermic)",
    significance: "The coke slits and dripping zone govern pressure drop and flood limits in the lower furnace.",
    limitation: "Liquid holdup and cohesive root profile are simplified visual representations.",
    focus: [0, 3.1, 0],
    camOffset: [8.0, 1.5, 9.2]
  },
  bustle_tuyeres: {
    chip: "Tuyeres",
    name: "Hot Blast Bustle Pipe & Tuyeres",
    zone: "HOT BLAST INJECTION SYSTEM",
    summary: "Refractory-lined circular bustle manifold feeding preheated pressurized air through 12 water-cooled copper tuyeres.",
    func: "Distributes hot blast uniformly around the furnace circumference into the lower bosh.",
    features: "Insulated ring main (bustle pipe), refractory-lined goosenecks/blowpipes, and high-conductivity copper tuyere nozzles.",
    phenomena: "High-velocity gas injection (~180–250 m/s in real tuyeres) creating mechanical jet penetration.",
    temp: "Hot blast typically ~950–1,250 °C (indicative; user-configurable in Operating Scenario).",
    reactions: "Delivers O₂ (+ optional enrichment/PCI) to drive raceway combustion.",
    significance: "Blast temperature and oxygen enrichment directly determine raceway flame temperature and coke rate.",
    limitation: "Individual tuyere pulverized-coal lances and cooling water piping are omitted for visual clarity.",
    focus: [0, 1.9, 0],
    camOffset: [7.6, 2.2, 8.8]
  },
  raceway: {
    chip: "Raceway",
    name: "Raceway Combustion Cavities",
    zone: "HIGH-TEMPERATURE GASIFICATION CORE",
    summary: "Turbulent void cavities blasted open inside the coke bed directly ahead of each tuyere tip.",
    func: "Generates process heat and nearly all ascending CO reducing gas via coke combustion + instantaneous CO₂ gasification.",
    features: "Fluidized swirling coke particles inside luminous high-radiation gas pockets ahead of tuyere noses.",
    phenomena: "Coke + O₂ → CO₂ (exothermic) immediately followed by CO₂ + C → 2CO (endothermic), setting flame temperature.",
    temp: "Adiabatic flame temperature typically ~1,950–2,250 °C (indicative; depends on blast T, O₂, moisture, PCI).",
    reactions: "C(ref) + O₂ → CO₂;  2C(ref) + O₂ → 2CO",
    significance: "The sole primary thermal and reducing-gas engine of the blast furnace.",
    limitation: "Raceway shape is shown schematically; actual void geometry depends on jet momentum and coke strength (CSR).",
    focus: [0, 1.55, 0],
    camOffset: [6.2, 1.8, 7.2]
  },
  hearth: {
    chip: "Hearth",
    name: "Furnace Hearth",
    zone: "LIQUID COLLECTION & SEPARATION",
    summary: "Heavy carbon-lined lower crucible holding the deadman coke column bathed in stratified molten hot metal and slag.",
    func: "Collects liquid pig iron and molten slag, allowing immiscible density separation and final carbon/silicon partitioning.",
    features: "Thick carbon/graphite hearth blocks, submerged deadman coke zone, dense lower hot metal pool (~7.0 g/cm³), and floating slag layer (~2.6 g/cm³).",
    phenomena: "Carbon dissolution into liquid iron (~4.2–4.7 wt% C), desulfurization across slag-metal interface, thermal buffering.",
    temp: "Hot metal typically ~1,450–1,530 °C (indicative tapping window).",
    reactions: "Fe(l) + C(coke) → [C]_Fe;  slag-metal refining reactions.",
    significance: "Hearth drainage and refractory thermal monitoring dictate furnace campaign safety and hot metal chemistry.",
    limitation: "Deadman floating vs. sitting behavior and internal convective currents are simplified.",
    focus: [0, 0.7, 0],
    camOffset: [6.8, 2.0, 7.6]
  },
  tapping: {
    chip: "Taphole",
    name: "Hot Metal Tapping Hole & Cast House",
    zone: "HOT METAL DISCHARGE",
    summary: "Mudgun-plugged taphole and refractory-lined iron runner on the cast house deck routing liquid pig iron to torpedo ladles.",
    func: "Safely drains accumulated hot metal from the hearth under furnace top pressure.",
    features: "Angled taphole drill entry, cast house floor deck, main iron skimmer trough, and hot-metal runner.",
    phenomena: "Controlled tapping drainage rate balanced against hearth production rate.",
    temp: "~1,450–1,520 °C molten pig iron (indicative).",
    reactions: "Liquid phase transport; exposed iron surface oxidizes slightly in air.",
    significance: "Timely, dry hearth tapping prevents liquid levels from flooding the tuyeres.",
    limitation: "Mudgun, taphole drill carriage, and fume extraction hoods are omitted.",
    focus: [2.8, 0.65, 1.2],
    camOffset: [5.5, 2.8, 6.2]
  },
  slag_notch: {
    chip: "Slag Notch",
    name: "Slag Notch & Runner",
    zone: "SLAG DISCHARGE",
    summary: "Water-cooled copper slag monkey and refractory runner discharging lower-density molten silicate/aluminate slag.",
    func: "Removes gangue-flux slag separately (or via skimmer) for granulation or slag pit disposal.",
    features: "Elevated copper slag notch assembly above taphole horizon and dedicated angled slag runner.",
    phenomena: "Density separation of CaO–SiO₂–Al₂O₃–MgO molten slag above iron bath.",
    temp: "~1,480–1,580 °C molten slag (indicative).",
    reactions: "CaO + SiO₂ → calcium silicate slag (note: CaSiO₃ is absent from NIST-JANAF SRD 13).",
    significance: "Slag basicity (CaO/SiO₂) and fluidity control sulfur removal and hearth drainage.",
    limitation: "Multi-component slag chemistry and granulation sprays are omitted.",
    focus: [-2.1, 0.95, 2.3],
    camOffset: [-5.4, 2.6, 5.8]
  },
  shell_lining: {
    chip: "Shell/Lining",
    name: "Structural Steel Shell & Refractory Lining",
    zone: "CONTAINMENT & THERMAL BARRIER",
    summary: "Multi-layer pressure vessel combining gas-tight welded steel plate, cooling staves, and zoned high-alumina/SiC/carbon refractories.",
    func: "Contains internal gas pressure (up to ~3–4 bar abs), resists chemical attack, and manages conductive heat loss.",
    features: "Outer structural steel shell, stiffening band rings, intermediate copper cooling zone, and thick inner refractory brick profile.",
    phenomena: "Steady-state radial conduction coupled with skull formation (frozen slag protective layer) on cooled walls.",
    temp: "Inner hot face 300–1,550 °C (zone-dependent); outer shell ~40–120 °C (indicative).",
    reactions: "Alkali attack, carbon deposition, and oxidation wear mechanisms on refractories over campaign life.",
    significance: "Lining integrity determines furnace campaign duration (often 10–20 years).",
    limitation: "Exact brick joint expansion and thermo-mechanical stress profiles are not computed here.",
    focus: [0, 5.2, 0],
    camOffset: [11.5, 3.0, 12.5]
  }
};

const COMP_KEYS = Object.keys(COMPONENTS);

// ==================================================
// SCENE, CAMERA, RENDERER & STUDIO LIGHTING
// ==================================================
const container = document.getElementById("studio-root");
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x080d16);
scene.fog = new THREE.FogExp2(0x080d16, 0.017);

function computeStudioFov(aspect) {
  return aspect < 0.95 ? Math.min(54, 38 / Math.max(0.66, aspect)) : 38;
}

const initAspect = (container.clientWidth || 1) / (container.clientHeight || 1);
const camera = new THREE.PerspectiveCamera(
  computeStudioFov(initAspect),
  initAspect,
  0.1,
  120
);
const DEFAULT_CAM_POS = new THREE.Vector3(14.8, 9.6, 16.4);
const DEFAULT_TARGET = new THREE.Vector3(0, 5.3, 0);
camera.position.copy(DEFAULT_CAM_POS);

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
container.appendChild(renderer.domElement);

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
scene.environmentIntensity = 0.45;
pmrem.dispose();

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.target.copy(DEFAULT_TARGET);
controls.minDistance = 6.5;
controls.maxDistance = 36;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = false;
controls.autoRotateSpeed = 0.55;

// Lighting
scene.add(new THREE.HemisphereLight(0xbcd3ec, 0x221a14, 1.05));

const keyLight = new THREE.DirectionalLight(0xffe6cc, 2.25);
keyLight.position.set(12, 18, 14);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(1536, 1536);
keyLight.shadow.camera.near = 2;
keyLight.shadow.camera.far = 48;
keyLight.shadow.camera.left = -12;
keyLight.shadow.camera.right = 12;
keyLight.shadow.camera.top = 16;
keyLight.shadow.camera.bottom = -4;
keyLight.shadow.bias = -0.0005;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x6aa6e8, 0.95);
rimLight.position.set(-14, 11, -11);
scene.add(rimLight);

const hearthGlowLight = new THREE.PointLight(0xff6b1a, 2.6, 11, 1.7);
hearthGlowLight.position.set(0, 1.35, 0.35);
scene.add(hearthGlowLight);

// ==================================================
// SHARED PBR MATERIALS
// ==================================================
const mats = {
  shell: new THREE.MeshStandardMaterial({
    color: 0x677788,
    metalness: 0.82,
    roughness: 0.38,
    side: THREE.DoubleSide
  }),
  darkSteel: new THREE.MeshStandardMaterial({
    color: 0x26313d,
    metalness: 0.78,
    roughness: 0.48
  }),
  structural: new THREE.MeshStandardMaterial({
    color: 0x3b4859,
    metalness: 0.75,
    roughness: 0.44
  }),
  refractory: new THREE.MeshStandardMaterial({
    color: 0xa45e38,
    metalness: 0.14,
    roughness: 0.88,
    side: THREE.DoubleSide
  }),
  cutCap: new THREE.MeshStandardMaterial({
    color: 0xc27749,
    metalness: 0.25,
    roughness: 0.75,
    side: THREE.DoubleSide
  }),
  copper: new THREE.MeshStandardMaterial({
    color: 0xc98245,
    metalness: 0.86,
    roughness: 0.28
  }),
  insulationPipe: new THREE.MeshStandardMaterial({
    color: 0x5c6875,
    metalness: 0.45,
    roughness: 0.65
  }),
  safetyAmber: new THREE.MeshStandardMaterial({
    color: 0xd98a1f,
    metalness: 0.25,
    roughness: 0.5
  }),
  hotMetal: new THREE.MeshStandardMaterial({
    color: 0xff621a,
    emissive: 0xe84305,
    emissiveIntensity: 1.45,
    roughness: 0.28
  }),
  slag: new THREE.MeshStandardMaterial({
    color: 0xf0be5c,
    emissive: 0xa6540d,
    emissiveIntensity: 0.72,
    roughness: 0.38
  }),
  racewayGlow: new THREE.MeshStandardMaterial({
    color: 0xffc864,
    emissive: 0xff8011,
    emissiveIntensity: 2.1,
    roughness: 0.2,
    transparent: true,
    opacity: 0.88
  }),
  concrete: new THREE.MeshStandardMaterial({
    color: 0x2b3440,
    metalness: 0.12,
    roughness: 0.9
  })
};

// ==================================================
// FURNACE PROFILE & SOLID CUTAWAY BUILDER
// ==================================================
const furnaceGroup = new THREE.Group();
scene.add(furnaceGroup);

// Detailed realistic blast furnace profile [outerRadius, y]
const outerProfile = [
  [1.92, 0.00], // Hearth base
  [1.96, 1.45], // Hearth top / tuyere horizon
  [2.16, 2.25], // Bosh bottom
  [2.88, 4.25], // Bosh top / mantle
  [2.88, 5.45], // Belly top
  [2.44, 7.15], // Lower/mid stack
  [1.92, 8.85], // Upper stack
  [1.68, 9.45], // Throat base
  [1.68, 10.45] // Throat top
];

const wallThickness = 0.28;
const innerProfile = outerProfile.map(([r, y]) => [Math.max(r - wallThickness, 0.45), y]);

// Cutaway angles: leaves ~80° open facing front-right camera (+X/+Z)
const CUT_START = 0.75;
const CUT_LEN = Math.PI * 1.54;
let cutawayEnabled = true;

let shellMesh = null;
let liningMesh = null;
let cutCapL = null;
let cutCapR = null;

function createCrossSectionCapGeometry() {
  const shape = new THREE.Shape();
  shape.moveTo(innerProfile[0][0], innerProfile[0][1]);
  for (let i = 0; i < outerProfile.length; i++) {
    shape.lineTo(outerProfile[i][0], outerProfile[i][1]);
  }
  for (let i = innerProfile.length - 1; i >= 0; i--) {
    shape.lineTo(innerProfile[i][0], innerProfile[i][1]);
  }
  shape.closePath();
  return new THREE.ShapeGeometry(shape);
}

function rebuildShellAndLining() {
  [shellMesh, liningMesh, cutCapL, cutCapR].forEach((m) => {
    if (m) {
      furnaceGroup.remove(m);
      m.geometry.dispose();
    }
  });

  const theta = cutawayEnabled ? CUT_LEN : Math.PI * 2;
  const start = cutawayEnabled ? CUT_START : 0;

  const shellGeo = new THREE.LatheGeometry(
    outerProfile.map(([r, y]) => new THREE.Vector2(r, y)),
    84,
    start,
    theta
  );
  shellMesh = new THREE.Mesh(shellGeo, mats.shell);
  shellMesh.castShadow = true;
  shellMesh.receiveShadow = true;
  furnaceGroup.add(shellMesh);

  const liningGeo = new THREE.LatheGeometry(
    innerProfile.map(([r, y]) => new THREE.Vector2(r, y)),
    84,
    start,
    theta
  );
  liningMesh = new THREE.Mesh(liningGeo, mats.refractory);
  liningMesh.castShadow = true;
  liningMesh.receiveShadow = true;
  furnaceGroup.add(liningMesh);

  if (cutawayEnabled) {
    const capGeoL = createCrossSectionCapGeometry();
    const capGeoR = capGeoL.clone();
    // LatheGeometry starts at phi=start: x = r*sin(phi), z = r*cos(phi)
    // ShapeGeometry lies in XY plane (r along +X); rotateY(-phi + PI/2) aligns +X with (sin(phi), 0, cos(phi))
    cutCapL = new THREE.Mesh(capGeoL, mats.cutCap);
    cutCapL.rotation.y = start - Math.PI / 2;
    cutCapR = new THREE.Mesh(capGeoR, mats.cutCap);
    cutCapR.rotation.y = start + theta - Math.PI / 2;
    furnaceGroup.add(cutCapL, cutCapR);
  }
}

rebuildShellAndLining();

// ==================================================
// EXTERNAL INDUSTRIAL INFRASTRUCTURE & PERIPHERALS
// ==================================================
// Concrete foundation & cast house floor
const foundation = new THREE.Mesh(new THREE.CylinderGeometry(5.6, 5.9, 0.35, 64), mats.concrete);
foundation.position.y = -0.18;
foundation.receiveShadow = true;
scene.add(foundation);

const grid = new THREE.GridHelper(28, 28, 0x3b4d63, 0x1b2636);
grid.position.y = -0.01;
scene.add(grid);

// 6 Structural Support Columns + Mantle Ring + Service Platforms
const mantleRing = new THREE.Mesh(new THREE.TorusGeometry(3.15, 0.16, 12, 72), mats.structural);
mantleRing.rotation.x = Math.PI / 2;
mantleRing.position.y = 4.25;
mantleRing.castShadow = true;
furnaceGroup.add(mantleRing);

for (let i = 0; i < 6; i++) {
  const ang = (i / 6) * Math.PI * 2 + 0.55;
  const col = new THREE.Mesh(new THREE.BoxGeometry(0.26, 4.3, 0.26), mats.structural);
  col.position.set(Math.cos(ang) * 3.32, 2.15, Math.sin(ang) * 3.32);
  col.castShadow = true;
  furnaceGroup.add(col);
}

// Stiffening / Copper Stave Band Rings
[
  [1.98, 0.55, 0.08, mats.darkSteel],
  [2.05, 1.35, 0.08, mats.darkSteel],
  [2.48, 2.95, 0.09, mats.copper],
  [2.78, 3.85, 0.09, mats.copper],
  [2.92, 5.45, 0.09, mats.darkSteel],
  [2.48, 7.15, 0.08, mats.darkSteel],
  [1.96, 8.85, 0.08, mats.darkSteel],
  [1.74, 10.35, 0.09, mats.darkSteel]
].forEach(([r, y, tr, m]) => {
  const ring = new THREE.Mesh(new THREE.TorusGeometry(r, tr, 10, 72), m);
  ring.rotation.x = Math.PI / 2;
  ring.position.y = y;
  ring.castShadow = true;
  furnaceGroup.add(ring);
});

// Service catwalk platforms + safety railings at belly (y=4.38) and top (y=10.55)
function addPlatformRing(innerR, outerR, y) {
  const ringGeo = new THREE.RingGeometry(innerR, outerR, 48);
  const deck = new THREE.Mesh(ringGeo, mats.darkSteel);
  deck.rotation.x = -Math.PI / 2;
  deck.position.y = y;
  furnaceGroup.add(deck);

  const rail = new THREE.Mesh(new THREE.TorusGeometry(outerR - 0.04, 0.025, 8, 64), mats.safetyAmber);
  rail.rotation.x = Math.PI / 2;
  rail.position.y = y + 0.42;
  furnaceGroup.add(rail);
}
addPlatformRing(2.9, 3.65, 4.38);
addPlatformRing(1.7, 2.45, 10.55);

// Top Bell-Less Charging Tower, Dual Lock Hoppers & Rotating Chute
const chargingGroup = new THREE.Group();
const topDeck = new THREE.Mesh(new THREE.CylinderGeometry(1.55, 1.7, 0.25, 40), mats.darkSteel);
topDeck.position.y = 10.58;
chargingGroup.add(topDeck);

// Chute Gearbox Collar
const gearbox = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.92, 0.72, 24), mats.structural);
gearbox.position.y = 11.05;
gearbox.castShadow = true;
chargingGroup.add(gearbox);

// Central vertical feed spout
const feedSpout = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.34, 1.4, 20), mats.shell);
feedSpout.position.y = 11.95;
chargingGroup.add(feedSpout);

// Dual Lock Hoppers
[-0.75, 0.75].forEach((hx) => {
  const hopper = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.22, 1.25, 20), mats.structural);
  hopper.position.set(hx, 12.75, 0);
  hopper.castShadow = true;
  chargingGroup.add(hopper);
});

// Top Tower Frame
const towerBridge = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.18, 1.2), mats.darkSteel);
towerBridge.position.set(0, 13.55, 0);
chargingGroup.add(towerBridge);

// Rotating Paul Wurth Distribution Chute inside Throat
const rotatingChutePivot = new THREE.Group();
rotatingChutePivot.position.set(0, 10.42, 0);
const chuteBody = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.95, 0.24), mats.copper);
chuteBody.position.set(0.32, -0.45, 0);
chuteBody.rotation.z = 0.55;
rotatingChutePivot.add(chuteBody);
chargingGroup.add(rotatingChutePivot);
furnaceGroup.add(chargingGroup);

// Gas Uptakes, Bleeder Manifold, Downcomer & Dustcatcher
const uptakeGroup = new THREE.Group();
const uptakeAngles = [0.6, 2.2, 3.8, 5.4];
uptakeAngles.forEach((ang) => {
  const riser = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 2.4, 16), mats.shell);
  riser.position.set(Math.cos(ang) * 1.18, 11.75, Math.sin(ang) * 1.18);
  riser.castShadow = true;
  uptakeGroup.add(riser);
});

const manifold = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 1.2, 20), mats.darkSteel);
manifold.position.set(-0.6, 13.25, 0);
uptakeGroup.add(manifold);

const bleeder = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 1.5, 14), mats.shell);
bleeder.position.set(-0.6, 14.35, 0);
uptakeGroup.add(bleeder);

// Inclined Downcomer leading to left Dustcatcher
const downcomerCurve = new THREE.LineCurve3(
  new THREE.Vector3(-0.8, 13.1, 0),
  new THREE.Vector3(-4.6, 4.9, 0)
);
const downcomerGeo = new THREE.TubeGeometry(downcomerCurve, 12, 0.34, 16, false);
const downcomer = new THREE.Mesh(downcomerGeo, mats.insulationPipe);
downcomer.castShadow = true;
uptakeGroup.add(downcomer);

// Cyclone Dustcatcher vessel on left
const dustcatcher = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 3.6, 24), mats.structural);
dustcatcher.position.set(-4.65, 3.1, 0);
dustcatcher.castShadow = true;
const dustCone = new THREE.Mesh(new THREE.ConeGeometry(0.95, 1.2, 24), mats.darkSteel);
dustCone.rotation.x = Math.PI;
dustCone.position.set(-4.65, 0.7, 0);
uptakeGroup.add(dustcatcher, dustCone);
furnaceGroup.add(uptakeGroup);

// Hot Blast Bustle Pipe & 12 Tuyere Assemblies + Glowing Raceways
const bustleGroup = new THREE.Group();
const bustlePipe = new THREE.Mesh(new THREE.TorusGeometry(3.25, 0.32, 18, 72), mats.insulationPipe);
bustlePipe.rotation.x = Math.PI / 2;
bustlePipe.position.y = 2.35;
bustlePipe.castShadow = true;
bustleGroup.add(bustlePipe);

// Hot blast feed stub entering bustle from rear-left (stove direction)
const hotMain = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 2.8, 16), mats.insulationPipe);
hotMain.rotation.z = Math.PI / 2;
hotMain.position.set(-4.5, 2.35, -0.6);
bustleGroup.add(hotMain);

const racewayGroup = new THREE.Group();
const tuyereCount = 12;
for (let i = 0; i < tuyereCount; i++) {
  const ang = (i / tuyereCount) * Math.PI * 2;
  const radial = new THREE.Vector3(Math.cos(ang), 0, Math.sin(ang));

  // Gooseneck drop pipe from bustle down to tuyere horizon
  const dropPipe = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.85, 12), mats.darkSteel);
  dropPipe.position.set(radial.x * 2.95, 1.95, radial.z * 2.95);
  dropPipe.rotation.z = -Math.cos(ang) * 0.35;
  dropPipe.rotation.x = Math.sin(ang) * 0.35;
  bustleGroup.add(dropPipe);

  // Copper tuyere stock & nozzle penetrating wall
  const tuyerePipe = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.14, 0.95, 16), mats.copper);
  tuyerePipe.position.set(radial.x * 2.15, 1.55, radial.z * 2.15);
  tuyerePipe.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), radial);
  tuyerePipe.castShadow = true;
  bustleGroup.add(tuyerePipe);

  // Raceway luminous pocket right inside the tuyere tip
  const racewayPocket = new THREE.Mesh(new THREE.SphereGeometry(0.24, 12, 12), mats.racewayGlow);
  racewayPocket.scale.set(1.35, 0.85, 0.85);
  racewayPocket.position.set(radial.x * 1.42, 1.55, radial.z * 1.42);
  racewayPocket.lookAt(0, 1.55, 0);
  racewayGroup.add(racewayPocket);
}
furnaceGroup.add(bustleGroup);
furnaceGroup.add(racewayGroup);

// Hearth Liquid Pools (Hot Metal + Slag) & Deadman Core Cue
const metalPool = new THREE.Mesh(new THREE.CylinderGeometry(1.56, 1.52, 0.46, 48), mats.hotMetal);
metalPool.position.y = 0.35;
furnaceGroup.add(metalPool);

const slagPool = new THREE.Mesh(new THREE.CylinderGeometry(1.58, 1.56, 0.24, 48), mats.slag);
slagPool.position.y = 0.72;
furnaceGroup.add(slagPool);

// Cast House Deck & Iron/Slag Runners
const tapAngle = 0.42;
const slagAngle = 2.25;

const castDeck = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.22, 1.35), mats.concrete);
castDeck.position.set(Math.cos(tapAngle) * 3.1, 0.12, Math.sin(tapAngle) * 3.1);
castDeck.rotation.y = -tapAngle;
castDeck.receiveShadow = true;
furnaceGroup.add(castDeck);

function buildRunner(angle, y, length, width, liquidMat) {
  const grp = new THREE.Group();
  grp.position.set(Math.cos(angle) * (1.82 + length / 2), y, Math.sin(angle) * (1.82 + length / 2));
  grp.rotation.y = -angle;

  const trough = new THREE.Mesh(new THREE.BoxGeometry(length, 0.24, width + 0.18), mats.refractory);
  trough.castShadow = true;
  grp.add(trough);

  const stream = new THREE.Mesh(new THREE.BoxGeometry(length * 0.96, 0.10, width * 0.68), liquidMat);
  stream.position.y = 0.10;
  grp.add(stream);
  return { grp, stream };
}

const ironRunner = buildRunner(tapAngle, 0.45, 2.5, 0.28, mats.hotMetal);
const slagRunner = buildRunner(slagAngle, 0.85, 2.1, 0.22, mats.slag);
furnaceGroup.add(ironRunner.grp, slagRunner.grp);

// ==================================================
// MODE VISUALIZATION OVERLAYS (ILLUSTRATIVE)
// ==================================================
const modeGroup = new THREE.Group();
scene.add(modeGroup);

// Thermal Gradient Bands (Mode: thermal) - indicative bands only
const thermalGroup = new THREE.Group();
thermalGroup.visible = false;
const thermalZones = [
  { y0: 9.45, y1: 10.45, r0: 1.42, r1: 1.42, color: 0x38bdf8 }, // Top 100-350C
  { y0: 5.50, y1: 9.40, r0: 2.56, r1: 1.44, color: 0x22d3ee },  // Stack 350-1000C
  { y0: 4.25, y1: 5.45, r0: 2.60, r1: 2.56, color: 0xf59e0b },  // Belly 1000-1300C
  { y0: 2.20, y1: 4.20, r0: 1.88, r1: 2.56, color: 0xf97316 },  // Bosh 1300-1650C
  { y0: 0.15, y1: 2.15, r0: 1.60, r1: 1.84, color: 0xff3b00 }   // Hearth/Raceway 1450-2000C+
];
thermalZones.forEach((z) => {
  const geo = new THREE.CylinderGeometry(z.r1, z.r0, z.y1 - z.y0, 48, 1, true);
  const mat = new THREE.MeshBasicMaterial({
    color: z.color,
    transparent: true,
    opacity: 0.28,
    side: THREE.DoubleSide,
    depthWrite: false
  });
  const m = new THREE.Mesh(geo, mat);
  m.position.y = (z.y0 + z.y1) / 2;
  thermalGroup.add(m);
});
modeGroup.add(thermalGroup);

// Reduction Zone Rings (Mode: reduction)
const reductionGroup = new THREE.Group();
reductionGroup.visible = false;
[
  { y: 8.4, r: 1.65, color: 0xef4444 }, // Hematite -> Magnetite
  { y: 6.6, r: 2.18, color: 0xf97316 }, // Magnetite -> Wustite
  { y: 4.8, r: 2.48, color: 0xfbbf24 }, // Wustite -> Fe
  { y: 2.9, r: 2.02, color: 0xa855f7 }  // Boudouard / Direct Reduction
].forEach((rz) => {
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(rz.r, 0.08, 12, 48),
    new THREE.MeshBasicMaterial({ color: rz.color, transparent: true, opacity: 0.72 })
  );
  ring.rotation.x = Math.PI / 2;
  ring.position.y = rz.y;
  reductionGroup.add(ring);
});
modeGroup.add(reductionGroup);

// Cohesive Softening Zone Cone (visible in cutaway/burden/reduction)
const cohesiveZone = new THREE.Mesh(
  new THREE.ConeGeometry(2.25, 1.35, 36, 1, true),
  new THREE.MeshBasicMaterial({
    color: 0xff7b1a,
    transparent: true,
    opacity: 0.24,
    side: THREE.DoubleSide,
    depthWrite: false
  })
);
cohesiveZone.position.y = 3.65;
cohesiveZone.visible = false;
modeGroup.add(cohesiveZone);

// Burden Particles (Descending alternating Ore/Coke spheres - InstancedMesh for performance)
const BURDEN_COUNT = 180;
const burdenMesh = new THREE.InstancedMesh(
  new THREE.DodecahedronGeometry(0.11, 0),
  new THREE.MeshStandardMaterial({ roughness: 0.8, metalness: 0.2 }),
  BURDEN_COUNT
);
const burdenData = [];
const oreCol = new THREE.Color(0xb84a2d);
const cokeCol = new THREE.Color(0x28303b);
const fluxCol = new THREE.Color(0xcbd5e1);
for (let i = 0; i < BURDEN_COUNT; i++) {
  const yFrac = Math.random();
  const angle = Math.random() * Math.PI * 2;
  const rFrac = 0.2 + Math.random() * 0.72;
  const layer = i % 3;
  burdenMesh.setColorAt(i, layer === 0 ? oreCol : layer === 1 ? cokeCol : fluxCol);
  burdenData.push({ yFrac, angle, rFrac, speed: 0.06 + Math.random() * 0.03 });
}
burdenMesh.instanceColor.needsUpdate = true;
burdenMesh.visible = false;
modeGroup.add(burdenMesh);

// Ascending Gas Particles & Hot Blast Jets (InstancedMesh)
const GAS_COUNT = 140;
const gasMesh = new THREE.InstancedMesh(
  new THREE.SphereGeometry(0.08, 8, 8),
  new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.78 }),
  GAS_COUNT
);
const gasData = [];
for (let i = 0; i < GAS_COUNT; i++) {
  gasData.push({
    yFrac: Math.random(),
    angle: Math.random() * Math.PI * 2,
    rFrac: 0.15 + Math.random() * 0.75,
    speed: 0.22 + Math.random() * 0.14
  });
}
gasMesh.visible = false;
modeGroup.add(gasMesh);

const BLAST_COUNT = 48;
const blastMesh = new THREE.InstancedMesh(
  new THREE.SphereGeometry(0.085, 8, 8),
  new THREE.MeshBasicMaterial({ color: 0xffb020 }),
  BLAST_COUNT
);
const blastData = [];
for (let i = 0; i < BLAST_COUNT; i++) {
  blastData.push({
    tuyereIdx: i % tuyereCount,
    phase: (i / BLAST_COUNT)
  });
}
blastMesh.visible = false;
modeGroup.add(blastMesh);

// ==================================================
// CALIBRATED NON-OVERLAPPING HITBOXES & HIGHLIGHTS
// ==================================================
const hitboxes = [];
const hitboxMat = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false });

function addCylHitbox(id, x, y, z, rTop, rBot, h) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBot, h, 24), hitboxMat);
  m.position.set(x, y, z);
  m.userData.componentId = id;
  furnaceGroup.add(m);
  hitboxes.push(m);
}

// Strict non-overlapping Y intervals for main body zones
addCylHitbox("hearth", 0, 0.72, 0, 1.85, 1.85, 1.32);
addCylHitbox("bosh", 0, 3.22, 0, 2.86, 2.16, 1.98);
addCylHitbox("belly", 0, 4.85, 0, 2.88, 2.88, 1.18);
addCylHitbox("stack", 0, 7.45, 0, 1.72, 2.86, 3.92);
addCylHitbox("throat", 0, 9.95, 0, 1.68, 1.68, 0.96);
addCylHitbox("charging", 0, 12.15, 0, 1.45, 1.45, 2.85);

// Peripheral ring & runner hitboxes outside main wall
const bustleHitbox = new THREE.Mesh(new THREE.TorusGeometry(3.25, 0.45, 12, 48), hitboxMat);
bustleHitbox.rotation.x = Math.PI / 2;
bustleHitbox.position.y = 2.35;
bustleHitbox.userData.componentId = "bustle_tuyeres";
furnaceGroup.add(bustleHitbox);
hitboxes.push(bustleHitbox);

// Raceway ring hitbox just inside tuyere horizon
const racewayHitbox = new THREE.Mesh(new THREE.TorusGeometry(1.42, 0.34, 10, 36), hitboxMat);
racewayHitbox.rotation.x = Math.PI / 2;
racewayHitbox.position.y = 1.55;
racewayHitbox.userData.componentId = "raceway";
furnaceGroup.add(racewayHitbox);
hitboxes.push(racewayHitbox);

// Uptakes & Downcomer hitboxes
addCylHitbox("uptake_downcomer", -4.65, 2.6, 0, 1.08, 1.08, 4.4);
addCylHitbox("uptake_downcomer", -0.6, 13.7, 0, 0.9, 0.9, 2.2);

// Tapping & Slag runner hitboxes extending outside hearth wall
function addBoxHitbox(id, x, y, z, w, h, d, rotY) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), hitboxMat);
  m.position.set(x, y, z);
  m.rotation.y = rotY;
  m.userData.componentId = id;
  furnaceGroup.add(m);
  hitboxes.push(m);
}
addBoxHitbox("tapping", Math.cos(tapAngle) * 3.1, 0.45, Math.sin(tapAngle) * 3.1, 2.6, 0.65, 0.85, -tapAngle);
addBoxHitbox("slag_notch", Math.cos(slagAngle) * 2.9, 0.85, Math.sin(slagAngle) * 2.9, 2.2, 0.65, 0.75, -slagAngle);

// Shell/Lining dedicated collar hitbox along cutaway rim edge
addCylHitbox("shell_lining", 0, 5.2, 0, 3.02, 3.02, 0.32);

// Highlights
const highlights = {};
const hlMat = new THREE.MeshBasicMaterial({
  color: 0xf59e0b,
  transparent: true,
  opacity: 0.36,
  side: THREE.DoubleSide,
  depthWrite: false
});

function addBandHighlight(id, y0, y1, r0, r1) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r1 + 0.06, r0 + 0.06, y1 - y0, 48, 1, true), hlMat.clone());
  m.position.y = (y0 + y1) / 2;
  m.visible = false;
  furnaceGroup.add(m);
  highlights[id] = m;
}
addBandHighlight("throat", 9.45, 10.45, 1.68, 1.68);
addBandHighlight("stack", 5.45, 9.45, 2.88, 1.68);
addBandHighlight("belly", 4.25, 5.45, 2.88, 2.88);
addBandHighlight("bosh", 2.25, 4.25, 2.16, 2.88);
addBandHighlight("hearth", 0.02, 1.45, 1.92, 1.96);

function addRingHighlight(id, x, y, z, r, tr, rx = Math.PI / 2, ry = 0) {
  const m = new THREE.Mesh(new THREE.TorusGeometry(r, tr, 14, 56), hlMat.clone());
  m.position.set(x, y, z);
  m.rotation.x = rx;
  m.rotation.y = ry;
  m.visible = false;
  furnaceGroup.add(m);
  highlights[id] = m;
}
addRingHighlight("charging", 0, 11.4, 0, 1.4, 0.12);
addRingHighlight("bustle_tuyeres", 0, 2.35, 0, 3.28, 0.38);
addRingHighlight("raceway", 0, 1.55, 0, 1.42, 0.28);
addRingHighlight("uptake_downcomer", -4.65, 2.8, 0, 1.05, 0.14);
addRingHighlight("tapping", Math.cos(tapAngle) * 3.0, 0.45, Math.sin(tapAngle) * 3.0, 0.65, 0.10, 0, -tapAngle);
addRingHighlight("slag_notch", Math.cos(slagAngle) * 2.8, 0.85, Math.sin(slagAngle) * 2.8, 0.55, 0.10, 0, -slagAngle);
addBandHighlight("shell_lining", 0.05, 10.4, 2.94, 1.74);

// ==================================================
// SELECTION, UI SYNC, CAMERA PRESETS & MODES
// ==================================================
let selectedId = null;
let currentMode = "structural";
let animPlaying = true;
let animSpeed = 1.0;
const speedCycle = [0.5, 1.0, 2.0];
let speedIdx = 1;

// Build quick component chips
const chipContainer = document.getElementById("quick-comp-strip");
COMP_KEYS.forEach((key) => {
  const btn = document.createElement("button");
  btn.className = "comp-chip";
  btn.textContent = COMPONENTS[key].chip;
  btn.dataset.comp = key;
  btn.addEventListener("click", () => selectComponent(key));
  chipContainer.appendChild(btn);
});

const explorerPanel = document.getElementById("explorer-panel");
const toggleExplorerBtn = document.getElementById("toggle-explorer-btn");
const legendBox = document.getElementById("legend-box");
const mobileLegendToggle = document.getElementById("mobile-legend-toggle");

function setExplorerCollapsed(collapsed) {
  explorerPanel.classList.toggle("collapsed", collapsed);
  if (window.innerWidth <= 768) {
    toggleExplorerBtn.textContent = collapsed ? "Inspect ▴" : "Close ▾";
    if (!collapsed && legendBox && mobileLegendToggle) {
      legendBox.classList.remove("mobile-open");
      mobileLegendToggle.classList.remove("active");
    }
  } else {
    toggleExplorerBtn.textContent = collapsed ? "▸" : "▾";
  }
}

if (window.innerWidth <= 768) {
  setExplorerCollapsed(true);
  const subEl = document.getElementById("hud-subtitle");
  if (subEl) subEl.textContent = "1-finger orbit · 2-finger zoom · Tap zone or chip";
}

if (mobileLegendToggle && legendBox) {
  mobileLegendToggle.addEventListener("click", () => {
    const isOpen = legendBox.classList.toggle("mobile-open");
    mobileLegendToggle.classList.toggle("active", isOpen);
    if (isOpen && window.innerWidth <= 768) {
      setExplorerCollapsed(true);
    }
  });
}

function selectComponent(id) {
  const data = COMPONENTS[id];
  if (!data) return;
  selectedId = id;

  document.getElementById("comp-zone").textContent = data.zone;
  document.getElementById("comp-title").textContent = data.name;
  document.getElementById("comp-summary").textContent = data.summary;
  document.getElementById("comp-function").textContent = data.func;
  document.getElementById("comp-features").textContent = data.features;
  document.getElementById("comp-phenomena").textContent = data.phenomena;
  document.getElementById("comp-temp").textContent = data.temp;
  document.getElementById("comp-reactions").textContent = data.reactions;
  document.getElementById("comp-significance").textContent = data.significance;
  document.getElementById("comp-limitation").textContent = "Simplification / Note: " + data.limitation;

  Object.entries(highlights).forEach(([hid, mesh]) => {
    mesh.visible = hid === id;
  });
  document.querySelectorAll(".comp-chip").forEach((c) => {
    c.classList.toggle("active", c.dataset.comp === id);
  });
  if (window.innerWidth <= 768) {
    setExplorerCollapsed(false);
  }
}

function clearSelection() {
  selectedId = null;
  Object.values(highlights).forEach((m) => (m.visible = false));
  document.querySelectorAll(".comp-chip").forEach((c) => c.classList.remove("active"));
  document.getElementById("comp-zone").textContent = "12 SELECTABLE ZONES";
  document.getElementById("comp-title").textContent = "Blast Furnace Overview";
  document.getElementById("comp-summary").textContent =
    "Click any structural zone or peripheral unit on the 3D furnace to inspect its metallurgy, typical operating window, and physical simplifications.";
  document.getElementById("comp-function").textContent =
    "Counter-current high-temperature shaft reactor reducing iron oxides into molten hot metal.";
  document.getElementById("comp-features").textContent =
    "Steel shell, refractory lining, copper cooling staves, bell-less top chute, bustle pipe, tuyeres, and cast house runners.";
  document.getElementById("comp-phenomena").textContent =
    "Gas-solid heat transfer, stepwise indirect reduction (Fe₂O₃ → Fe₃O₄ → FeO → Fe), Boudouard gasification, softening/melting, and slag-metal separation.";
  document.getElementById("comp-temp").textContent =
    "~100 °C (top gas) up to ~2,000 °C (raceway flame), indicative only; depends on burden & blast practice.";
  document.getElementById("comp-reactions").textContent =
    "3Fe₂O₃ + CO → 2Fe₃O₄ + CO₂ · C + CO₂ → 2CO";
  document.getElementById("comp-significance").textContent =
    "Stable burden permeability, cohesive zone geometry, and hearth thermal state govern hot metal quality and coke consumption.";
  document.getElementById("comp-limitation").textContent =
    "Conceptual 3D visualization. Temperature ranges and particle streams are indicative/illustrative unless explicitly linked to the NIST-JANAF Reaction Workbench.";
}

function focusSelected() {
  const data = selectedId ? COMPONENTS[selectedId] : null;
  if (!data) {
    resetCamera();
    return;
  }
  const [fx, fy, fz] = data.focus;
  const [ox, oy, oz] = data.camOffset;
  controls.target.set(fx, fy, fz);
  camera.position.set(fx + ox, fy + oy, fz + oz);
  controls.update();
}

function resetCamera() {
  camera.position.copy(DEFAULT_CAM_POS);
  controls.target.copy(DEFAULT_TARGET);
  controls.update();
}

function setMode(mode) {
  currentMode = mode;
  document.querySelectorAll("#mode-buttons .dock-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.mode === mode);
  });

  // Ensure cutaway is on when inspecting internal processes unless structural
  if (["cutaway", "burden", "gas", "thermal", "reduction"].includes(mode) && !cutawayEnabled) {
    cutawayEnabled = true;
    rebuildShellAndLining();
    updateCutawayBtn();
  }

  thermalGroup.visible = mode === "thermal";
  reductionGroup.visible = mode === "reduction";
  cohesiveZone.visible = ["cutaway", "burden", "reduction"].includes(mode);
  burdenMesh.visible = mode === "burden";
  gasMesh.visible = mode === "gas";
  blastMesh.visible = mode === "gas";
  ironRunner.stream.visible = mode === "tapping" || mode === "structural" || mode === "cutaway";
  slagRunner.stream.visible = mode === "tapping" || mode === "structural" || mode === "cutaway";

  const pill = document.getElementById("mode-honesty-pill");
  if (mode === "thermal") {
    pill.textContent = "INDICATIVE THERMAL BANDS (NOT CFD)";
  } else if (mode === "burden" || mode === "gas" || mode === "tapping") {
    pill.textContent = "ILLUSTRATIVE FLOW ANIMATION (NOT CFD)";
  } else if (mode === "reduction") {
    pill.textContent = "REDUCTION ZONES · SEE WORKBENCH FOR JANAF ΔrG";
  } else {
    pill.textContent = "ILLUSTRATIVE 3D + NIST-JANAF SCENARIO";
  }
}

function updateCutawayBtn() {
  const btn = document.getElementById("cutaway-toggle-btn");
  btn.textContent = cutawayEnabled ? "Cutaway: ON" : "Cutaway: OFF";
  btn.classList.toggle("blue-active", cutawayEnabled);
}

// Button bindings
document.querySelectorAll("#mode-buttons .dock-btn").forEach((b) => {
  b.addEventListener("click", () => setMode(b.dataset.mode));
});

document.getElementById("cutaway-toggle-btn").addEventListener("click", () => {
  cutawayEnabled = !cutawayEnabled;
  rebuildShellAndLining();
  updateCutawayBtn();
});

document.getElementById("play-toggle-btn").addEventListener("click", (e) => {
  animPlaying = !animPlaying;
  e.target.textContent = animPlaying ? "❚❚ Pause" : "▶ Play";
  e.target.classList.toggle("blue-active", animPlaying);
});

document.getElementById("speed-btn").addEventListener("click", (e) => {
  speedIdx = (speedIdx + 1) % speedCycle.length;
  animSpeed = speedCycle[speedIdx];
  e.target.textContent = `${animSpeed.toFixed(1)}×`;
});

document.getElementById("rotate-toggle-btn").addEventListener("click", (e) => {
  controls.autoRotate = !controls.autoRotate;
  e.target.textContent = controls.autoRotate ? "Auto-Spin: ON" : "Auto-Spin: OFF";
  e.target.classList.toggle("blue-active", controls.autoRotate);
});

document.querySelectorAll(".view-btn").forEach((b) => {
  b.addEventListener("click", () => {
    const v = b.dataset.view;
    controls.target.copy(DEFAULT_TARGET);
    if (v === "iso") camera.position.copy(DEFAULT_CAM_POS);
    else if (v === "front") camera.position.set(0, 6.2, 22.0);
    else if (v === "side") camera.position.set(22.0, 6.2, 0);
    else if (v === "top") camera.position.set(0.1, 24.5, 4.5);
    controls.update();
  });
});

document.getElementById("reset-cam-btn").addEventListener("click", resetCamera);
document.getElementById("focus-comp-btn").addEventListener("click", focusSelected);
document.getElementById("clear-comp-btn").addEventListener("click", clearSelection);

document.getElementById("toggle-explorer-btn").addEventListener("click", () => {
  const collapsed = !explorerPanel.classList.contains("collapsed");
  setExplorerCollapsed(collapsed);
});

// Raycasting: Hover & Click
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
const hoverTip = document.getElementById("hover-tip");
let downPos = { x: 0, y: 0 };

renderer.domElement.addEventListener("pointermove", (e) => {
  if (e.pointerType === "touch") return;
  const rect = renderer.domElement.getBoundingClientRect();
  pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(hitboxes, false);
  if (hits.length > 0) {
    const cid = hits[0].object.userData.componentId;
    const comp = COMPONENTS[cid];
    renderer.domElement.style.cursor = "pointer";
    hoverTip.textContent = comp ? `${comp.name} · Click to inspect` : cid;
    hoverTip.style.left = `${e.clientX + 12}px`;
    hoverTip.style.top = `${e.clientY - 12}px`;
    hoverTip.style.display = "block";
  } else {
    renderer.domElement.style.cursor = "grab";
    hoverTip.style.display = "none";
  }
});

renderer.domElement.addEventListener("pointerleave", () => {
  hoverTip.style.display = "none";
});

renderer.domElement.addEventListener("pointerdown", (e) => {
  downPos = { x: e.clientX, y: e.clientY };
});

renderer.domElement.addEventListener("pointerup", (e) => {
  if (e.pointerType === "mouse" && e.button !== 0) return;
  const tapTolerance = e.pointerType === "touch" ? 12 : 6;
  if (Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y) > tapTolerance) return;

  const rect = renderer.domElement.getBoundingClientRect();
  pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(hitboxes, false);
  if (hits.length > 0) {
    selectComponent(hits[0].object.userData.componentId);
  }
});

window.addEventListener("keydown", (e) => {
  if (e.key === "Escape") clearSelection();
});

// ==================================================
// ANIMATION LOOP (EFFICIENT INSTANCED UPDATES)
// ==================================================
const dummy = new THREE.Object3D();
const clock = new THREE.Clock();
let simTime = 0;

function furnaceRadiusAt(y) {
  if (y <= 1.45) return 1.5;
  if (y <= 4.25) return 1.5 + ((y - 1.45) / 2.8) * 1.0;
  if (y <= 5.45) return 2.5;
  return Math.max(1.25, 2.5 - ((y - 5.45) / 4.2) * 1.15);
}

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(0.05, clock.getDelta());
  if (animPlaying) simTime += dt * animSpeed;

  // Subtle hearth & raceway pulse
  mats.hotMetal.emissiveIntensity = 1.35 + Math.sin(simTime * 2.4) * 0.18;
  mats.racewayGlow.emissiveIntensity = 1.9 + Math.sin(simTime * 6.5) * 0.35;
  hearthGlowLight.intensity = 2.3 + Math.sin(simTime * 3.1) * 0.35;

  // Rotating Paul Wurth chute
  if (animPlaying) {
    rotatingChutePivot.rotation.y = simTime * 1.15;
  }

  // Highlight pulse
  Object.values(highlights).forEach((m) => {
    if (m.visible) {
      m.material.opacity = 0.28 + Math.sin(simTime * 4.0) * 0.1;
    }
  });

  // Update descending burden particles
  if (burdenMesh.visible) {
    for (let i = 0; i < BURDEN_COUNT; i++) {
      const p = burdenData[i];
      if (animPlaying) {
        p.yFrac -= p.speed * dt * animSpeed;
        if (p.yFrac < 0) p.yFrac += 1;
      }
      const y = 2.4 + p.yFrac * 7.6;
      const r = furnaceRadiusAt(y) * p.rFrac;
      dummy.position.set(Math.cos(p.angle) * r, y, Math.sin(p.angle) * r);
      dummy.scale.setScalar(y < 3.6 ? 0.65 : 1.0);
      dummy.updateMatrix();
      burdenMesh.setMatrixAt(i, dummy.matrix);
    }
    burdenMesh.instanceMatrix.needsUpdate = true;
  }

  // Update ascending gas & hot blast jets
  if (gasMesh.visible) {
    for (let i = 0; i < GAS_COUNT; i++) {
      const g = gasData[i];
      if (animPlaying) {
        g.yFrac += g.speed * dt * animSpeed;
        if (g.yFrac > 1) g.yFrac -= 1;
      }
      const y = 1.6 + g.yFrac * 8.9;
      const r = furnaceRadiusAt(y) * g.rFrac;
      dummy.position.set(Math.cos(g.angle + simTime * 0.3) * r, y, Math.sin(g.angle + simTime * 0.3) * r);
      dummy.scale.setScalar(0.85 + Math.sin(g.yFrac * Math.PI) * 0.35);
      dummy.updateMatrix();
      gasMesh.setMatrixAt(i, dummy.matrix);
    }
    gasMesh.instanceMatrix.needsUpdate = true;

    for (let i = 0; i < BLAST_COUNT; i++) {
      const b = blastData[i];
      if (animPlaying) {
        b.phase = (b.phase + dt * animSpeed * 1.4) % 1;
      }
      const ang = (b.tuyereIdx / tuyereCount) * Math.PI * 2;
      const r = 2.9 - b.phase * 1.5;
      const y = 1.55 + (1 - b.phase) * 0.35;
      dummy.position.set(Math.cos(ang) * r, y, Math.sin(ang) * r);
      dummy.scale.setScalar(1.0 - b.phase * 0.3);
      dummy.updateMatrix();
      blastMesh.setMatrixAt(i, dummy.matrix);
    }
    blastMesh.instanceMatrix.needsUpdate = true;
  }

  // Tapping stream pulse
  if (currentMode === "tapping" && animPlaying) {
    ironRunner.stream.position.y = 0.10 + Math.sin(simTime * 8) * 0.012;
    slagRunner.stream.position.y = 0.10 + Math.cos(simTime * 7) * 0.012;
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();

// Responsive resize & mobile/desktop drawer sync
const resizeObserver = new ResizeObserver(() => {
  const w = container.clientWidth;
  const h = container.clientHeight;
  if (w > 0 && h > 0) {
    const aspect = w / h;
    camera.aspect = aspect;
    camera.fov = computeStudioFov(aspect);
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    const subEl = document.getElementById("hud-subtitle");
    if (subEl) {
      subEl.textContent =
        window.innerWidth <= 768
          ? "1-finger orbit · 2-finger zoom · Tap zone or chip"
          : "Drag: orbit · Right-drag: pan · Scroll: zoom · Click zones or chips";
    }
    setExplorerCollapsed(explorerPanel.classList.contains("collapsed"));
  }
});
resizeObserver.observe(container);
</script>
</body>
</html>
"""


def render_blast_furnace_studio(
    height: int = 760,
    scenario_context: dict[str, Any] | None = None,
) -> None:
    """Render the interactive Blast Furnace Studio 3D engineering workstation."""
    ctx_json = json.dumps(scenario_context or {})
    html = BLAST_FURNACE_STUDIO_TEMPLATE.replace("__SCENARIO_CONTEXT_JSON__", ctx_json)
    components.html(html, height=height, scrolling=False)

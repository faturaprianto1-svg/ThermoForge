import streamlit as st
import streamlit.components.v1 as components


BLAST_FURNACE_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />

<style>
:root {
    --bf-bg: #151413;
    --bf-panel: rgba(27, 25, 22, 0.94);
    --bf-panel-soft: rgba(22, 20, 18, 0.92);
    --bf-border: rgba(196, 154, 114, 0.20);
    --bf-copper: #b4835a;
    --bf-copper-bright: #c99a70;
    --bf-amber: #aa8154;
    --bf-slate: #7d8b97;
    --bf-text: #efeae2;
    --bf-muted: #938b80;
    --bf-serif: "EB Garamond", "Garamond", "Adobe Garamond Pro", "Times New Roman", serif;
    --bf-mono: "JetBrains Mono", "IBM Plex Mono", monospace;
}

* {
    box-sizing: border-box;
}

html, body {
    margin: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: var(--bf-bg);
    color: var(--bf-text);
    font-family: var(--bf-serif);
}

#scene-container {
    position: relative;
    width: 100%;
    height: 100%;
    min-height: 760px;
    overflow: hidden;
    background:
        radial-gradient(ellipse at 50% 44%, #211e1b 0%, #161412 52%, #11100f 100%);
}

canvas {
    display: block;
    width: 100%;
    height: 100%;
    touch-action: none;
}

#hud {
    position: absolute;
    top: 12px;
    left: 14px;
    z-index: 6;
    color: var(--bf-text);
    pointer-events: none;
    max-width: 225px;
}

#hud .eyebrow {
    font-family: var(--bf-serif);
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 1.6px;
    color: var(--bf-copper-bright);
    text-transform: uppercase;
    margin-bottom: 3px;
}

#hud h2 {
    font-family: var(--bf-serif);
    font-size: 24px;
    line-height: 1.06;
    margin: 0;
    font-weight: 600;
    color: var(--bf-text);
}

#hud p {
    font-family: var(--bf-serif);
    font-size: 12.5px;
    color: var(--bf-muted);
    margin: 4px 0 0;
    line-height: 1.35;
}

#legend {
    position: absolute;
    top: 110px;
    left: 14px;
    width: 176px;
    z-index: 6;
    display: flex;
    flex-direction: column;
    gap: 5px;
    color: #cbc3b7;
    font-family: var(--bf-serif);
    font-size: 11.5px;
    background: var(--bf-panel-soft);
    padding: 8px 10px;
    border: 1px solid var(--bf-border);
    border-radius: 6px;
    box-shadow: 0 6px 18px rgba(8, 7, 6, 0.30);
}

.legend-row {
    display: flex;
    align-items: center;
    gap: 7px;
}

.dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
}

#controls {
    position: absolute;
    top: 14px;
    left: 252px;
    z-index: 6;
    display: flex;
    gap: 5px;
    align-items: center;
    padding: 5px 7px;
    border: 1px solid var(--bf-border);
    border-radius: 7px;
    background: var(--bf-panel-soft);
    box-shadow: 0 6px 18px rgba(8, 7, 6, 0.30);
    white-space: nowrap;
}

button {
    border: 1px solid rgba(196, 154, 114, 0.24);
    background: #221f1c;
    color: var(--bf-text);
    padding: 5px 10px;
    border-radius: 4px;
    font-family: var(--bf-serif);
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 150ms ease, border-color 150ms ease, transform 120ms ease;
}

button:hover {
    background: #2c2823;
    border-color: var(--bf-copper);
}

button:active {
    transform: translateY(1px);
}

button.active {
    background: rgba(180, 131, 90, 0.25);
    border-color: var(--bf-copper-bright);
    color: #efeae2;
}

#hint {
    position: absolute;
    top: 52px;
    left: 254px;
    color: var(--bf-muted);
    font-family: var(--bf-serif);
    font-style: italic;
    font-size: 11.5px;
    white-space: nowrap;
    pointer-events: none;
    z-index: 5;
}

#status {
    position: absolute;
    right: 14px;
    bottom: 10px;
    color: var(--bf-muted);
    font-family: var(--bf-mono);
    font-size: 9.5px;
    letter-spacing: 0.35px;
    z-index: 6;
    background: var(--bf-panel-soft);
    border: 1px solid var(--bf-border);
    padding: 4px 8px;
    border-radius: 4px;
}

/* Staged Conceptual Operation Deck (Bottom-Left) */
#stage-deck {
    position: absolute;
    left: 14px;
    bottom: 12px;
    z-index: 8;
    width: min(500px, calc(100% - 294px));
    background: var(--bf-panel);
    border: 1px solid var(--bf-border);
    border-top: 2px solid var(--bf-copper);
    border-radius: 7px;
    padding: 10px 12px;
    box-shadow: 0 10px 26px rgba(8, 7, 6, 0.36);
}

.stage-top-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 5px;
}

.stage-eyebrow {
    font-family: var(--bf-serif);
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.3px;
    text-transform: uppercase;
    color: var(--bf-copper-bright);
}

#stage-counter {
    font-family: var(--bf-mono);
    font-size: 10.5px;
    color: var(--bf-amber);
    padding: 2px 7px;
    border: 1px solid rgba(201, 154, 78, 0.4);
    border-radius: 4px;
    background: rgba(201, 154, 78, 0.12);
}

#stage-title {
    font-family: var(--bf-serif);
    font-size: 18px;
    font-weight: 600;
    color: var(--bf-text);
    margin: 0 0 3px;
}

#stage-desc {
    font-family: var(--bf-serif);
    font-size: 13px;
    line-height: 1.42;
    color: #cfc9bd;
    margin-bottom: 8px;
    min-height: 36px;
}

.stage-progress-track {
    width: 100%;
    height: 3px;
    background: rgba(152, 157, 166, 0.18);
    border-radius: 3px;
    overflow: hidden;
    margin-bottom: 8px;
}

#stage-progress-fill {
    width: 12.5%;
    height: 100%;
    background: linear-gradient(90deg, var(--bf-copper), var(--bf-amber));
    transition: width 180ms ease;
}

.stage-pills {
    display: grid;
    grid-template-columns: repeat(8, minmax(0, 1fr));
    gap: 4px;
    margin-bottom: 8px;
}

.stage-pill {
    padding: 4px 0;
    font-family: var(--bf-mono);
    font-size: 10.5px;
    text-align: center;
    border-radius: 4px;
    background: #1c1a17;
    border: 1px solid var(--bf-border);
    color: var(--bf-muted);
    cursor: pointer;
}

.stage-pill:hover {
    border-color: var(--bf-copper);
    color: var(--bf-text);
}

.stage-pill.active {
    background: rgba(180, 131, 90, 0.24);
    border-color: var(--bf-copper-bright);
    color: #efeae2;
    font-weight: 600;
}

.stage-actions {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    flex-wrap: wrap;
}

.stage-btn-group {
    display: flex;
    gap: 5px;
    flex-wrap: wrap;
}

.stage-note {
    font-family: var(--bf-serif);
    font-style: italic;
    font-size: 11px;
    color: var(--bf-muted);
}

/* Component Explorer Panel (Right) */
#component-panel {
    position: absolute;
    top: 12px;
    right: 14px;
    bottom: 42px;
    width: 264px;
    overflow-y: auto;
    z-index: 8;
    padding: 13px 14px;
    color: var(--bf-text);
    background: var(--bf-panel);
    border: 1px solid rgba(196, 154, 114, 0.28);
    border-radius: 7px;
    box-shadow: 0 10px 26px rgba(8, 7, 6, 0.36);
}

#component-panel::-webkit-scrollbar { width: 5px; }
#component-panel::-webkit-scrollbar-thumb {
    background: rgba(152, 157, 166, 0.3);
    border-radius: 4px;
}

#component-panel .panel-eyebrow {
    font-family: var(--bf-serif);
    color: var(--bf-copper-bright);
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 5px;
}

#component-panel h3 {
    font-family: var(--bf-serif);
    font-size: 21px;
    font-weight: 600;
    margin: 0 0 3px 0;
    color: var(--bf-text);
}

#component-panel .zone {
    font-family: var(--bf-mono);
    font-size: 10px;
    color: var(--bf-amber);
    margin-bottom: 10px;
}

#component-panel .description {
    font-family: var(--bf-serif);
    color: #d6d0c4;
    font-size: 13.5px;
    line-height: 1.48;
    margin-bottom: 11px;
}

#component-panel .detail {
    border-top: 1px solid rgba(152, 157, 166, 0.16);
    padding: 8px 0;
}

#component-panel .detail-label {
    font-family: var(--bf-serif);
    color: var(--bf-muted);
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    margin-bottom: 3px;
}

#component-panel .detail-value {
    font-family: var(--bf-serif);
    color: var(--bf-text);
    font-size: 13px;
    line-height: 1.42;
}

#component-panel .detail-value.mono {
    font-family: var(--bf-mono);
    font-size: 11px;
    color: #e4cca0;
}

#component-panel button {
    width: 100%;
    margin-top: 9px;
}

#mobileInspectBtn {
    display: none;
}

.panel-head-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 5px;
}

#toggleComponentPanelBtn {
    display: none;
    width: auto !important;
    margin-top: 0 !important;
    padding: 3px 8px;
    font-size: 11px;
}

@media (max-width: 768px) {
    #scene-container {
        min-height: 480px;
    }

    #hud {
        top: 10px;
        left: 10px;
        right: 10px;
        max-width: none;
    }

    #hud h2 {
        font-size: 18px;
    }

    #hud p {
        font-size: 11px;
        margin-top: 2px;
    }

    #controls {
        top: 66px;
        left: 10px;
        right: 10px;
        flex-wrap: wrap;
        white-space: normal;
        width: fit-content;
        max-width: calc(100% - 20px);
        gap: 4px;
        padding: 4px 6px;
    }

    #controls button {
        padding: 5px 8px;
        font-size: 11px;
    }

    #mobileInspectBtn {
        display: inline-block;
    }

    #toggleComponentPanelBtn {
        display: inline-block;
    }

    #hint {
        display: none;
    }

    #legend {
        display: none;
    }

    #stage-deck {
        left: 8px;
        right: 8px;
        bottom: 8px;
        width: auto;
        padding: 8px 10px;
    }

    #stage-title {
        font-size: 15px;
    }

    #stage-desc {
        font-size: 11.5px;
        line-height: 1.35;
        min-height: 0;
        margin-bottom: 6px;
    }

    .stage-pill {
        padding: 6px 0;
        font-size: 11px;
    }

    .stage-actions button {
        padding: 5px 8px;
        font-size: 11px;
    }

    .stage-note {
        font-size: 10px;
    }

    #component-panel {
        top: 110px;
        bottom: auto;
        left: 8px;
        right: 8px;
        width: auto;
        max-height: calc(100% - 344px);
        z-index: 12;
        padding: 10px 12px;
    }

    #component-panel.mobile-collapsed {
        display: none;
    }

    #status {
        display: none;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        transition-duration: 0.01ms !important;
    }
}
</style>
</head>

<body>
<div id="scene-container">

    <div id="hud">
        <div class="eyebrow">ThermoForge V1 · Equipment Anatomy</div>
        <h2>Blast Furnace 3D</h2>
        <p>Industrial cutaway, component explorer, and 8-stage conceptual operation sequence.</p>
    </div>

    <div id="legend">
        <div class="legend-row"><span class="dot" style="background:#8a96a3"></span>Steel shell &amp; bustle pipe</div>
        <div class="legend-row"><span class="dot" style="background:#a85d38"></span>Refractory lining</div>
        <div class="legend-row"><span class="dot" style="background:#e86a2c"></span>Hot metal &amp; raceway</div>
        <div class="legend-row"><span class="dot" style="background:#d4a15a"></span>Molten slag phase</div>
        <div class="legend-row"><span class="dot" style="background:#7d96af"></span>Ascending gas / blast</div>
    </div>

    <div id="controls">
        <button id="rotateBtn" class="active">Auto Rotate</button>
        <button id="cutawayBtn" class="active">Cutaway</button>
        <button id="resetBtn">Reset View</button>
        <button id="mobileInspectBtn">Zone Info</button>
    </div>

    <div id="hint">Drag to rotate · Scroll to zoom · Click furnace zones to inspect</div>

    <div id="stage-deck">
        <div class="stage-top-row">
            <span class="stage-eyebrow">Conceptual Furnace Operation</span>
            <span id="stage-counter">Stage 1 / 8</span>
        </div>
        <h4 id="stage-title">1. Raw Material Charging</h4>
        <div id="stage-desc">
            Iron ore, coke, and limestone flux enter at the top throat and distribute through the bell and chute onto the upper stockline.
        </div>
        <div class="stage-progress-track"><div id="stage-progress-fill"></div></div>
        <div class="stage-pills" id="stage-pills">
            <button class="stage-pill active" data-stage="0" title="Stage 1: Raw material charging">1</button>
            <button class="stage-pill" data-stage="1" title="Stage 2: Burden descent">2</button>
            <button class="stage-pill" data-stage="2" title="Stage 3: Hot blast injection">3</button>
            <button class="stage-pill" data-stage="3" title="Stage 4: Gas flow and heat exchange">4</button>
            <button class="stage-pill" data-stage="4" title="Stage 5: Reduction zone">5</button>
            <button class="stage-pill" data-stage="5" title="Stage 6: Melting and dripping">6</button>
            <button class="stage-pill" data-stage="6" title="Stage 7: Slag and hot metal accumulation">7</button>
            <button class="stage-pill" data-stage="7" title="Stage 8: Tapping">8</button>
        </div>
        <div class="stage-actions">
            <div class="stage-btn-group">
                <button id="stagePlayBtn">Play</button>
                <button id="stagePauseBtn" class="active">Pause</button>
                <button id="stagePrevBtn">Prev</button>
                <button id="stageNextBtn">Next</button>
                <button id="stageResetBtn">Reset</button>
            </div>
            <span class="stage-note">Educational visualization only (not CFD)</span>
        </div>
    </div>

    <div id="status">MODEL: CONCEPTUAL GEOMETRY · EDUCATIONAL SEQUENCE</div>

    <div id="component-panel">
        <div class="panel-head-bar">
            <div class="panel-eyebrow" style="margin-bottom:0;">Component Explorer</div>
            <button id="toggleComponentPanelBtn" type="button">Hide</button>
        </div>

        <h3 id="component-name">Blast Furnace</h3>
        <div class="zone" id="component-zone">INTERACTIVE LEARNING MODE</div>

        <div class="description" id="component-description">
            Click a structural or process zone on the 3D furnace to examine its engineering role, physical location, and representative metallurgy.
        </div>

        <div class="detail">
            <div class="detail-label">Engineering Function</div>
            <div class="detail-value" id="component-function">
                Select any component on the 3D model to inspect its function.
            </div>
        </div>

        <div class="detail">
            <div class="detail-label">Physical Location</div>
            <div class="detail-value" id="component-location">
                Vertical shaft reactor from top throat down to lower hearth.
            </div>
        </div>

        <div class="detail">
            <div class="detail-label">Indicative Temperature</div>
            <div class="detail-value" id="component-temperature">
                Graduated from top (~150 °C) to hearth (~1500 °C).
            </div>
        </div>

        <div class="detail">
            <div class="detail-label">Operational Relevance</div>
            <div class="detail-value" id="component-relevance">
                Determines burden permeability, gas utilization, and stable tapping.
            </div>
        </div>

        <div class="detail">
            <div class="detail-label">Metallurgical Process</div>
            <div class="detail-value" id="component-process">
                Counter-current iron oxide reduction and smelting.
            </div>
        </div>

        <div class="detail">
            <div class="detail-label">Representative Reaction</div>
            <div class="detail-value mono" id="component-reaction">
                Fe₂O₃ + 3CO -&gt; 2Fe + 3CO₂ (illustrative)
            </div>
        </div>

        <div class="detail">
            <div class="detail-label">Display Limitations</div>
            <div class="detail-value" id="component-limitations">
                Illustrative explanation only; not coupled to CFD or live furnace sensors.
            </div>
        </div>

        <button id="clearSelectionBtn">Clear Selection</button>
    </div>

</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.180.0/build/three.module.js"
  }
}
</script>

<script type="module">
import * as THREE from "three";
import { OrbitControls } from
"https://cdn.jsdelivr.net/npm/three@0.180.0/examples/jsm/controls/OrbitControls.js";

const container = document.getElementById("scene-container");

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x15181d);
scene.fog = new THREE.Fog(0x15181d, 22, 46);

function computePortraitFov(aspect) {
    return aspect < 0.95 ? Math.min(54, 38 / Math.max(0.66, aspect)) : 38;
}

function getDefaultCameraTarget() {
    return window.innerWidth <= 768
        ? new THREE.Vector3(0.0, 5.2, 0)
        : new THREE.Vector3(0.85, 5.2, 0);
}

const initAspect3d = (container.clientWidth || 1) / (container.clientHeight || 1);
const camera = new THREE.PerspectiveCamera(
    computePortraitFov(initAspect3d),
    initAspect3d,
    0.1,
    100
);

camera.position.set(14.8, 9.6, 18.2);

const renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: false
});

renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.055;
controls.target.copy(getDefaultCameraTarget());
controls.minDistance = 7;
controls.maxDistance = 36;
controls.maxPolarAngle = Math.PI * 0.88;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.55;

// Lighting
scene.add(new THREE.HemisphereLight(0xd2dde8, 0x2c2019, 1.85));

const keyLight = new THREE.DirectionalLight(0xffe0be, 2.85);
keyLight.position.set(8, 14, 9);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x88a8c7, 1.35);
fillLight.position.set(-9, 8, -6);
scene.add(fillLight);

const hearthGlowLight = new THREE.PointLight(0xe66824, 1.8, 7.5, 1.8);
hearthGlowLight.position.set(0, 1.15, 0.3);
scene.add(hearthGlowLight);

const furnaceGroup = new THREE.Group();
scene.add(furnaceGroup);

// Materials
const steelMaterial = new THREE.MeshStandardMaterial({
    color: 0x6f7d8b,
    metalness: 0.84,
    roughness: 0.34,
    side: THREE.DoubleSide
});

const refractoryMaterial = new THREE.MeshStandardMaterial({
    color: 0xa25b37,
    metalness: 0.14,
    roughness: 0.88,
    side: THREE.DoubleSide
});

const darkMaterial = new THREE.MeshStandardMaterial({
    color: 0x252b33,
    metalness: 0.78,
    roughness: 0.44
});

const copperCollarMaterial = new THREE.MeshStandardMaterial({
    color: 0xc17d54,
    metalness: 0.82,
    roughness: 0.28
});

const hotMetalMaterial = new THREE.MeshStandardMaterial({
    color: 0xf46020,
    emissive: 0xcf3608,
    emissiveIntensity: 1.18,
    roughness: 0.28
});

const slagMaterial = new THREE.MeshStandardMaterial({
    color: 0xd9a857,
    emissive: 0x7b3d12,
    emissiveIntensity: 0.48,
    roughness: 0.44
});

// Furnace vertical profile: radius, height
const profile = [
    [1.25, 0.0],
    [1.65, 0.35],
    [1.82, 0.85],
    [1.82, 1.65],
    [2.00, 2.25],
    [2.55, 3.35],
    [2.80, 4.25],
    [2.80, 5.15],
    [2.58, 6.0],
    [2.15, 7.15],
    [1.75, 8.35],
    [1.50, 9.35],
    [1.50, 9.8],
    [1.25, 10.0]
];

function sampleFurnaceInnerRadius(y) {
    for (let i = 0; i < profile.length - 1; i++) {
        const [r0, y0] = profile[i];
        const [r1, y1] = profile[i + 1];
        if (y >= y0 && y <= y1) {
            const t = y1 === y0 ? 0 : (y - y0) / (y1 - y0);
            return Math.max(0.35, (r0 + t * (r1 - r0)) - 0.22);
        }
    }
    return 1.05;
}

function makeLathe(points, material, thetaLength = Math.PI * 2) {
    const geometry = new THREE.LatheGeometry(
        points.map(([r, y]) => new THREE.Vector2(r, y)),
        96,
        0.25,
        thetaLength
    );

    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
}

// Outer shell and inner refractory lining
const shell = makeLathe(profile, steelMaterial, Math.PI * 1.68);
furnaceGroup.add(shell);

const liningProfile = profile.map(([r, y]) => [
    Math.max(r - 0.18, 0.2),
    y
]);

const lining = makeLathe(
    liningProfile,
    refractoryMaterial,
    Math.PI * 1.68
);

furnaceGroup.add(lining);

// Structural steel rings
function addRing(radius, y, tubeRadius = 0.075, material = darkMaterial) {
    const geometry = new THREE.TorusGeometry(radius, tubeRadius, 12, 96);
    const mesh = new THREE.Mesh(geometry, material);
    mesh.rotation.x = Math.PI / 2;
    mesh.position.y = y;
    mesh.castShadow = true;
    furnaceGroup.add(mesh);
}

[
    [1.82, 0.5],
    [1.85, 1.6],
    [2.25, 2.75],
    [2.78, 4.3],
    [2.72, 5.2],
    [2.12, 7.2],
    [1.52, 9.4]
].forEach(([r, y]) => addRing(r, y));

// Mantle support ring & circumferential industrial columns
addRing(2.38, 2.75, 0.11, steelMaterial);
const supportColumnCount = 8;
for (let i = 0; i < supportColumnCount; i++) {
    const ang = (i / supportColumnCount) * Math.PI * 2 + 0.18;
    const radial = new THREE.Vector3(Math.cos(ang), 0, Math.sin(ang));
    const colMesh = new THREE.Mesh(
        new THREE.CylinderGeometry(0.11, 0.14, 2.85, 14),
        darkMaterial
    );
    colMesh.position.set(radial.x * 2.55, 1.38, radial.z * 2.55);
    colMesh.castShadow = true;
    colMesh.receiveShadow = true;
    furnaceGroup.add(colMesh);

    const plinth = new THREE.Mesh(
        new THREE.CylinderGeometry(0.22, 0.25, 0.2, 16),
        darkMaterial
    );
    plinth.position.set(radial.x * 2.55, 0.0, radial.z * 2.55);
    furnaceGroup.add(plinth);
}

// Hot-blast bustle main encircling bosh/tuyere header
const bustleY = 2.08;
const bustleRadius = 2.48;
addRing(bustleRadius, bustleY, 0.22, copperCollarMaterial);

// Tuyere assembly & gooseneck blowpipes
const tuyereMaterial = new THREE.MeshStandardMaterial({
    color: 0xc88a55,
    metalness: 0.80,
    roughness: 0.26
});

const tuyereCount = 12;
const tuyereY = 1.35;

for (let i = 0; i < tuyereCount; i++) {
    const angle = (i / tuyereCount) * Math.PI * 2;
    const radial = new THREE.Vector3(Math.cos(angle), 0, Math.sin(angle));

    const pipe = new THREE.Mesh(
        new THREE.CylinderGeometry(0.115, 0.145, 0.85, 24),
        tuyereMaterial
    );
    pipe.position.set(radial.x * 1.95, tuyereY, radial.z * 1.95);
    pipe.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), radial);
    pipe.castShadow = true;
    furnaceGroup.add(pipe);

    const nozzle = new THREE.Mesh(
        new THREE.CylinderGeometry(0.095, 0.125, 0.26, 20),
        hotMetalMaterial
    );
    nozzle.position.set(radial.x * 1.55, tuyereY, radial.z * 1.55);
    nozzle.quaternion.copy(pipe.quaternion);
    furnaceGroup.add(nozzle);

    // Gooseneck drop connecting bustle pipe (r=2.48, y=2.08) to tuyere (r=2.25, y=1.35)
    const startPt = new THREE.Vector3(radial.x * bustleRadius, bustleY, radial.z * bustleRadius);
    const endPt = new THREE.Vector3(radial.x * 2.26, tuyereY, radial.z * 2.26);
    const dropVec = new THREE.Vector3().subVectors(endPt, startPt);
    const dropPipe = new THREE.Mesh(
        new THREE.CylinderGeometry(0.075, 0.085, dropVec.length(), 14),
        tuyereMaterial
    );
    dropPipe.position.copy(startPt).addScaledVector(dropVec, 0.5);
    dropPipe.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dropVec.clone().normalize());
    dropPipe.castShadow = true;
    furnaceGroup.add(dropPipe);
}

// Hearth contents
const metalPool = new THREE.Mesh(
    new THREE.CylinderGeometry(1.35, 1.35, 0.34, 64),
    hotMetalMaterial
);
metalPool.position.y = 0.54;
furnaceGroup.add(metalPool);

const slagPool = new THREE.Mesh(
    new THREE.CylinderGeometry(1.26, 1.26, 0.14, 64),
    slagMaterial
);
slagPool.position.y = 0.78;
furnaceGroup.add(slagPool);

// Tapping outlets & cast-house runner troughs
function addTapOutlet(angle, y, length, radius, material) {
    const radial = new THREE.Vector3(Math.cos(angle), 0, Math.sin(angle));

    const pipe = new THREE.Mesh(
        new THREE.CylinderGeometry(radius, radius * 1.15, length, 20),
        material
    );
    pipe.position.set(radial.x * 1.75, y, radial.z * 1.75);
    pipe.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), radial);
    furnaceGroup.add(pipe);

    const trough = new THREE.Mesh(
        new THREE.BoxGeometry(radius * 2.1, 0.12, 1.35),
        darkMaterial
    );
    trough.position.set(radial.x * 2.45, y - 0.12, radial.z * 2.45);
    trough.rotation.y = Math.atan2(radial.x, radial.z);
    furnaceGroup.add(trough);

    const stream = new THREE.Mesh(
        new THREE.BoxGeometry(radius * 1.2, 0.06, 1.22),
        material
    );
    stream.position.set(radial.x * 2.45, y - 0.05, radial.z * 2.45);
    stream.rotation.y = Math.atan2(radial.x, radial.z);
    stream.visible = false;
    furnaceGroup.add(stream);
    return stream;
}

const hotMetalRunnerStream = addTapOutlet(0.4, 0.65, 0.85, 0.13, hotMetalMaterial);
const slagRunnerStream = addTapOutlet(2.3, 0.95, 0.65, 0.10, slagMaterial);

// Top charging platform
const platform = new THREE.Mesh(
    new THREE.CylinderGeometry(1.75, 1.75, 0.18, 64),
    darkMaterial
);
platform.position.y = 9.95;
furnaceGroup.add(platform);

// Charging throat & hopper crown
const throat = new THREE.Mesh(
    new THREE.CylinderGeometry(0.85, 1.05, 0.65, 48, 1, true),
    steelMaterial
);
throat.position.y = 10.3;
furnaceGroup.add(throat);

const hopperFrame = new THREE.Mesh(
    new THREE.CylinderGeometry(0.68, 0.52, 0.55, 36, 1, true),
    steelMaterial
);
hopperFrame.position.y = 10.9;
furnaceGroup.add(hopperFrame);

// Gas uptakes & top manifold pipes (characteristic industrial BF silhouette)
function addGasUptake(xSign) {
    const uptake = new THREE.Mesh(
        new THREE.CylinderGeometry(0.18, 0.22, 1.65, 20),
        steelMaterial
    );
    uptake.position.set(xSign * 1.1, 10.75, 0);
    uptake.rotation.z = xSign * -0.14;
    uptake.castShadow = true;
    furnaceGroup.add(uptake);
}
addGasUptake(-1);
addGasUptake(1);

const gasHeader = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.16, 2.3, 18),
    darkMaterial
);
gasHeader.position.set(0, 11.55, 0);
gasHeader.rotation.z = Math.PI / 2;
gasHeader.castShadow = true;
furnaceGroup.add(gasHeader);

const bleederStack = new THREE.Mesh(
    new THREE.CylinderGeometry(0.13, 0.16, 0.85, 16),
    steelMaterial
);
bleederStack.position.set(0, 12.0, 0);
furnaceGroup.add(bleederStack);

// Charging bell
const bell = new THREE.Mesh(
    new THREE.ConeGeometry(0.72, 0.55, 48),
    darkMaterial
);
bell.position.y = 9.9;
furnaceGroup.add(bell);

// Burden distribution chute
const chute = new THREE.Mesh(
    new THREE.CylinderGeometry(0.13, 0.16, 1.15, 20),
    steelMaterial
);
chute.position.set(0.45, 10.45, 0);
chute.rotation.z = -0.5;
furnaceGroup.add(chute);

// ==================================================
// CONCEPTUAL 8-STAGE PROCESS VISUAL LAYER
// ==================================================
const stageVisualGroup = new THREE.Group();
furnaceGroup.add(stageVisualGroup);

// 1 & 2: Conceptual burden particles (ore, coke, flux spheres)
const BURDEN_N = 96;
const burdenMesh = new THREE.InstancedMesh(
    new THREE.DodecahedronGeometry(0.11, 0),
    new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.72, metalness: 0.18 }),
    BURDEN_N
);
const burdenData = [];
const burdenPalette = [
    new THREE.Color(0x9f4e3c), // Iron ore (hematite)
    new THREE.Color(0x363b42), // Metallurgical coke
    new THREE.Color(0xb8ab90)  // Limestone flux
];
for (let i = 0; i < BURDEN_N; i++) {
    burdenMesh.setColorAt(i, burdenPalette[i % 3]);
    burdenData.push({
        yFrac: (i / BURDEN_N),
        rFrac: 0.18 + ((i * 37) % 100) / 145,
        angle: (i * 2.39996) % (Math.PI * 2),
        speed: 0.12 + ((i % 7) * 0.015)
    });
}
burdenMesh.instanceColor.needsUpdate = true;
stageVisualGroup.add(burdenMesh);

// 3: Hot blast inward jet particles at all 12 tuyeres
const BLAST_N = 36;
const blastMesh = new THREE.InstancedMesh(
    new THREE.SphereGeometry(0.085, 12, 12),
    new THREE.MeshBasicMaterial({ color: 0xf08c3a, transparent: true, opacity: 0.92 }),
    BLAST_N
);
const blastData = [];
for (let i = 0; i < BLAST_N; i++) {
    blastData.push({
        tuyereIdx: i % tuyereCount,
        phase: (Math.floor(i / tuyereCount) / 3)
    });
}
stageVisualGroup.add(blastMesh);

// 4: Ascending counter-current reducing gas & thermal exchange markers
const GAS_N = 64;
const gasMesh = new THREE.InstancedMesh(
    new THREE.SphereGeometry(0.068, 10, 10),
    new THREE.MeshBasicMaterial({ color: 0x7d96af, transparent: true, opacity: 0.85 }),
    GAS_N
);
const gasData = [];
for (let i = 0; i < GAS_N; i++) {
    gasData.push({
        yFrac: i / GAS_N,
        rFrac: 0.22 + ((i * 53) % 100) / 160,
        angle: (i * 1.91) % (Math.PI * 2),
        speed: 0.18 + ((i % 5) * 0.025)
    });
}
stageVisualGroup.add(gasMesh);

// 5: Conceptual chemical reduction band volume
const reductionBandMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(2.1, 2.45, 3.6, 40, 1, true),
    new THREE.MeshBasicMaterial({
        color: 0xc99a4e,
        transparent: true,
        opacity: 0.22,
        side: THREE.DoubleSide,
        depthWrite: false
    })
);
reductionBandMesh.position.y = 5.95;
reductionBandMesh.visible = false;
stageVisualGroup.add(reductionBandMesh);

// 6: Melting & dripping molten droplets through bosh
const DRIP_N = 48;
const dripMesh = new THREE.InstancedMesh(
    new THREE.SphereGeometry(0.062, 10, 10),
    new THREE.MeshBasicMaterial({ color: 0xf46020 }),
    DRIP_N
);
const dripData = [];
for (let i = 0; i < DRIP_N; i++) {
    dripData.push({
        yFrac: i / DRIP_N,
        rFrac: 0.18 + ((i * 29) % 100) / 170,
        angle: (i * 2.13) % (Math.PI * 2),
        speed: 0.34 + ((i % 4) * 0.05)
    });
}
stageVisualGroup.add(dripMesh);

// Ground platform
const floor = new THREE.Mesh(
    new THREE.CylinderGeometry(4.5, 4.7, 0.22, 96),
    new THREE.MeshStandardMaterial({
        color: 0x2b313a,
        metalness: 0.42,
        roughness: 0.78
    })
);
floor.position.y = -0.2;
floor.receiveShadow = true;
scene.add(floor);

// Floor grid
const grid = new THREE.GridHelper(24, 24, 0x4f5b69, 0x262c34);
grid.position.y = -0.08;
scene.add(grid);

// Reference axes
const axes = new THREE.AxesHelper(1.5);
axes.position.set(-4.6, 0, 0);
scene.add(axes);


// ==================================================
// INTERACTIVE COMPONENT EXPLORER
// ==================================================

const componentData = {
    throat: {
        name: "Furnace Throat",
        zone: "TOP REACTOR ZONE",
        location: "Upper cylindrical neck just beneath the charging platform (top elevation).",
        description: "The narrow uppermost section of the shaft receiving charged iron ore, coke, and limestone burden while directing rising top gas toward the uptakes.",
        function: "Guides incoming burden layers uniformly onto the stockline and channels top gas into gas offtake ducts.",
        temperature: "Approximately 120 to 350 C (indicative top-gas regime).",
        relevance: "Burden profile near the throat governs gas radial distribution, central permeability, and top-gas temperature control.",
        process: "Moisture evaporation, burden settling initiation, and top-gas extraction prior to stack preheating.",
        reaction: "H2O(l) -> H2O(g) (moisture drying); minor surface reduction onset.",
        limitations: "Indicative educational overview; real top-gas temperatures shift with burden moisture and blast enrichment."
    },

    charging: {
        name: "Charging System",
        zone: "TOP DISTRIBUTION ASSEMBLY",
        location: "Crown hopper, sealing cone bell, and rotating distribution chute above the throat.",
        description: "Gas-seal charging assembly controlling layer-by-layer burden placement and radial ore-to-coke ratios while maintaining positive furnace top pressure.",
        function: "Meters iron-bearing oxides, metallurgical coke, and fluxes into alternating annular layers without gas leakage.",
        temperature: "Ambient to top-gas exit range (approximately 100 to 250 C).",
        relevance: "Radial burden distribution directly controls cohesive zone shape, wall heat load, and reducing gas utilization.",
        process: "Batch charging and controlled radial/circumferential burden layering.",
        reaction: "Mechanical distribution assembly (no primary chemical transformation).",
        limitations: "Simplified bell-and-chute geometry; actual bell-less top designs employ twin lock hoppers and multi-ring tilt schedules."
    },

    stack: {
        name: "Stack (Shaft)",
        zone: "UPPER PREHEATING & INDIRECT REDUCTION",
        location: "Outward-tapering conical section between the throat collar and the belly.",
        description: "Principal counter-current reactor shaft where descending solid burden warms up while rising CO-rich gas performs indirect iron oxide reduction.",
        function: "Provides residence time for gas-solid heat exchange and progressive stepwise oxide reduction.",
        temperature: "Approximately 400 to 1,000 C (indicative gradient down the shaft).",
        relevance: "Efficient stack gas-solid contact lowers total coke consumption via higher CO utilization.",
        process: "Counter-current preheating and indirect reduction: hematite -> magnetite -> wustite.",
        reaction: "3Fe2O3 + CO -> 2Fe3O4 + CO2; Fe3O4 + CO -> 3FeO + CO2",
        limitations: "Displayed boundary is conceptual; industrial shafts exhibit radial thermal gradients and nonuniform voidage."
    },

    belly: {
        name: "Belly (Waist)",
        zone: "WIDEST CYLINDRICAL TRANSITION",
        location: "Widest vertical cylindrical belt connecting the stack above and the bosh below.",
        description: "Cylindrical transition zone balancing thermal expansion of descending solids and rising gas velocity before entering the softening/cohesive region.",
        function: "Relieves wall lateral thrust from downward-sliding solids and stabilizes transition into indirect-to-direct reduction.",
        temperature: "Approximately 1,000 to 1,250 C (indicative upper cohesive transition).",
        relevance: "Critical wall cooling zone (staves/jackets) protecting refractory bricks against thermal cycling and alkali attack.",
        process: "Continued wustite reduction, carbon solution loss onset, and incipient burden softening.",
        reaction: "FeO + CO -> Fe + CO2 (final indirect wustite reduction)",
        limitations: "Conceptual boundary; true cohesive zone height fluctuates dynamically with ore reducibility and flame temperature."
    },

    bosh: {
        name: "Bosh",
        zone: "COHESIVE SMELTING & DIRECT REDUCTION",
        location: "Inward-tapering inverted frustum narrowing downward into the hearth.",
        description: "High-heat-flux lower section supporting the cohesive softening zone, molten iron/slag trickling, and Boudouard carbon gasification.",
        function: "Concentrates rising hot reducing gas through active coke beds while supporting liquid iron and slag formation.",
        temperature: "Approximately 1,250 to 1,800 C (approaching adiabatic raceway peak).",
        relevance: "Wall geometry compensates for volume contraction as solids soften and melt, requiring intensive copper/water cooling.",
        process: "Smelting, Boudouard CO2 gasification, direct reduction of residual molten FeO, and primary slag formation.",
        reaction: "C + CO2 -> 2CO; FeO(l) + C -> Fe(l) + CO",
        limitations: "Conceptual representation of cohesive/dripping behavior; localized bosh drainage depends on coke strength after reaction (CSR)."
    },

    tuyere: {
        name: "Tuyere & Bustle Assembly",
        zone: "HOT BLAST INJECTION RING",
        location: "Twelve water-cooled radial copper nozzles below the bosh, fed by the annular bustle main.",
        description: "Pressurized preheated air (commonly oxygen-enriched) and pulverized fuel entry ports forming intense combustion raceways in front of each nozzle.",
        function: "Injects hot blast into coke raceways to generate process enthalpy and CO reducing gas.",
        temperature: "Preheated blast 1,000 to 1,250 C; combustion raceway exceeds 1,900 C (indicative).",
        relevance: "Balances raceway adiabatic flame temperature (RAFT), hot-metal heat level, and circumferential blast symmetry.",
        process: "Exothermic carbon oxidation followed immediately by Boudouard conversion to CO.",
        reaction: "C + O2 -> CO2, then CO2 + C -> 2CO",
        limitations: "Static 12-nozzle illustration; blast rate, moisture, O2 enrichment, and PCI injection vary across plant practices."
    },

    hearth: {
        name: "Hearth",
        zone: "LIQUID COLLECTION & CRUCIBLE",
        location: "Thick carbon-refractory lined lower vessel at the furnace base beneath tuyere elevation.",
        description: "Crucible reservoir holding porous coke deadman and separating accumulated molten pig iron (hot metal) below lighter liquid calcium-silicate slag.",
        function: "Accumulates liquid hot metal and slag while governing silicon/sulfur partitioning before periodic tapping.",
        temperature: "Hot metal approximately 1,450 to 1,550 C (indicative tapping temperature).",
        relevance: "Refractory hearth wear, deadman permeability, and liquid drainage velocity determine campaign life.",
        process: "Liquid phase collection, density stratification, carbon saturation, and hot-metal chemistry refining.",
        reaction: "Fe(l) + C(coke) -> [C]_Fe (carbon dissolution toward ~4.3 wt%)",
        limitations: "Pools are stylized flat cylinders; real hearths contain a saturated packed coke deadman extending to the floor."
    },

    tapping: {
        name: "Hot Metal Tapping Hole",
        zone: "LOWER CAST-HOUSE DISCHARGE",
        location: "Angled refractory port near hearth bottom feeding the cast-house iron runner trough.",
        description: "Mudgun-plugged and drilled outlet tapping molten iron from the bottom of the hearth into torpedo ladles or cast-house troughs.",
        function: "Controls intermittent or near-continuous drainage of liquid hot metal from the furnace crucible.",
        temperature: "Tapped hot metal approximately 1,450 to 1,520 C.",
        relevance: "Taphole clay quality and drilling cadence prevent gas blow-through and keep hearth liquid levels stable.",
        process: "Hot-metal drainage, skimmer slag separation in the main trough, and transport to steelmaking.",
        reaction: "Fe-C-Si-Mn-P(l) -> Liquid hot metal transfer (mechanical discharge)",
        limitations: "Simplified outlet illustration; does not depict mudgun hydraulic actuation, clay curing, or runner skimmer dams."
    },

    slag: {
        name: "Slag Notch",
        zone: "UPPER SLAG DISCHARGE",
        location: "Elevated notch above the iron taphole intersecting the floating slag layer.",
        description: "Discharge port draining lower-density liquid silicate slag formed from iron ore gangue, coke ash, and calcined limestone/dolomite flux.",
        function: "Removes floating liquid slag separately from denser molten hot metal to preserve hearth volume.",
        temperature: "Approximately 1,480 to 1,580 C (indicative molten slag window).",
        relevance: "Slag basicity (CaO/SiO2) and viscosity govern sulfur removal capacity and smooth furnace drainage.",
        process: "Liquid oxide gangue collection, desulfurization exchange, and granulation/pit disposal.",
        reaction: "CaO + SiO2 -> CaO-SiO2-Al2O3-MgO molten slag (schematic gangue fluxing)",
        limitations: "Slag chemistry is multi-component; Note that crystalline CaSiO3 is not in NIST-JANAF SRD 13."
    }
};

const componentHitboxes = [];

const hitboxMaterial = new THREE.MeshBasicMaterial({
    transparent: true,
    opacity: 0,
    depthWrite: false,
    side: THREE.DoubleSide
});

function addComponentHitbox(id, x, y, z, radius, height) {
    const geometry = new THREE.CylinderGeometry(
        radius,
        radius,
        height,
        24
    );

    const hitbox = new THREE.Mesh(geometry, hitboxMaterial);

    hitbox.position.set(x, y, z);
    hitbox.userData.componentId = id;

    furnaceGroup.add(hitbox);
    componentHitboxes.push(hitbox);
}

// Main furnace zones
addComponentHitbox("hearth", 0, 0.95, 0, 1.65, 1.7);
addComponentHitbox("tuyere", 0, 1.55, 0, 2.15, 0.55);
addComponentHitbox("bosh", 0, 3.2, 0, 2.55, 2.0);
addComponentHitbox("belly", 0, 4.75, 0, 2.85, 1.1);
addComponentHitbox("stack", 0, 7.45, 0, 2.2, 3.7);
addComponentHitbox("throat", 0, 10.25, 0, 1.45, 0.9);

// Charging equipment
addComponentHitbox("charging", 0, 9.85, 0, 1.25, 0.35);

// Tapping outlets
addComponentHitbox(
    "tapping",
    Math.cos(0.4) * 2.05,
    0.65,
    Math.sin(0.4) * 2.05,
    0.48,
    0.65
);

addComponentHitbox(
    "slag",
    Math.cos(2.3) * 1.95,
    0.95,
    Math.sin(2.3) * 1.95,
    0.42,
    0.65
);


// ==================================================
// DYNAMIC COMPONENT HIGHLIGHT SYSTEM
// ==================================================

const highlightMeshes = {};
const highlightProfiles = {};

const highlightMaterial = new THREE.MeshStandardMaterial({
    color: 0xff9b42,
    emissive: 0xff5a16,
    emissiveIntensity: 1.15,
    transparent: true,
    opacity: 0.46,
    roughness: 0.42,
    metalness: 0.12,
    side: THREE.DoubleSide,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -1
});

// Interpolate the furnace profile at a specified height.
function radiusAtHeight(points, y) {
    for (let i = 0; i < points.length - 1; i++) {
        const a = points[i];
        const b = points[i + 1];

        if (y >= a[1] && y <= b[1]) {
            const t = (y - a[1]) / (b[1] - a[1]);
            return a[0] + (b[0] - a[0]) * t;
        }
    }

    return null;
}

// Extract an accurate profile segment between two heights.
function extractProfileSegment(points, yMin, yMax) {
    const segment = [];

    const lowerRadius = radiusAtHeight(points, yMin);
    const upperRadius = radiusAtHeight(points, yMax);

    if (lowerRadius === null || upperRadius === null) {
        console.warn("Invalid highlight profile:", yMin, yMax);
        return segment;
    }

    segment.push([lowerRadius + 0.025, yMin]);

    points.forEach(([radius, y]) => {
        if (y > yMin && y < yMax) {
            segment.push([radius + 0.025, y]);
        }
    });

    segment.push([upperRadius + 0.025, yMax]);

    return segment;
}

function addBandHighlight(id, yMin, yMax) {
    const segment = extractProfileSegment(profile, yMin, yMax);

    if (segment.length < 2) return;

    highlightProfiles[id] = segment;

    const geometry = new THREE.LatheGeometry(
        segment.map(([r, y]) => new THREE.Vector2(r, y)),
        96,
        0.25,
        Math.PI * 1.68
    );

    const mesh = new THREE.Mesh(
        geometry,
        highlightMaterial.clone()
    );

    mesh.visible = false;
    mesh.renderOrder = 10;
    mesh.userData.highlightId = id;

    furnaceGroup.add(mesh);
    highlightMeshes[id] = mesh;
}

function addRingHighlight(id, x, y, z, radius, tubeRadius, rotationY = 0) {
    const geometry = new THREE.TorusGeometry(
        radius,
        tubeRadius,
        16,
        96
    );

    const mesh = new THREE.Mesh(
        geometry,
        highlightMaterial.clone()
    );

    mesh.position.set(x, y, z);
    mesh.rotation.y = rotationY;
    mesh.visible = false;
    mesh.renderOrder = 11;
    mesh.userData.highlightId = id;

    furnaceGroup.add(mesh);
    highlightMeshes[id] = mesh;
}

// Main furnace zones
addBandHighlight("throat", 9.80, 10.00);
addBandHighlight("stack", 6.00, 9.80);
addBandHighlight("belly", 4.25, 6.00);
addBandHighlight("bosh", 2.25, 4.25);
addBandHighlight("hearth", 0.00, 1.25);

// Charging area
addRingHighlight(
    "charging",
    0, 9.95, 0,
    1.30, 0.075
);
highlightMeshes.charging.rotation.x = Math.PI / 2;

// Tuyere ring
addRingHighlight(
    "tuyere",
    0, 1.55, 0,
    2.16, 0.105
);
highlightMeshes.tuyere.rotation.x = Math.PI / 2;

// Local tapping and slag outlets
const tappingAngle = 0.4;
const slagAngle = 2.3;

addRingHighlight(
    "tapping",
    Math.cos(tappingAngle) * 2.05,
    0.65,
    Math.sin(tappingAngle) * 2.05,
    0.24,
    0.065,
    Math.PI / 2 - tappingAngle
);

addRingHighlight(
    "slag",
    Math.cos(slagAngle) * 1.95,
    0.95,
    Math.sin(slagAngle) * 1.95,
    0.20,
    0.055,
    Math.PI / 2 - slagAngle
);

function updateComponentHighlights(activeId) {
    Object.entries(highlightMeshes).forEach(([id, mesh]) => {
        mesh.visible = id === activeId;
    });
}

// ==================================================
// END DYNAMIC COMPONENT HIGHLIGHT SYSTEM
// ==================================================

// Raycasting
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();

let selectedComponent = null;
let hoveredComponent = null;

const componentPanel = document.getElementById("component-panel");
const mobileInspectBtn = document.getElementById("mobileInspectBtn");
const toggleComponentPanelBtn = document.getElementById("toggleComponentPanelBtn");

function setMobileComponentPanelOpen(open) {
    if (!componentPanel) return;
    if (window.innerWidth > 768) {
        componentPanel.classList.remove("mobile-collapsed");
        return;
    }
    componentPanel.classList.toggle("mobile-collapsed", !open);
    if (mobileInspectBtn) {
        mobileInspectBtn.classList.toggle("active", open);
    }
}

if (window.innerWidth <= 768) {
    setMobileComponentPanelOpen(false);
}

if (mobileInspectBtn) {
    mobileInspectBtn.addEventListener("click", () => {
        const isClosed = componentPanel.classList.contains("mobile-collapsed");
        setMobileComponentPanelOpen(isClosed);
    });
}

if (toggleComponentPanelBtn) {
    toggleComponentPanelBtn.addEventListener("click", () => {
        setMobileComponentPanelOpen(false);
    });
}

function selectComponent(id, fromUser = true) {
    const data = componentData[id];

    if (!data) return;

    selectedComponent = id;
    if (fromUser) {
        manualSelection = true;
    }

    document.getElementById("component-name").textContent = data.name;
    document.getElementById("component-zone").textContent = data.zone;
    document.getElementById("component-description").textContent = data.description;
    document.getElementById("component-function").textContent = data.function;
    document.getElementById("component-location").textContent = data.location || "Furnace axis.";
    document.getElementById("component-temperature").textContent = data.temperature;
    document.getElementById("component-relevance").textContent = data.relevance || "Process control.";
    document.getElementById("component-process").textContent = data.process;
    document.getElementById("component-reaction").textContent = data.reaction;
    document.getElementById("component-limitations").textContent =
        data.limitations || "Conceptual engineering illustration only.";

    componentPanel.style.borderColor = "#d6966e";

    if (fromUser && window.innerWidth <= 768) {
        setMobileComponentPanelOpen(true);
    }

    // Activate the matching 3D component highlight
    updateComponentHighlights(id);

    // Restore previous hitbox selection
    componentHitboxes.forEach((hitbox) => {
        hitbox.scale.set(1, 1, 1);
    });

    // Highlight selected hitbox
    const selectedHitbox = componentHitboxes.find(
        (hitbox) => hitbox.userData.componentId === id
    );

    if (selectedHitbox) {
        selectedHitbox.scale.set(1.06, 1.04, 1.06);
    }
}

function clearComponentSelection() {
    selectedComponent = null;
    manualSelection = false;

    document.getElementById("component-name").textContent = "Blast Furnace";
    document.getElementById("component-zone").textContent = "INTERACTIVE LEARNING MODE";
    document.getElementById("component-description").textContent =
        "Click a structural or process zone on the 3D furnace to examine its engineering role, physical location, and representative metallurgy.";
    document.getElementById("component-function").textContent =
        "Select any component on the 3D model to inspect its function.";
    document.getElementById("component-location").textContent =
        "Vertical shaft reactor from top throat down to lower hearth.";
    document.getElementById("component-temperature").textContent =
        "Graduated from top (~150 C) to hearth (~1500 C).";
    document.getElementById("component-relevance").textContent =
        "Determines burden permeability, gas utilization, and stable tapping.";
    document.getElementById("component-process").textContent =
        "Counter-current iron oxide reduction and smelting.";
    document.getElementById("component-reaction").textContent =
        "Fe2O3 + 3CO -> 2Fe + 3CO2 (illustrative)";
    document.getElementById("component-limitations").textContent =
        "Illustrative explanation only; not coupled to CFD or live furnace sensors.";

    componentHitboxes.forEach((hitbox) => {
        hitbox.scale.set(1, 1, 1);
    });

    updateComponentHighlights(null);

    componentPanel.style.borderColor = "rgba(193, 125, 84, 0.38)";
}

let manualSelection = false;
let pointerDownPos3d = { x: 0, y: 0 };

renderer.domElement.addEventListener("pointermove", (event) => {
    if (event.pointerType === "touch") return;
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects(componentHitboxes, false);
    hoveredComponent = hits.length > 0 ? hits[0].object.userData.componentId : null;
    renderer.domElement.style.cursor = hoveredComponent ? "pointer" : "grab";
});

renderer.domElement.addEventListener("pointerdown", (event) => {
    pointerDownPos3d = { x: event.clientX, y: event.clientY };
});

renderer.domElement.addEventListener("pointerup", (event) => {
    if (event.pointerType === "mouse" && event.button !== 0) return;
    const tapTolerance = event.pointerType === "touch" ? 12 : 6;
    if (Math.hypot(event.clientX - pointerDownPos3d.x, event.clientY - pointerDownPos3d.y) > tapTolerance) {
        return;
    }

    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;

    raycaster.setFromCamera(pointer, camera);

    const intersections = raycaster.intersectObjects(
        componentHitboxes,
        false
    );

    if (intersections.length > 0) {
        const id = intersections[0].object.userData.componentId;
        selectComponent(id, true);
    }
});

document.getElementById("clearSelectionBtn").addEventListener(
    "click",
    clearComponentSelection
);

// ==================================================
// END COMPONENT EXPLORER
// ==================================================


// ==================================================
// STAGED CONCEPTUAL OPERATION SEQUENCE (8 STAGES)
// ==================================================
const OPERATION_STAGES = [
    {
        title: "1. Raw Material Charging",
        desc: "Iron ore, coke, and limestone flux enter the top throat and distribute through the cone bell and rotating chute onto the upper stockline.",
        zoneId: "charging",
        showBurden: true,
        burdenMode: "charge",
        showBlast: false,
        showGas: false,
        showReduction: false,
        showDrip: false,
        emphasizePools: false,
        showTap: false
    },
    {
        title: "2. Burden Descent",
        desc: "Alternating solid layers of oxide burden and porous metallurgical coke settle gradually down the stack under gravity.",
        zoneId: "stack",
        showBurden: true,
        burdenMode: "descend",
        showBlast: false,
        showGas: false,
        showReduction: false,
        showDrip: false,
        emphasizePools: false,
        showTap: false
    },
    {
        title: "3. Hot Blast Injection",
        desc: "Preheated air blast streams around the annular bustle main and enters through twelve water-cooled tuyeres to ignite coke raceways.",
        zoneId: "tuyere",
        showBurden: true,
        burdenMode: "static",
        showBlast: true,
        showGas: false,
        showReduction: false,
        showDrip: false,
        emphasizePools: false,
        showTap: false
    },
    {
        title: "4. Gas Flow and Heat Exchange",
        desc: "Hot reducing gas (CO, H2, N2) rises counter-currently from the raceway zone toward the top uptakes, preheating the descending charge.",
        zoneId: "belly",
        showBurden: true,
        burdenMode: "descend",
        showBlast: true,
        showGas: true,
        showReduction: false,
        showDrip: false,
        emphasizePools: false,
        showTap: false
    },
    {
        title: "5. Reduction Zone",
        desc: "Between stack and belly (~450 to 1,000 C conceptual band), rising CO gas converts hematite and magnetite toward wustite and metallic iron.",
        zoneId: "stack",
        showBurden: true,
        burdenMode: "descend",
        showBlast: false,
        showGas: true,
        showReduction: true,
        showDrip: false,
        emphasizePools: false,
        showTap: false
    },
    {
        title: "6. Melting and Dripping",
        desc: "In the converging high-temperature bosh, metallic iron and gangue-flux phases soften, melt, and trickle downward through the coke bed.",
        zoneId: "bosh",
        showBurden: true,
        burdenMode: "descend",
        showBlast: true,
        showGas: true,
        showReduction: false,
        showDrip: true,
        emphasizePools: false,
        showTap: false
    },
    {
        title: "7. Slag and Hot Metal Accumulation",
        desc: "Inside the lower hearth crucible, immiscible liquid phases separate cleanly by density: molten slag floats over denser hot metal.",
        zoneId: "hearth",
        showBurden: false,
        burdenMode: "static",
        showBlast: false,
        showGas: false,
        showReduction: false,
        showDrip: true,
        emphasizePools: true,
        showTap: false
    },
    {
        title: "8. Tapping",
        desc: "Drilled tapholes drain molten hot metal and elevated silicate slag along refractory cast-house runners for steelmaking and slag handling.",
        zoneId: "tapping",
        showBurden: false,
        burdenMode: "static",
        showBlast: true,
        showGas: false,
        showReduction: false,
        showDrip: false,
        emphasizePools: true,
        showTap: true
    }
];

const prefersReducedMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

let currentStageIdx = 0;
let stagePlaying = false;
let stageAutoElapsed = 0;
const STAGE_HOLD_SECONDS = 4.5;

const stageCounterEl = document.getElementById("stage-counter");
const stageTitleEl = document.getElementById("stage-title");
const stageDescEl = document.getElementById("stage-desc");
const stageProgressFillEl = document.getElementById("stage-progress-fill");
const stagePillEls = Array.from(document.querySelectorAll(".stage-pill"));
const stagePlayBtn = document.getElementById("stagePlayBtn");
const stagePauseBtn = document.getElementById("stagePauseBtn");

function applyStage(idx, syncPanel = true) {
    currentStageIdx = ((idx % OPERATION_STAGES.length) + OPERATION_STAGES.length) % OPERATION_STAGES.length;
    stageAutoElapsed = 0;
    const stg = OPERATION_STAGES[currentStageIdx];

    stageCounterEl.textContent = `Stage ${currentStageIdx + 1} / ${OPERATION_STAGES.length}`;
    stageTitleEl.textContent = stg.title;
    stageDescEl.textContent = stg.desc;
    stageProgressFillEl.style.width = `${((currentStageIdx + 1) / OPERATION_STAGES.length) * 100}%`;

    stagePillEls.forEach((pill, i) => {
        pill.classList.toggle("active", i === currentStageIdx);
    });

    burdenMesh.visible = stg.showBurden;
    blastMesh.visible = stg.showBlast;
    gasMesh.visible = stg.showGas;
    reductionBandMesh.visible = stg.showReduction;
    dripMesh.visible = stg.showDrip;
    hotMetalRunnerStream.visible = stg.showTap;
    slagRunnerStream.visible = stg.showTap;

    if (syncPanel && !manualSelection && stg.zoneId) {
        updateComponentHighlights(stg.zoneId);
    }
}

function setStagePlaying(playing) {
    stagePlaying = playing && !prefersReducedMotion;
    stagePlayBtn.classList.toggle("active", stagePlaying);
    stagePauseBtn.classList.toggle("active", !stagePlaying);
}

stagePlayBtn.addEventListener("click", () => {
    setStagePlaying(true);
});

stagePauseBtn.addEventListener("click", () => {
    setStagePlaying(false);
});

document.getElementById("stagePrevBtn").addEventListener("click", () => {
    setStagePlaying(false);
    applyStage(currentStageIdx - 1, true);
});

document.getElementById("stageNextBtn").addEventListener("click", () => {
    setStagePlaying(false);
    applyStage(currentStageIdx + 1, true);
});

document.getElementById("stageResetBtn").addEventListener("click", () => {
    setStagePlaying(false);
    manualSelection = false;
    applyStage(0, false);
    updateComponentHighlights(selectedComponent);
});

stagePillEls.forEach((pill) => {
    pill.addEventListener("click", () => {
        const idx = Number(pill.getAttribute("data-stage"));
        setStagePlaying(false);
        applyStage(idx, true);
    });
});


// Cutaway control
let cutawayEnabled = true;

function updateCutaway() {
    const theta = cutawayEnabled ? Math.PI * 1.68 : Math.PI * 2;

    // Update only the original furnace shell and refractory lining.
    // Highlight meshes are handled separately below.
    [shell, lining].forEach((object) => {
        object.geometry.dispose();

        const sourceProfile = object === shell
            ? profile
            : liningProfile;

        object.geometry = new THREE.LatheGeometry(
            sourceProfile.map(([r, y]) => new THREE.Vector2(r, y)),
            96,
            0.25,
            theta
        );
    });

    // Keep selected component highlights synchronized with cutaway.
    Object.entries(highlightProfiles).forEach(([id, points]) => {
        const mesh = highlightMeshes[id];

        if (!mesh) return;

        mesh.geometry.dispose();

        mesh.geometry = new THREE.LatheGeometry(
            points.map(([r, y]) => new THREE.Vector2(r, y)),
            96,
            0.25,
            theta
        );
    });
}

document.getElementById("cutawayBtn").addEventListener("click", () => {
    cutawayEnabled = !cutawayEnabled;
    updateCutaway();

    document.getElementById("cutawayBtn")
        .classList.toggle("active", cutawayEnabled);
});

document.getElementById("rotateBtn").addEventListener("click", (event) => {
    controls.autoRotate = !controls.autoRotate;
    event.target.classList.toggle("active", controls.autoRotate);
});

document.getElementById("resetBtn").addEventListener("click", () => {
    camera.position.set(14.8, 9.6, 18.2);
    controls.target.copy(getDefaultCameraTarget());
    controls.update();
});

if (prefersReducedMotion) {
    controls.autoRotate = false;
    document.getElementById("rotateBtn").classList.remove("active");
}

// Animation loop
const clock = new THREE.Clock();
const instanceDummy = new THREE.Object3D();
let simElapsed = 0;

function animate() {
    requestAnimationFrame(animate);

    const dt = Math.min(clock.getDelta(), 0.05);
    simElapsed += dt;
    const stg = OPERATION_STAGES[currentStageIdx];

    if (stagePlaying) {
        stageAutoElapsed += dt;
        if (stageAutoElapsed >= STAGE_HOLD_SECONDS) {
            applyStage(currentStageIdx + 1, true);
        }
    }

    // Subtle bell & chute articulation on Stage 1 charging
    if (!prefersReducedMotion && stg.burdenMode === "charge") {
        chute.rotation.y = simElapsed * 1.4;
        bell.position.y = 9.86 - Math.abs(Math.sin(simElapsed * 1.6)) * 0.14;
    } else {
        bell.position.y = 9.9;
    }

    // Update conceptual burden spheres
    if (burdenMesh.visible) {
        for (let i = 0; i < BURDEN_N; i++) {
            const p = burdenData[i];
            if (!prefersReducedMotion && (stagePlaying || stg.burdenMode !== "static")) {
                const mult = stg.burdenMode === "charge" ? 1.5 : stg.burdenMode === "descend" ? 1.0 : 0.25;
                p.yFrac -= p.speed * dt * mult;
                if (p.yFrac < 0) p.yFrac += 1;
            }
            const yMin = stg.burdenMode === "charge" ? 7.3 : 2.9;
            const ySpan = stg.burdenMode === "charge" ? 3.2 : 6.7;
            const y = yMin + p.yFrac * ySpan;
            const r = sampleFurnaceInnerRadius(y) * p.rFrac;
            instanceDummy.position.set(Math.cos(p.angle) * r, y, Math.sin(p.angle) * r);
            instanceDummy.scale.setScalar(y < 3.6 ? 0.72 : 1.0);
            instanceDummy.updateMatrix();
            burdenMesh.setMatrixAt(i, instanceDummy.matrix);
        }
        burdenMesh.instanceMatrix.needsUpdate = true;
    }

    // Update hot blast jets
    if (blastMesh.visible) {
        for (let i = 0; i < BLAST_N; i++) {
            const b = blastData[i];
            if (!prefersReducedMotion) {
                b.phase = (b.phase + dt * 1.35) % 1;
            }
            const ang = (b.tuyereIdx / tuyereCount) * Math.PI * 2;
            const r = 2.45 - b.phase * 1.25;
            const y = tuyereY + (1 - b.phase) * 0.35;
            instanceDummy.position.set(Math.cos(ang) * r, y, Math.sin(ang) * r);
            instanceDummy.scale.setScalar(1.05 - b.phase * 0.35);
            instanceDummy.updateMatrix();
            blastMesh.setMatrixAt(i, instanceDummy.matrix);
        }
        blastMesh.instanceMatrix.needsUpdate = true;
    }

    // Update ascending reducing gases
    if (gasMesh.visible) {
        for (let i = 0; i < GAS_N; i++) {
            const g = gasData[i];
            if (!prefersReducedMotion) {
                g.yFrac = (g.yFrac + g.speed * dt) % 1;
            }
            const y = 1.65 + g.yFrac * 8.6;
            const r = sampleFurnaceInnerRadius(y) * g.rFrac;
            const rotAng = g.angle + simElapsed * 0.4;
            instanceDummy.position.set(Math.cos(rotAng) * r, y, Math.sin(rotAng) * r);
            instanceDummy.scale.setScalar(0.8 + Math.sin(g.yFrac * Math.PI) * 0.35);
            instanceDummy.updateMatrix();
            gasMesh.setMatrixAt(i, instanceDummy.matrix);
        }
        gasMesh.instanceMatrix.needsUpdate = true;
    }

    // Update molten bosh dripping droplets
    if (dripMesh.visible) {
        for (let i = 0; i < DRIP_N; i++) {
            const d = dripData[i];
            if (!prefersReducedMotion) {
                d.yFrac -= d.speed * dt;
                if (d.yFrac < 0) d.yFrac += 1;
            }
            const y = 0.95 + d.yFrac * 2.55;
            const r = sampleFurnaceInnerRadius(y) * d.rFrac;
            instanceDummy.position.set(Math.cos(d.angle) * r, y, Math.sin(d.angle) * r);
            instanceDummy.scale.setScalar(0.85);
            instanceDummy.updateMatrix();
            dripMesh.setMatrixAt(i, instanceDummy.matrix);
        }
        dripMesh.instanceMatrix.needsUpdate = true;
    }

    // Hearth & pool glow modulation
    const poolBoost = stg.emphasizePools ? 1.38 : 1.0;
    const glowWave = prefersReducedMotion ? 0 : Math.sin(simElapsed * 2.1) * 0.16;
    metalPool.material.emissiveIntensity = 1.15 * poolBoost + glowWave;
    slagPool.material.emissiveIntensity = 0.48 * poolBoost + glowWave * 0.6;
    hearthGlowLight.intensity = 1.65 * poolBoost + glowWave * 1.4;

    if (reductionBandMesh.visible) {
        reductionBandMesh.material.opacity = prefersReducedMotion
            ? 0.22
            : 0.18 + Math.sin(simElapsed * 2.6) * 0.06;
    }

    if (hotMetalRunnerStream.visible && !prefersReducedMotion) {
        hotMetalRunnerStream.scale.y = 0.92 + Math.sin(simElapsed * 9.0) * 0.14;
        slagRunnerStream.scale.y = 0.92 + Math.cos(simElapsed * 7.5) * 0.14;
    }

    // Subtle breathing glow on the selected component.
    Object.entries(highlightMeshes).forEach(([id, mesh]) => {
        if (mesh.visible) {
            const pulse = prefersReducedMotion ? 0 : Math.sin(simElapsed * 3.0);
            mesh.material.opacity = 0.36 + pulse * 0.06;
            mesh.material.emissiveIntensity = 1.0 + pulse * 0.18;
        }
    });

    controls.update();
    renderer.render(scene, camera);
}

animate();

// Responsive rendering & portrait FOV adaptation
const resizeObserver = new ResizeObserver(() => {
    const width = container.clientWidth;
    const height = container.clientHeight;
    if (width > 0 && height > 0) {
        const aspect = width / height;
        camera.aspect = aspect;
        camera.fov = computePortraitFov(aspect);
        camera.updateProjectionMatrix();
        renderer.setSize(width, height);
        renderer.render(scene, camera);
        if (window.innerWidth > 768 && componentPanel) {
            componentPanel.classList.remove("mobile-collapsed");
        }
    }
});

resizeObserver.observe(container);

// Clean initial view & Stage 1 ready
updateCutaway();
applyStage(0, false);
</script>
</body>
</html>
"""


def render_blast_furnace_3d(height: int = 780) -> None:
    """Render an illustrative interactive 3D blast furnace."""
    components.html(
        BLAST_FURNACE_HTML,
        height=height,
        scrolling=False,
    )

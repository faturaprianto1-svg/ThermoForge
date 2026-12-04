"""Interactive Three.js 5-zone facility and third-person researcher component."""

from __future__ import annotations

from typing import Any, Callable

import streamlit as st

_WORLD_HTML = """
<div id="bf-world-root">
  <canvas id="bf-world-canvas"></canvas>

  <div id="bf-hud-top-left">
    <div class="bf-eyebrow">ThermoForge V1 · Research Facility Simulator</div>
    <div id="bf-zone-banner">ZONE 03 · BLAST FURNACE</div>
    <div id="bf-zone-nav">
      <button type="button" class="bf-chip" data-zone="zone_01_raw_material_yard">01 Material Yard</button>
      <button type="button" class="bf-chip" data-zone="zone_02_charging_station">02 Charging</button>
      <button type="button" class="bf-chip active" data-zone="zone_03_blast_furnace">03 Furnace</button>
      <button type="button" class="bf-chip" data-zone="zone_04_research_lab">04 Lab</button>
      <button type="button" class="bf-chip" data-zone="zone_05_control_archive">05 Archive</button>
    </div>
    <div id="bf-smelt-hud" class="idle">
      <span id="bf-smelt-dot"></span>
      <span id="bf-smelt-label">FURNACE STANDBY</span>
      <span id="bf-smelt-meta">No active run</span>
    </div>
  </div>

  <div id="bf-hud-top-right">
    <button type="button" id="bf-cutaway-btn" class="bf-btn active" title="Toggle furnace cutaway (C)">Cutaway</button>
    <button type="button" id="bf-stage-btn" class="bf-btn" title="Toggle conceptual process animation">Process Flow: Off</button>
    <button type="button" id="bf-reset-btn" class="bf-btn" title="Return to main furnace apron">Reset Pose</button>
  </div>

  <div id="bf-prompt-wrap" class="hidden">
    <button type="button" id="bf-interact-btn">[E] INTERACT WITH EQUIPMENT</button>
  </div>

  <div id="bf-touch-controls">
    <div class="bf-pad-grid">
      <span></span>
      <button type="button" class="bf-pad-btn" data-key="KeyW" aria-label="Walk forward">W</button>
      <span></span>
      <button type="button" class="bf-pad-btn" data-key="KeyA" aria-label="Walk left">A</button>
      <button type="button" class="bf-pad-btn" data-key="KeyS" aria-label="Walk backward">S</button>
      <button type="button" class="bf-pad-btn" data-key="KeyD" aria-label="Walk right">D</button>
    </div>
    <div class="bf-touch-actions">
      <button type="button" class="bf-pad-btn wide" data-key="ShiftLeft">Sprint</button>
      <button type="button" class="bf-pad-btn wide" id="bf-touch-jump">Jump</button>
    </div>
  </div>

  <div id="bf-hud-bottom-left">
    <span>WASD Move · Shift Run · Space Jump · Drag / Click Look · Scroll Zoom · E Interact · C Cutaway</span>
  </div>

  <div id="bf-hud-bottom-right">
    <span id="bf-researcher-tag">RESEARCHER: GUEST</span>
    <span id="bf-coords-tag">X 0.0 · Z 10.5</span>
  </div>

  <div id="bf-fallback-msg" class="hidden" hidden></div>
</div>
"""

_WORLD_CSS = """
:host {
  display: block;
  width: 100%;
  box-sizing: border-box;
}

* {
  box-sizing: border-box;
}

#bf-world-root {
  position: relative;
  width: 100%;
  height: 680px;
  min-height: 600px;
  overflow: hidden;
  border-radius: 10px;
  border: 1px solid rgba(196, 154, 114, 0.24);
  background: radial-gradient(ellipse at 50% 42%, #201e1b 0%, #151412 58%, #10100f 100%);
  color: #efeae2;
  font-family: "EB Garamond", "Garamond", "Georgia", serif;
  user-select: none;
  box-shadow: 0 10px 28px rgba(6, 5, 4, 0.36);
}

#bf-world-canvas {
  display: block;
  width: 100%;
  height: 100%;
  outline: none;
  touch-action: none;
  cursor: grab;
}

#bf-world-canvas:active {
  cursor: grabbing;
}

#bf-hud-top-left {
  position: absolute;
  top: 12px;
  left: 14px;
  z-index: 8;
  display: flex;
  flex-direction: column;
  gap: 5px;
  max-width: calc(100% - 310px);
}

.bf-eyebrow {
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 1.45px;
  text-transform: uppercase;
  color: #c99a70;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.75);
}

#bf-zone-banner {
  display: inline-block;
  width: fit-content;
  padding: 5px 11px;
  border-radius: 6px;
  background: rgba(24, 22, 19, 0.90);
  border: 1px solid rgba(196, 154, 114, 0.30);
  border-left: 3px solid #b4835a;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.35px;
  color: #efeae2;
}

#bf-zone-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 2px;
}

.bf-chip,
.bf-btn,
#bf-interact-btn,
.bf-pad-btn {
  appearance: none;
  font-family: "EB Garamond", "Garamond", "Georgia", serif;
  border: 1px solid rgba(196, 154, 114, 0.28);
  background: rgba(28, 25, 22, 0.90);
  color: #efeae2;
  cursor: pointer;
  transition: background-color 140ms ease, border-color 140ms ease, transform 120ms ease;
}

.bf-chip {
  padding: 3.5px 9px;
  border-radius: 5px;
  font-size: 12px;
  font-weight: 600;
}

.bf-chip:hover,
.bf-btn:hover {
  background: rgba(45, 39, 33, 0.95);
  border-color: #c99a70;
}

.bf-chip.active,
.bf-btn.active {
  background: rgba(180, 131, 90, 0.28);
  border-color: #c99a70;
  color: #fff8ee;
}

#bf-smelt-hud {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  width: fit-content;
  margin-top: 2px;
  padding: 4px 10px;
  border-radius: 5px;
  background: rgba(20, 18, 16, 0.90);
  border: 1px solid rgba(196, 154, 114, 0.28);
  font-family: "JetBrains Mono", "IBM Plex Mono", monospace;
  font-size: 11px;
  color: #ddd2c3;
}

#bf-smelt-hud.running {
  border-color: rgba(240, 140, 58, 0.72);
  box-shadow: 0 0 12px rgba(240, 140, 58, 0.18);
}

#bf-smelt-hud.completed {
  border-color: rgba(114, 186, 128, 0.65);
}

#bf-smelt-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: #8c8276;
  flex-shrink: 0;
}

#bf-smelt-hud.running #bf-smelt-dot {
  background: #f08c3a;
  box-shadow: 0 0 8px #f08c3a;
}

#bf-smelt-hud.completed #bf-smelt-dot {
  background: #72ba80;
}

#bf-smelt-label {
  font-weight: 700;
  color: #f4dec1;
}

#bf-smelt-meta {
  color: #bdb4a7;
}

#bf-hud-top-right {
  position: absolute;
  top: 12px;
  right: 14px;
  z-index: 8;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  justify-content: flex-end;
}

.bf-btn {
  padding: 5px 10px;
  border-radius: 5px;
  font-size: 12.5px;
  font-weight: 600;
}

#bf-prompt-wrap {
  position: absolute;
  left: 50%;
  bottom: 48px;
  transform: translateX(-50%);
  z-index: 9;
  transition: opacity 150ms ease, transform 150ms ease;
}

#bf-prompt-wrap.hidden {
  opacity: 0;
  pointer-events: none;
  transform: translate(-50%, 6px);
}

#bf-interact-btn {
  padding: 8px 18px;
  border-radius: 7px;
  border: 1px solid #c99a70;
  background: rgba(24, 21, 18, 0.94);
  color: #efeae2;
  font-family: "JetBrains Mono", "IBM Plex Mono", monospace;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.6px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48);
}

#bf-interact-btn:hover {
  background: rgba(180, 131, 90, 0.32);
}

#bf-hud-bottom-left {
  position: absolute;
  left: 14px;
  bottom: 10px;
  z-index: 7;
  padding: 4px 10px;
  border-radius: 5px;
  background: rgba(20, 18, 16, 0.84);
  border: 1px solid rgba(196, 154, 114, 0.18);
  color: #bdb4a7;
  font-size: 12px;
  font-style: italic;
  pointer-events: none;
}

#bf-hud-bottom-right {
  position: absolute;
  right: 14px;
  bottom: 10px;
  z-index: 7;
  display: flex;
  gap: 10px;
  align-items: center;
  padding: 4px 10px;
  border-radius: 5px;
  background: rgba(20, 18, 16, 0.88);
  border: 1px solid rgba(196, 154, 114, 0.22);
  color: #c99a70;
  font-family: "JetBrains Mono", "IBM Plex Mono", monospace;
  font-size: 10.5px;
  pointer-events: none;
}

#bf-touch-controls {
  display: none;
}

#bf-fallback-msg {
  position: absolute;
  inset: 0;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  text-align: center;
  background: rgba(21, 20, 19, 0.94);
  color: #efeae2;
  font-size: 15px;
}

#bf-fallback-msg.hidden {
  display: none;
}

@media (max-width: 768px) {
  #bf-world-root {
    height: 510px;
    min-height: 460px;
  }

  #bf-hud-top-left {
    max-width: calc(100% - 20px);
    left: 10px;
    top: 8px;
  }

  #bf-hud-top-right {
    top: auto;
    right: 10px;
    bottom: 10px;
  }

  #bf-hud-bottom-left,
  #bf-hud-bottom-right {
    display: none;
  }

  #bf-prompt-wrap {
    bottom: 126px;
  }

  #bf-touch-controls {
    position: absolute;
    left: 10px;
    bottom: 10px;
    z-index: 8;
    display: flex;
    gap: 8px;
    align-items: flex-end;
  }

  .bf-pad-grid {
    display: grid;
    grid-template-columns: repeat(3, 34px);
    grid-template-rows: repeat(2, 34px);
    gap: 4px;
  }

  .bf-touch-actions {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .bf-pad-btn {
    border-radius: 5px;
    font-family: "JetBrains Mono", monospace;
    font-size: 11px;
    font-weight: 600;
    min-height: 34px;
    padding: 0 8px;
  }
}
"""

_WORLD_JS = r"""
let _cachedThreePromise = null;
function loadThree() {
  if (!_cachedThreePromise) {
    _cachedThreePromise = import("https://cdn.jsdelivr.net/npm/three@0.180.0/build/three.module.js");
  }
  return _cachedThreePromise;
}

function isTypingTarget(el) {
  if (!el) return false;
  const tag = (el.tagName || "").toUpperCase();
  if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return true;
  if (el.isContentEditable) return true;
  return false;
}

function wrapAngle(a) {
  let r = a;
  while (r > Math.PI) r -= Math.PI * 2;
  while (r < -Math.PI) r += Math.PI * 2;
  return r;
}

function lerpAngle(a, b, t) {
  return a + wrapAngle(b - a) * Math.min(1, Math.max(0, t));
}

function resolveFloorCollisions(x, z, radius, manifest) {
  const b = manifest.bounds;
  const minX = b.min_x + radius;
  const maxX = b.max_x - radius;
  const minZ = b.min_z + radius;
  const maxZ = b.max_z - radius;
  let px = Math.max(minX, Math.min(maxX, x));
  let pz = Math.max(minZ, Math.min(maxZ, z));

  for (const col of manifest.colliders) {
    if (col.shape === "circle") {
      const dx = px - col.x;
      const dz = pz - col.z;
      const minD = col.radius + radius;
      const d2 = dx * dx + dz * dz;
      if (d2 < minD * minD) {
        if (d2 < 1e-9) {
          pz = col.z + minD;
        } else {
          const d = Math.sqrt(d2);
          px = col.x + (dx / d) * minD;
          pz = col.z + (dz / d) * minD;
        }
      }
    } else if (col.shape === "box") {
      const cx = Math.max(col.x - col.half_x, Math.min(col.x + col.half_x, px));
      const cz = Math.max(col.z - col.half_z, Math.min(col.z + col.half_z, pz));
      const dx = px - cx;
      const dz = pz - cz;
      const d2 = dx * dx + dz * dz;
      if (d2 < radius * radius) {
        if (d2 > 1e-9) {
          const d = Math.sqrt(d2);
          px = cx + (dx / d) * radius;
          pz = cz + (dz / d) * radius;
        } else {
          const penX = (col.half_x + radius) - Math.abs(px - col.x);
          const penZ = (col.half_z + radius) - Math.abs(pz - col.z);
          if (penX < penZ) {
            px = col.x + (px >= col.x ? 1 : -1) * (col.half_x + radius);
          } else {
            pz = col.z + (pz >= col.z ? 1 : -1) * (col.half_z + radius);
          }
        }
      }
    }
  }

  return {
    x: Math.max(minX, Math.min(maxX, px)),
    z: Math.max(minZ, Math.min(maxZ, pz)),
  };
}

function buildResearcherRig(THREE, profile) {
  const group = new THREE.Group();

  const hatMat = new THREE.MeshStandardMaterial({
    color: profile.ppe_hard_hat_hex || 0xd2a24c,
    roughness: 0.35,
    metalness: 0.12,
  });
  const coatMat = new THREE.MeshStandardMaterial({
    color: profile.ppe_coat_hex || 0x38434e,
    roughness: 0.72,
    metalness: 0.08,
  });
  const trimMat = new THREE.MeshStandardMaterial({
    color: profile.ppe_trim_hex || 0xb4835a,
    roughness: 0.42,
    metalness: 0.35,
  });
  const pantMat = new THREE.MeshStandardMaterial({
    color: 0x22262b,
    roughness: 0.82,
    metalness: 0.05,
  });
  const bootMat = new THREE.MeshStandardMaterial({
    color: profile.ppe_boots_hex || 0x181614,
    roughness: 0.65,
    metalness: 0.15,
  });
  const skinMat = new THREE.MeshStandardMaterial({
    color: 0xd4ad8f,
    roughness: 0.62,
    metalness: 0.02,
  });
  const visorMat = new THREE.MeshStandardMaterial({
    color: 0x161c22,
    roughness: 0.18,
    metalness: 0.6,
  });

  const bodyRoot = new THREE.Group();
  group.add(bodyRoot);

  // Pelvis
  const pelvis = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.16, 0.22), pantMat);
  pelvis.position.y = 0.84;
  pelvis.castShadow = true;
  bodyRoot.add(pelvis);

  // Torso jacket (realistic proportions for 1.75m researcher)
  const torso = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.52, 0.25), coatMat);
  torso.position.y = 1.17;
  torso.castShadow = true;
  bodyRoot.add(torso);

  const safetyBand = new THREE.Mesh(new THREE.BoxGeometry(0.435, 0.06, 0.265), trimMat);
  safetyBand.position.y = 1.07;
  bodyRoot.add(safetyBand);

  const badge = new THREE.Mesh(
    new THREE.BoxGeometry(0.08, 0.10, 0.02),
    new THREE.MeshStandardMaterial({ color: 0xe2dcd0, roughness: 0.3 })
  );
  badge.position.set(0.11, 1.27, 0.13);
  bodyRoot.add(badge);

  // Neck + Head + Safety Glasses + Hard Hat
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.075, 0.10, 12), skinMat);
  neck.position.y = 1.46;
  bodyRoot.add(neck);

  const headGroup = new THREE.Group();
  headGroup.position.y = 1.59;
  bodyRoot.add(headGroup);

  const head = new THREE.Mesh(new THREE.SphereGeometry(0.125, 18, 16), skinMat);
  head.scale.set(0.92, 1.06, 0.96);
  head.castShadow = true;
  headGroup.add(head);

  const glasses = new THREE.Mesh(new THREE.BoxGeometry(0.19, 0.045, 0.06), visorMat);
  glasses.position.set(0, 0.015, 0.105);
  headGroup.add(glasses);

  const hatDome = new THREE.Mesh(
    new THREE.SphereGeometry(0.145, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.55),
    hatMat
  );
  hatDome.position.set(0, 0.045, 0);
  hatDome.castShadow = true;
  headGroup.add(hatDome);

  const hatBrim = new THREE.Mesh(new THREE.CylinderGeometry(0.155, 0.165, 0.018, 18), hatMat);
  hatBrim.position.set(0, 0.045, 0.02);
  hatBrim.scale.set(0.95, 1, 1.15);
  headGroup.add(hatBrim);

  const hatRidge = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.03, 0.22), hatMat);
  hatRidge.position.set(0, 0.18, 0);
  headGroup.add(hatRidge);

  function makeLeg(sideSign) {
    const hip = new THREE.Group();
    hip.position.set(sideSign * 0.11, 0.80, 0);
    const thigh = new THREE.Mesh(new THREE.CylinderGeometry(0.078, 0.068, 0.38, 12), pantMat);
    thigh.position.y = -0.19;
    thigh.castShadow = true;
    hip.add(thigh);

    const knee = new THREE.Group();
    knee.position.set(0, -0.38, 0);
    hip.add(knee);

    const shin = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.056, 0.34, 12), pantMat);
    shin.position.y = -0.17;
    shin.castShadow = true;
    knee.add(shin);

    const boot = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.10, 0.22), bootMat);
    boot.position.set(0, -0.37, 0.045);
    boot.castShadow = true;
    knee.add(boot);

    bodyRoot.add(hip);
    return { hip, knee };
  }

  function makeArm(sideSign) {
    const shoulder = new THREE.Group();
    shoulder.position.set(sideSign * 0.26, 1.38, 0);

    const upper = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.05, 0.28, 10), coatMat);
    upper.position.y = -0.14;
    upper.castShadow = true;
    shoulder.add(upper);

    const elbow = new THREE.Group();
    elbow.position.set(0, -0.28, 0);
    shoulder.add(elbow);

    const forearm = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.042, 0.25, 10), coatMat);
    forearm.position.y = -0.125;
    forearm.castShadow = true;
    elbow.add(forearm);

    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.049, 0.046, 0.04, 10), trimMat);
    cuff.position.y = -0.22;
    elbow.add(cuff);

    const glove = new THREE.Mesh(new THREE.SphereGeometry(0.046, 10, 10), bootMat);
    glove.position.y = -0.27;
    elbow.add(glove);

    bodyRoot.add(shoulder);
    return { shoulder, elbow };
  }

  const leftLeg = makeLeg(-1);
  const rightLeg = makeLeg(1);
  const leftArm = makeArm(-1);
  const rightArm = makeArm(1);

  const groundRing = new THREE.Mesh(
    new THREE.RingGeometry(0.36, 0.43, 32),
    new THREE.MeshBasicMaterial({
      color: 0xc99a70,
      transparent: true,
      opacity: 0.42,
      side: THREE.DoubleSide,
    })
  );
  groundRing.rotation.x = -Math.PI / 2;
  groundRing.position.y = 0.025;
  group.add(groundRing);

  return {
    group,
    bodyRoot,
    headGroup,
    leftLeg,
    rightLeg,
    leftArm,
    rightArm,
  };
}

function buildBlastFurnaceUnit(THREE) {
  const furnaceGroup = new THREE.Group();

  const steelMaterial = new THREE.MeshStandardMaterial({
    color: 0x6f7d8b,
    metalness: 0.84,
    roughness: 0.34,
    side: THREE.DoubleSide,
  });
  const refractoryMaterial = new THREE.MeshStandardMaterial({
    color: 0xa25b37,
    metalness: 0.14,
    roughness: 0.88,
    side: THREE.DoubleSide,
  });
  const darkMaterial = new THREE.MeshStandardMaterial({
    color: 0x252b33,
    metalness: 0.78,
    roughness: 0.44,
  });
  const copperMaterial = new THREE.MeshStandardMaterial({
    color: 0xc17d54,
    metalness: 0.82,
    roughness: 0.28,
  });
  const hotMetalMaterial = new THREE.MeshStandardMaterial({
    color: 0xf46020,
    emissive: 0xcf3608,
    emissiveIntensity: 1.15,
    roughness: 0.28,
  });
  const slagMaterial = new THREE.MeshStandardMaterial({
    color: 0xd9a857,
    emissive: 0x7b3d12,
    emissiveIntensity: 0.45,
    roughness: 0.44,
  });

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
    [1.25, 10.0],
  ];
  const liningProfile = profile.map(([r, y]) => [Math.max(r - 0.18, 0.2), y]);

  function sampleInnerRadius(y) {
    for (let i = 0; i < profile.length - 1; i++) {
      const [r0, y0] = profile[i];
      const [r1, y1] = profile[i + 1];
      if (y >= y0 && y <= y1) {
        const t = y1 === y0 ? 0 : (y - y0) / (y1 - y0);
        return Math.max(0.35, r0 + t * (r1 - r0) - 0.22);
      }
    }
    return 1.05;
  }

  function makeLathe(pts, mat, thetaLen) {
    const geom = new THREE.LatheGeometry(
      pts.map(([r, y]) => new THREE.Vector2(r, y)),
      72,
      0.25,
      thetaLen
    );
    const m = new THREE.Mesh(geom, mat);
    m.castShadow = true;
    m.receiveShadow = true;
    return m;
  }

  const shell = makeLathe(profile, steelMaterial, Math.PI * 1.68);
  const lining = makeLathe(liningProfile, refractoryMaterial, Math.PI * 1.68);
  furnaceGroup.add(shell);
  furnaceGroup.add(lining);

  function addRing(radius, y, tubeRadius = 0.075, mat = darkMaterial) {
    const m = new THREE.Mesh(new THREE.TorusGeometry(radius, tubeRadius, 12, 72), mat);
    m.rotation.x = Math.PI / 2;
    m.position.y = y;
    m.castShadow = true;
    furnaceGroup.add(m);
  }
  [
    [1.82, 0.5],
    [1.85, 1.6],
    [2.25, 2.75],
    [2.78, 4.3],
    [2.72, 5.2],
    [2.12, 7.2],
    [1.52, 9.4],
  ].forEach(([r, y]) => addRing(r, y));
  addRing(2.38, 2.75, 0.11, steelMaterial);

  for (let i = 0; i < 8; i++) {
    const ang = (i / 8) * Math.PI * 2 + 0.18;
    const rx = Math.cos(ang);
    const rz = Math.sin(ang);
    const colMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.14, 2.85, 12), darkMaterial);
    colMesh.position.set(rx * 2.55, 1.38, rz * 2.55);
    colMesh.castShadow = true;
    furnaceGroup.add(colMesh);

    const plinth = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.2, 14), darkMaterial);
    plinth.position.set(rx * 2.55, 0.05, rz * 2.55);
    furnaceGroup.add(plinth);
  }

  const bustleY = 2.08;
  const bustleRadius = 2.48;
  addRing(bustleRadius, bustleY, 0.22, copperMaterial);

  const tuyereY = 1.35;
  for (let i = 0; i < 12; i++) {
    const angle = (i / 12) * Math.PI * 2;
    const radial = new THREE.Vector3(Math.cos(angle), 0, Math.sin(angle));

    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.145, 0.85, 16), copperMaterial);
    pipe.position.set(radial.x * 1.95, tuyereY, radial.z * 1.95);
    pipe.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), radial);
    pipe.castShadow = true;
    furnaceGroup.add(pipe);

    const nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.095, 0.125, 0.26, 14), hotMetalMaterial);
    nozzle.position.set(radial.x * 1.55, tuyereY, radial.z * 1.55);
    nozzle.quaternion.copy(pipe.quaternion);
    furnaceGroup.add(nozzle);

    const startPt = new THREE.Vector3(radial.x * bustleRadius, bustleY, radial.z * bustleRadius);
    const endPt = new THREE.Vector3(radial.x * 2.26, tuyereY, radial.z * 2.26);
    const dropVec = new THREE.Vector3().subVectors(endPt, startPt);
    const dropPipe = new THREE.Mesh(
      new THREE.CylinderGeometry(0.075, 0.085, dropVec.length(), 12),
      copperMaterial
    );
    dropPipe.position.copy(startPt).addScaledVector(dropVec, 0.5);
    dropPipe.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dropVec.clone().normalize());
    furnaceGroup.add(dropPipe);
  }

  const metalPool = new THREE.Mesh(new THREE.CylinderGeometry(1.35, 1.35, 0.34, 48), hotMetalMaterial);
  metalPool.position.y = 0.54;
  furnaceGroup.add(metalPool);

  const slagPool = new THREE.Mesh(new THREE.CylinderGeometry(1.26, 1.26, 0.14, 48), slagMaterial);
  slagPool.position.y = 0.78;
  furnaceGroup.add(slagPool);

  function addTapOutlet(angle, y, length, radius, mat) {
    const radial = new THREE.Vector3(Math.cos(angle), 0, Math.sin(angle));
    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius * 1.15, length, 16), mat);
    pipe.position.set(radial.x * 1.75, y, radial.z * 1.75);
    pipe.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), radial);
    furnaceGroup.add(pipe);

    const trough = new THREE.Mesh(new THREE.BoxGeometry(radius * 2.1, 0.12, 1.35), darkMaterial);
    trough.position.set(radial.x * 2.45, y - 0.12, radial.z * 2.45);
    trough.rotation.y = Math.atan2(radial.x, radial.z);
    furnaceGroup.add(trough);

    const stream = new THREE.Mesh(new THREE.BoxGeometry(radius * 1.2, 0.06, 1.22), mat);
    stream.position.set(radial.x * 2.45, y - 0.05, radial.z * 2.45);
    stream.rotation.y = Math.atan2(radial.x, radial.z);
    stream.visible = false;
    furnaceGroup.add(stream);
    return stream;
  }

  const hotMetalStream = addTapOutlet(0.4, 0.65, 0.85, 0.13, hotMetalMaterial);
  const slagStream = addTapOutlet(2.3, 0.95, 0.65, 0.10, slagMaterial);

  const platform = new THREE.Mesh(new THREE.CylinderGeometry(1.75, 1.75, 0.18, 48), darkMaterial);
  platform.position.y = 9.95;
  furnaceGroup.add(platform);

  const throat = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 1.05, 0.65, 36, 1, true), steelMaterial);
  throat.position.y = 10.3;
  furnaceGroup.add(throat);

  const hopperFrame = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.52, 0.55, 28, 1, true), steelMaterial);
  hopperFrame.position.y = 10.9;
  furnaceGroup.add(hopperFrame);

  [-1, 1].forEach((xSign) => {
    const uptake = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 1.65, 14), steelMaterial);
    uptake.position.set(xSign * 1.1, 10.75, 0);
    uptake.rotation.z = xSign * -0.14;
    furnaceGroup.add(uptake);
  });

  const gasHeader = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 2.3, 14), darkMaterial);
  gasHeader.position.set(0, 11.55, 0);
  gasHeader.rotation.z = Math.PI / 2;
  furnaceGroup.add(gasHeader);

  const bleederStack = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.16, 0.85, 14), steelMaterial);
  bleederStack.position.set(0, 12.0, 0);
  furnaceGroup.add(bleederStack);

  const bell = new THREE.Mesh(new THREE.ConeGeometry(0.72, 0.55, 36), darkMaterial);
  bell.position.y = 9.9;
  furnaceGroup.add(bell);

  const chute = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.16, 1.15, 16), steelMaterial);
  chute.position.set(0.45, 10.45, 0);
  chute.rotation.z = -0.5;
  furnaceGroup.add(chute);

  // Hearth pedestal concrete base
  const plinth = new THREE.Mesh(
    new THREE.CylinderGeometry(3.25, 3.45, 0.28, 48),
    new THREE.MeshStandardMaterial({ color: 0x2a2f36, metalness: 0.35, roughness: 0.82 })
  );
  plinth.position.y = 0.02;
  plinth.receiveShadow = true;
  furnaceGroup.add(plinth);

  const hearthLight = new THREE.PointLight(0xe66824, 2.0, 12.0, 1.6);
  hearthLight.position.set(0, 1.25, 0.4);
  furnaceGroup.add(hearthLight);

  // Process particle stream instances
  const BURDEN_N = 72;
  const burdenMesh = new THREE.InstancedMesh(
    new THREE.DodecahedronGeometry(0.105, 0),
    new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.72, metalness: 0.18 }),
    BURDEN_N
  );
  const burdenData = [];
  const palette = [new THREE.Color(0x9f4e3c), new THREE.Color(0x363b42), new THREE.Color(0xb8ab90)];
  for (let i = 0; i < BURDEN_N; i++) {
    burdenMesh.setColorAt(i, palette[i % 3]);
    burdenData.push({
      yFrac: i / BURDEN_N,
      rFrac: 0.2 + ((i * 37) % 100) / 150,
      angle: (i * 2.39996) % (Math.PI * 2),
      speed: 0.14 + (i % 7) * 0.015,
    });
  }
  burdenMesh.instanceColor.needsUpdate = true;
  furnaceGroup.add(burdenMesh);

  const BLAST_N = 24;
  const blastMesh = new THREE.InstancedMesh(
    new THREE.SphereGeometry(0.08, 10, 10),
    new THREE.MeshBasicMaterial({ color: 0xf08c3a, transparent: true, opacity: 0.9 }),
    BLAST_N
  );
  const blastData = [];
  for (let i = 0; i < BLAST_N; i++) {
    blastData.push({ tuyereIdx: i % 12, phase: Math.floor(i / 12) / 2 });
  }
  furnaceGroup.add(blastMesh);

  const GAS_N = 48;
  const gasMesh = new THREE.InstancedMesh(
    new THREE.SphereGeometry(0.065, 8, 8),
    new THREE.MeshBasicMaterial({ color: 0x7d96af, transparent: true, opacity: 0.8 }),
    GAS_N
  );
  const gasData = [];
  for (let i = 0; i < GAS_N; i++) {
    gasData.push({
      yFrac: i / GAS_N,
      rFrac: 0.22 + ((i * 53) % 100) / 160,
      angle: (i * 1.91) % (Math.PI * 2),
      speed: 0.19 + (i % 5) * 0.025,
    });
  }
  furnaceGroup.add(gasMesh);

  const reductionBandMat = new THREE.MeshBasicMaterial({
    color: 0xe67e36,
    transparent: true,
    opacity: 0.24,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  const reductionBandMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(2.58, 2.52, 2.25, 48, 1, true, 0.25, Math.PI * 1.68),
    reductionBandMat
  );
  reductionBandMesh.position.y = 5.1;
  reductionBandMesh.visible = false;
  furnaceGroup.add(reductionBandMesh);

  const DRIP_N = 32;
  const dripMesh = new THREE.InstancedMesh(
    new THREE.SphereGeometry(0.052, 8, 8),
    new THREE.MeshBasicMaterial({ color: 0xff8c32 }),
    DRIP_N
  );
  const dripData = [];
  for (let i = 0; i < DRIP_N; i++) {
    dripData.push({
      phase: i / DRIP_N,
      rFrac: 0.25 + ((i * 29) % 70) / 110,
      angle: (i * 2.17) % (Math.PI * 2),
      speed: 0.72 + (i % 5) * 0.14,
    });
  }
  dripMesh.visible = false;
  furnaceGroup.add(dripMesh);

  function setCutaway(enabled) {
    const theta = enabled ? Math.PI * 1.68 : Math.PI * 2;
    [
      [shell, profile],
      [lining, liningProfile],
    ].forEach(([mesh, pts]) => {
      mesh.geometry.dispose();
      mesh.geometry = new THREE.LatheGeometry(
        pts.map(([r, y]) => new THREE.Vector2(r, y)),
        72,
        0.25,
        theta
      );
    });
    reductionBandMesh.geometry.dispose();
    reductionBandMesh.geometry = new THREE.CylinderGeometry(
      2.58,
      2.52,
      2.25,
      48,
      1,
      true,
      0.25,
      theta
    );
  }

  const dummy = new THREE.Object3D();
  function updateVisuals(dt, simElapsed, stageState, reducedMotion) {
    const st = stageState || {};
    const showBurden = st.show_burden !== false;
    const burdenMul = Number(st.burden_speed_mul ?? 0);
    const showBlast = Boolean(st.show_blast);
    const blastMul = Number(st.blast_speed_mul ?? 1);
    const showGas = Boolean(st.show_gas);
    const gasMul = Number(st.gas_speed_mul ?? 1);
    const showReduction = Boolean(st.show_reduction_band);
    const reductionIntensity = Number(st.reduction_intensity ?? 0);
    const showDrip = Boolean(st.show_drip);
    const showTap = Boolean(st.show_tap);
    const rotateChute = Boolean(st.rotate_chute);
    const bellPulse = Boolean(st.bell_pulse);
    const glowIntensity = Number(st.glow_intensity ?? 0.55);
    const hearthTarget = Number(st.hearth_light_intensity ?? 1.4);

    burdenMesh.visible = showBurden;
    blastMesh.visible = showBlast;
    gasMesh.visible = showGas;
    reductionBandMesh.visible = showReduction;
    dripMesh.visible = showDrip;
    hotMetalStream.visible = showTap;
    slagStream.visible = showTap;

    if (!reducedMotion && rotateChute) {
      chute.rotation.y = simElapsed * 1.45;
    }
    if (!reducedMotion && bellPulse) {
      bell.position.y = 9.86 - Math.abs(Math.sin(simElapsed * 1.5)) * 0.14;
    } else {
      bell.position.y = 9.9;
    }

    for (let i = 0; i < BURDEN_N; i++) {
      const p = burdenData[i];
      if (!reducedMotion && burdenMul > 0) {
        p.yFrac -= p.speed * burdenMul * dt;
        if (p.yFrac < 0) p.yFrac += 1;
      }
      const y = 3.0 + p.yFrac * 6.6;
      const r = sampleInnerRadius(y) * p.rFrac;
      dummy.position.set(Math.cos(p.angle) * r, y, Math.sin(p.angle) * r);
      dummy.scale.setScalar(y < 3.6 ? 0.72 : 1.0);
      dummy.updateMatrix();
      burdenMesh.setMatrixAt(i, dummy.matrix);
    }
    burdenMesh.instanceMatrix.needsUpdate = true;

    if (showBlast) {
      for (let i = 0; i < BLAST_N; i++) {
        const b = blastData[i];
        if (!reducedMotion) b.phase = (b.phase + dt * 1.35 * Math.max(0.2, blastMul)) % 1;
        const ang = (b.tuyereIdx / 12) * Math.PI * 2;
        const r = 2.45 - b.phase * 1.25;
        const y = tuyereY + (1 - b.phase) * 0.35;
        dummy.position.set(Math.cos(ang) * r, y, Math.sin(ang) * r);
        dummy.scale.setScalar(1.05 - b.phase * 0.35);
        dummy.updateMatrix();
        blastMesh.setMatrixAt(i, dummy.matrix);
      }
      blastMesh.instanceMatrix.needsUpdate = true;
    }

    if (showGas) {
      for (let i = 0; i < GAS_N; i++) {
        const g = gasData[i];
        if (!reducedMotion) g.yFrac = (g.yFrac + g.speed * Math.max(0.2, gasMul) * dt) % 1;
        const y = 1.65 + g.yFrac * 8.4;
        const r = sampleInnerRadius(y) * g.rFrac;
        const ang = g.angle + simElapsed * 0.35;
        dummy.position.set(Math.cos(ang) * r, y, Math.sin(ang) * r);
        dummy.scale.setScalar(0.8 + Math.sin(g.yFrac * Math.PI) * 0.35);
        dummy.updateMatrix();
        gasMesh.setMatrixAt(i, dummy.matrix);
      }
      gasMesh.instanceMatrix.needsUpdate = true;
    }

    if (showReduction) {
      const bandPulse = reducedMotion ? 0 : Math.sin(simElapsed * 2.6) * 0.05;
      reductionBandMat.opacity = Math.max(0.08, 0.26 * reductionIntensity + bandPulse);
    }

    if (showDrip) {
      for (let i = 0; i < DRIP_N; i++) {
        const d = dripData[i];
        if (!reducedMotion) d.phase = (d.phase + dt * d.speed) % 1;
        const y = 3.15 - d.phase * 2.25;
        const r = sampleInnerRadius(y) * d.rFrac * 0.82;
        dummy.position.set(Math.cos(d.angle) * r, y, Math.sin(d.angle) * r);
        dummy.scale.set(0.85, 1.35, 0.85);
        dummy.updateMatrix();
        dripMesh.setMatrixAt(i, dummy.matrix);
      }
      dripMesh.instanceMatrix.needsUpdate = true;
    }

    const wave = reducedMotion ? 0 : Math.sin(simElapsed * 2.0) * 0.14;
    hotMetalMaterial.emissiveIntensity = glowIntensity + wave;
    slagMaterial.emissiveIntensity = glowIntensity * 0.45 + wave * 0.5;
    hearthLight.intensity = hearthTarget + wave * 0.9;
  }

  return { group: furnaceGroup, setCutaway, updateVisuals };
}

function buildFacilityZones(THREE, manifest) {
  const facilityGroup = new THREE.Group();

  const floorMat = new THREE.MeshStandardMaterial({ color: 0x1c1f24, metalness: 0.22, roughness: 0.88 });
  const walkwayMat = new THREE.MeshStandardMaterial({ color: 0x262a31, metalness: 0.25, roughness: 0.78 });
  const trimCopperMat = new THREE.MeshStandardMaterial({ color: 0x9b6e49, metalness: 0.58, roughness: 0.48 });
  const steelFrameMat = new THREE.MeshStandardMaterial({ color: 0x3f4752, metalness: 0.74, roughness: 0.42 });
  const concreteMat = new THREE.MeshStandardMaterial({ color: 0x3b3e42, metalness: 0.1, roughness: 0.9 });
  const glassMat = new THREE.MeshStandardMaterial({
    color: 0x5c7285,
    transparent: true,
    opacity: 0.28,
    roughness: 0.18,
    metalness: 0.3,
  });

  // Main industrial slab floor
  const slab = new THREE.Mesh(new THREE.BoxGeometry(50, 0.3, 46), floorMat);
  slab.position.y = -0.15;
  slab.receiveShadow = true;
  facilityGroup.add(slab);

  const grid = new THREE.GridHelper(46, 46, 0x393f47, 0x22262b);
  grid.position.y = 0.01;
  facilityGroup.add(grid);

  // Connecting radial walkways from Furnace (0,0) to other 4 zones
  const walkwayTargets = [
    [-12.2, 9.5],
    [-10.2, -6.8],
    [12.4, 9.0],
    [11.2, -8.2],
    [4.8, 4.6],
  ];
  walkwayTargets.forEach(([tx, tz]) => {
    const len = Math.hypot(tx, tz);
    const ang = Math.atan2(tx, tz);
    const path = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.03, len), walkwayMat);
    path.position.set(tx * 0.5, 0.015, tz * 0.5);
    path.rotation.y = ang;
    path.receiveShadow = true;
    facilityGroup.add(path);

    [-1.08, 1.08].forEach((offset) => {
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.035, len), trimCopperMat);
      strip.position.set(
        tx * 0.5 + Math.cos(ang) * offset,
        0.018,
        tz * 0.5 - Math.sin(ang) * offset
      );
      strip.rotation.y = ang;
      facilityGroup.add(strip);
    });
  });

  // Compound perimeter safety guardrails
  const b = manifest.bounds;
  function addRailRun(x0, z0, x1, z1) {
    const len = Math.hypot(x1 - x0, z1 - z0);
    const ang = Math.atan2(x1 - x0, z1 - z0);
    const mx = (x0 + x1) * 0.5;
    const mz = (z0 + z1) * 0.5;
    [0.52, 0.98].forEach((h) => {
      const bar = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, len), steelFrameMat);
      bar.position.set(mx, h, mz);
      bar.rotation.y = ang;
      facilityGroup.add(bar);
    });
    const steps = Math.max(2, Math.round(len / 4));
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.045, 1.05, 8), steelFrameMat);
      post.position.set(x0 + (x1 - x0) * t, 0.525, z0 + (z1 - z0) * t);
      facilityGroup.add(post);
    }
  }
  addRailRun(b.min_x, b.min_z, b.max_x, b.min_z);
  addRailRun(b.min_x, b.max_z, b.max_x, b.max_z);
  addRailRun(b.min_x, b.min_z, b.min_x, b.max_z);
  addRailRun(b.max_x, b.min_z, b.max_x, b.max_z);

  // ZONE 01: RAW MATERIAL YARD (-16.4, 9.5) covered shelter & bulk material heaps
  const yardGroup = new THREE.Group();
  const bunkerWall = new THREE.Mesh(new THREE.BoxGeometry(3.5, 1.2, 11.1), concreteMat);
  bunkerWall.position.set(-16.4, 0.6, 9.5);
  bunkerWall.castShadow = true;
  bunkerWall.receiveShadow = true;
  yardGroup.add(bunkerWall);

  [
    { z: 5.5, color: 0x8f4635 },  // Hematite ore
    { z: 8.1, color: 0x383e47 },  // Magnetite / pellets
    { z: 10.7, color: 0x212327 }, // Metallurgical coke / coal
    { z: 13.3, color: 0xb4aa93 }, // Limestone / dolomite flux
  ].forEach(({ z, color }) => {
    const mound = new THREE.Mesh(
      new THREE.ConeGeometry(1.35, 1.15, 7),
      new THREE.MeshStandardMaterial({ color, roughness: 0.92, metalness: 0.08 })
    );
    mound.position.set(-15.5, 1.35, z);
    mound.castShadow = true;
    yardGroup.add(mound);
  });

  // Shelter roof & pillars
  [-17.8, -14.5].forEach((px) => {
    [4.4, 14.6].forEach((pz) => {
      const col = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 4.2, 10), steelFrameMat);
      col.position.set(px, 2.1, pz);
      col.castShadow = true;
      yardGroup.add(col);
    });
  });
  const roof = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.18, 11.4), steelFrameMat);
  roof.position.set(-16.15, 4.25, 9.5);
  roof.rotation.z = -0.08;
  roof.castShadow = true;
  yardGroup.add(roof);
  facilityGroup.add(yardGroup);

  // ZONE 02: CHARGING STATION (-13.8, -8.2) weigh hopper tower & inclined skip bridge to BF throat
  const chargeGroup = new THREE.Group();
  const hopperLegs = [
    [-15.4, -9.8],
    [-12.2, -9.8],
    [-15.4, -6.6],
    [-12.2, -6.6],
  ];
  hopperLegs.forEach(([lx, lz]) => {
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.24, 3.6, 0.24), steelFrameMat);
    leg.position.set(lx, 1.8, lz);
    leg.castShadow = true;
    chargeGroup.add(leg);
  });
  const weighBin = new THREE.Mesh(
    new THREE.CylinderGeometry(1.75, 0.72, 2.2, 8),
    new THREE.MeshStandardMaterial({ color: 0x5c6672, metalness: 0.75, roughness: 0.4 })
  );
  weighBin.position.set(-13.8, 3.6, -8.2);
  weighBin.castShadow = true;
  chargeGroup.add(weighBin);

  // Skip incline conveyor bridge linking Charging Hopper (-13.8, 2.8, -8.2) to BF top (-1.4, 10.6, -0.5)
  const skipStart = new THREE.Vector3(-13.2, 2.6, -7.8);
  const skipEnd = new THREE.Vector3(-1.35, 10.55, -0.4);
  const skipVec = new THREE.Vector3().subVectors(skipEnd, skipStart);
  const skipBridge = new THREE.Mesh(
    new THREE.BoxGeometry(0.92, 0.42, skipVec.length()),
    steelFrameMat
  );
  skipBridge.position.copy(skipStart).addScaledVector(skipVec, 0.5);
  skipBridge.lookAt(skipEnd);
  skipBridge.castShadow = true;
  chargeGroup.add(skipBridge);
  facilityGroup.add(chargeGroup);

  // ZONE 04: RESEARCH LABORATORY (15.6, 9.0) glass-and-steel analytical bay
  const labGroup = new THREE.Group();
  const labPad = new THREE.Mesh(new THREE.BoxGeometry(6.2, 0.14, 9.4), concreteMat);
  labPad.position.set(15.2, 0.07, 9.0);
  labPad.receiveShadow = true;
  labGroup.add(labPad);

  const labRoof = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.2, 9.6), steelFrameMat);
  labRoof.position.set(15.2, 3.7, 9.0);
  labRoof.castShadow = true;
  labGroup.add(labRoof);

  const backWall = new THREE.Mesh(new THREE.BoxGeometry(0.24, 3.6, 9.2), concreteMat);
  backWall.position.set(17.9, 1.8, 9.0);
  labGroup.add(backWall);

  [4.5, 13.5].forEach((wz) => {
    const glassSide = new THREE.Mesh(new THREE.BoxGeometry(5.6, 3.4, 0.08), glassMat);
    glassSide.position.set(15.1, 1.75, wz);
    labGroup.add(glassSide);
  });

  // Interior analytical instruments desk
  const bench = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.95, 6.2), steelFrameMat);
  bench.position.set(16.1, 0.55, 9.0);
  bench.castShadow = true;
  labGroup.add(bench);

  const xrfUnit = new THREE.Mesh(
    new THREE.BoxGeometry(0.75, 0.65, 1.1),
    new THREE.MeshStandardMaterial({ color: 0x7d8b97, metalness: 0.45, roughness: 0.35 })
  );
  xrfUnit.position.set(16.1, 1.35, 7.6);
  labGroup.add(xrfUnit);

  const scopeBase = new THREE.Mesh(
    new THREE.CylinderGeometry(0.22, 0.28, 0.55, 12),
    trimCopperMat
  );
  scopeBase.position.set(16.1, 1.3, 10.3);
  labGroup.add(scopeBase);

  const labLight = new THREE.PointLight(0xffe6c9, 1.5, 10, 1.8);
  labLight.position.set(15.2, 3.3, 9.0);
  labGroup.add(labLight);
  facilityGroup.add(labGroup);

  // ZONE 05: CONTROL & ARCHIVE CENTER (14.6, -9.2)
  const archGroup = new THREE.Group();
  const archPad = new THREE.Mesh(new THREE.BoxGeometry(6.0, 0.14, 8.2), concreteMat);
  archPad.position.set(14.0, 0.07, -8.8);
  archPad.receiveShadow = true;
  archGroup.add(archPad);

  const archRoof = new THREE.Mesh(new THREE.BoxGeometry(6.2, 0.2, 8.4), steelFrameMat);
  archRoof.position.set(14.0, 3.55, -8.8);
  archRoof.castShadow = true;
  archGroup.add(archRoof);

  const rackBank = new THREE.Mesh(new THREE.BoxGeometry(1.2, 2.35, 6.4), steelFrameMat);
  rackBank.position.set(15.4, 1.25, -9.2);
  rackBank.castShadow = true;
  archGroup.add(rackBank);

  [-10.6, -9.2, -7.8].forEach((sz) => {
    const monitor = new THREE.Mesh(
      new THREE.BoxGeometry(0.08, 0.72, 1.15),
      new THREE.MeshStandardMaterial({
        color: 0x26323a,
        emissive: 0x5c7c66,
        emissiveIntensity: 0.38,
        roughness: 0.25,
      })
    );
    monitor.position.set(14.76, 1.82, sz);
    archGroup.add(monitor);
  });

  const archLight = new THREE.PointLight(0xdbe8df, 1.2, 10, 1.8);
  archLight.position.set(13.8, 3.1, -8.8);
  archGroup.add(archLight);
  facilityGroup.add(archGroup);

  // Interactive Lectern Pedestals & Floor Rings for all 5 Interactables
  const interactVisuals = [];
  manifest.interactables.forEach((item) => {
    const base = new THREE.Mesh(new THREE.BoxGeometry(0.75, 1.05, 0.55), steelFrameMat);
    base.position.set(item.x, 0.525, item.z);
    base.lookAt(0, 0.525, 0);
    base.castShadow = true;
    facilityGroup.add(base);

    const screen = new THREE.Mesh(
      new THREE.BoxGeometry(0.55, 0.34, 0.05),
      new THREE.MeshStandardMaterial({
        color: 0x1e2429,
        emissive: 0xb4835a,
        emissiveIntensity: 0.55,
      })
    );
    screen.position.set(item.x, 1.16, item.z);
    screen.lookAt(0, 1.45, 0);
    facilityGroup.add(screen);

    const ringMat = new THREE.MeshBasicMaterial({
      color: 0xc99a70,
      transparent: true,
      opacity: 0.28,
      side: THREE.DoubleSide,
    });
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(item.interact_radius_m - 0.14, item.interact_radius_m, 40),
      ringMat
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(item.x, 0.032, item.z);
    facilityGroup.add(ring);

    interactVisuals.push({ item, ring, ringMat, screen });
  });

  // Four Yard Mast Lamps
  [
    [-20, -18],
    [20, -18],
    [-20, 18],
    [20, 18],
  ].forEach(([lx, lz]) => {
    const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.15, 7.6, 10), steelFrameMat);
    mast.position.set(lx, 3.8, lz);
    facilityGroup.add(mast);

    const head = new THREE.Mesh(
      new THREE.BoxGeometry(0.55, 0.2, 0.55),
      new THREE.MeshStandardMaterial({ color: 0xf4dec1, emissive: 0xdca56c, emissiveIntensity: 0.85 })
    );
    head.position.set(lx, 7.65, lz);
    facilityGroup.add(head);
  });

  return { facilityGroup, interactVisuals };
}

function mountWorld(parentElement, initialData, setTriggerValue, setStateValue) {
  const root = parentElement.querySelector("#bf-world-root");
  const canvas = parentElement.querySelector("#bf-world-canvas");
  const zoneBannerEl = parentElement.querySelector("#bf-zone-banner");
  const promptWrapEl = parentElement.querySelector("#bf-prompt-wrap");
  const interactBtnEl = parentElement.querySelector("#bf-interact-btn");
  const cutawayBtnEl = parentElement.querySelector("#bf-cutaway-btn");
  const stageBtnEl = parentElement.querySelector("#bf-stage-btn");
  const resetBtnEl = parentElement.querySelector("#bf-reset-btn");
  const researcherTagEl = parentElement.querySelector("#bf-researcher-tag");
  const coordsTagEl = parentElement.querySelector("#bf-coords-tag");
  const smeltHudEl = parentElement.querySelector("#bf-smelt-hud");
  const smeltLabelEl = parentElement.querySelector("#bf-smelt-label");
  const smeltMetaEl = parentElement.querySelector("#bf-smelt-meta");
  const fallbackEl = parentElement.querySelector("#bf-fallback-msg");
  const zoneChips = Array.from(parentElement.querySelectorAll(".bf-chip"));
  const touchButtons = Array.from(parentElement.querySelectorAll(".bf-pad-btn[data-key]"));
  const touchJumpBtn = parentElement.querySelector("#bf-touch-jump");

  let latestData = initialData;
  let triggerFn = setTriggerValue;
  let stateFn = setStateValue;
  let destroyed = false;
  let animFrameId = null;
  let renderer = null;
  let resizeObserver = null;

  const manifest = initialData.world;
  const researcherCfg = initialData.researcher;
  const profile = researcherCfg.profile;

  const player = {
    x: researcherCfg.pose.x,
    y: researcherCfg.pose.y,
    z: researcherCfg.pose.z,
    vy: 0,
    onGround: true,
    yaw: researcherCfg.pose.yaw_rad,
    camYaw: researcherCfg.pose.yaw_rad,
    camPitch: 0.22,
    camDist: 7.4,
    walkCycle: 0,
    speed: 0,
    animState: "idle",
  };

  let cutawayEnabled = true;
  let processFlowEnabled = false;
  let activeTeleportSeq = Number(initialData.teleport_seq || 0);
  let interactSeq = 0;
  let nearestInteractable = null;

  const keysDown = new Set();
  let isDragging = false;
  let lastPointerX = 0;
  let lastPointerY = 0;

  if (researcherTagEl) {
    researcherTagEl.textContent = `RESEARCHER: ${(researcherCfg.display_name || "GUEST").toUpperCase()}`;
  }

  function resolveStageVisualState() {
    const sv = latestData?.smelting_visual || {};
    if (sv.active_mode === "running") {
      return sv;
    }
    if (processFlowEnabled) {
      return {
        show_burden: true,
        burden_speed_mul: 1.0,
        rotate_chute: true,
        bell_pulse: true,
        show_blast: true,
        blast_speed_mul: 1.2,
        show_gas: true,
        gas_speed_mul: 1.15,
        show_reduction_band: true,
        reduction_intensity: 0.75,
        show_drip: true,
        show_tap: true,
        glow_intensity: 1.48,
        hearth_light_intensity: 2.8,
      };
    }
    return sv;
  }

  function syncSmeltHud() {
    const sv = latestData?.smelting_visual || {};
    const mode = sv.active_mode || "standby";
    if (smeltHudEl) {
      smeltHudEl.classList.remove("idle", "running", "completed");
      smeltHudEl.classList.add(mode === "running" ? "running" : mode === "completed" ? "completed" : "idle");
    }
    if (smeltLabelEl) {
      if (mode === "running") {
        smeltLabelEl.textContent = `${String(sv.stage_label || "RUNNING").toUpperCase()} (${Number(sv.progress_pct || 0).toFixed(1)}%)`;
      } else if (mode === "completed") {
        smeltLabelEl.textContent = "SMELTING COMPLETE";
      } else {
        smeltLabelEl.textContent = "FURNACE STANDBY";
      }
    }
    if (smeltMetaEl) {
      if (mode === "running") {
        smeltMetaEl.textContent = `~${Number(sv.indicative_temp_c || 25).toFixed(0)} C · ${sv.remaining_mmss || "60:00"} left`;
      } else if (mode === "completed") {
        smeltMetaEl.textContent = "Product Ready · Phase 4 Claim Next";
      } else {
        smeltMetaEl.textContent = sv.stage_label || "Stage a batch in Zone 02";
      }
    }
    if (stageBtnEl) {
      if (mode === "running") {
        stageBtnEl.classList.add("active");
        stageBtnEl.textContent = `Live: ${String(sv.stage_code || "RUN")}`;
        stageBtnEl.disabled = true;
      } else {
        stageBtnEl.disabled = false;
        stageBtnEl.classList.toggle("active", processFlowEnabled);
        stageBtnEl.textContent = processFlowEnabled ? "Process Flow: On" : "Process Flow: Off";
      }
    }
  }
  syncSmeltHud();

  function findZoneForPosition(x, z) {
    let best = manifest.zones[2];
    let bestD = Infinity;
    for (const zone of manifest.zones) {
      const d = Math.hypot(x - zone.center_x, z - zone.center_z);
      if (d < bestD) {
        bestD = d;
        best = zone;
      }
    }
    return best;
  }

  function emitInteract(item) {
    if (!item || !triggerFn) return;
    if (document.pointerLockElement === canvas && document.exitPointerLock) {
      try {
        document.exitPointerLock();
      } catch (_err) {}
    }
    interactSeq += 1;
    triggerFn("interact", {
      interactable_id: item.interactable_id,
      zone_id: item.zone_id,
      title: item.title,
      action_type: item.action_type,
      prompt_text: item.prompt_text,
      seq: interactSeq,
      pose: {
        x: Number(player.x.toFixed(2)),
        y: Number(player.y.toFixed(2)),
        z: Number(player.z.toFixed(2)),
        yaw_rad: Number(player.yaw.toFixed(3)),
      },
    });
  }

  function teleportToZone(zoneId) {
    const zObj = manifest.zones.find((z) => z.zone_id === zoneId);
    if (!zObj) return;
    const resolved = resolveFloorCollisions(zObj.spawn_x, zObj.spawn_z, profile.collider_radius_m, manifest);
    player.x = resolved.x;
    player.z = resolved.z;
    player.y = 0;
    player.vy = 0;
    player.onGround = true;
    player.yaw = zObj.spawn_yaw_rad;
    player.camYaw = zObj.spawn_yaw_rad;
    keysDown.clear();
  }

  const onKeyDown = (e) => {
    if (isTypingTarget(document.activeElement) || isTypingTarget(e.target)) {
      return;
    }
    const code = e.code;
    if (["KeyW", "KeyA", "KeyS", "KeyD", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "ShiftLeft", "ShiftRight"].includes(code)) {
      keysDown.add(code);
    }
    if (code === "Space" && player.onGround) {
      e.preventDefault();
      e.stopPropagation();
      player.vy = profile.jump_velocity_mps;
      player.onGround = false;
    }
    if (code === "KeyE" && !e.repeat && nearestInteractable) {
      e.preventDefault();
      e.stopPropagation();
      emitInteract(nearestInteractable);
    }
    if (code === "KeyC" && !e.repeat) {
      e.preventDefault();
      e.stopPropagation();
      if (e.stopImmediatePropagation) e.stopImmediatePropagation();
      cutawayEnabled = !cutawayEnabled;
      if (cutawayBtnEl) cutawayBtnEl.classList.toggle("active", cutawayEnabled);
      if (furnaceUnitRef) furnaceUnitRef.setCutaway(cutawayEnabled);
    }
  };

  const onKeyUp = (e) => {
    keysDown.delete(e.code);
  };

  const onWindowBlur = () => {
    keysDown.clear();
    isDragging = false;
  };

  let furnaceUnitRef = null;

  const onPointerDown = (e) => {
    isDragging = true;
    lastPointerX = e.clientX;
    lastPointerY = e.clientY;
    if (canvas && canvas.focus) canvas.focus();
  };

  const onPointerMove = (e) => {
    if (document.pointerLockElement === canvas) {
      player.camYaw -= e.movementX * 0.0032;
      player.camPitch = Math.max(0.06, Math.min(1.05, player.camPitch + e.movementY * 0.0028));
      return;
    }
    if (!isDragging) return;
    const dx = e.clientX - lastPointerX;
    const dy = e.clientY - lastPointerY;
    lastPointerX = e.clientX;
    lastPointerY = e.clientY;
    player.camYaw -= dx * 0.0052;
    player.camPitch = Math.max(0.06, Math.min(1.05, player.camPitch + dy * 0.0044));
  };

  const onPointerUp = () => {
    isDragging = false;
  };

  const onWheel = (e) => {
    e.preventDefault();
    player.camDist = Math.max(3.6, Math.min(13.5, player.camDist + e.deltaY * 0.004));
  };

  window.addEventListener("keydown", onKeyDown, true);
  window.addEventListener("keyup", onKeyUp);
  window.addEventListener("blur", onWindowBlur);
  canvas.addEventListener("pointerdown", onPointerDown);
  window.addEventListener("pointermove", onPointerMove);
  window.addEventListener("pointerup", onPointerUp);
  canvas.addEventListener("wheel", onWheel, { passive: false });

  if (interactBtnEl) {
    interactBtnEl.addEventListener("click", () => {
      if (nearestInteractable) emitInteract(nearestInteractable);
    });
  }

  if (cutawayBtnEl) {
    cutawayBtnEl.addEventListener("click", () => {
      cutawayEnabled = !cutawayEnabled;
      cutawayBtnEl.classList.toggle("active", cutawayEnabled);
      if (furnaceUnitRef) furnaceUnitRef.setCutaway(cutawayEnabled);
    });
  }

  if (stageBtnEl) {
    stageBtnEl.addEventListener("click", () => {
      processFlowEnabled = !processFlowEnabled;
      stageBtnEl.classList.toggle("active", processFlowEnabled);
      stageBtnEl.textContent = processFlowEnabled ? "Process Flow: On" : "Process Flow: Off";
    });
  }

  if (resetBtnEl) {
    resetBtnEl.addEventListener("click", () => teleportToZone("zone_03_blast_furnace"));
  }

  zoneChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const zId = chip.getAttribute("data-zone");
      if (zId) teleportToZone(zId);
    });
  });

  touchButtons.forEach((btn) => {
    const keyCode = btn.getAttribute("data-key");
    if (!keyCode) return;
    btn.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (keyCode === "ShiftLeft") {
        if (keysDown.has(keyCode)) keysDown.delete(keyCode);
        else keysDown.add(keyCode);
        btn.classList.toggle("active", keysDown.has(keyCode));
      } else {
        keysDown.add(keyCode);
      }
    });
    if (keyCode !== "ShiftLeft") {
      ["pointerup", "pointercancel", "pointerleave"].forEach((evName) => {
        btn.addEventListener(evName, () => keysDown.delete(keyCode));
      });
    }
  });

  if (touchJumpBtn) {
    touchJumpBtn.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (player.onGround) {
        player.vy = profile.jump_velocity_mps;
        player.onGround = false;
      }
    });
  }

  loadThree()
    .then((THREE) => {
      if (destroyed) return;

      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0x15181d);
      scene.fog = new THREE.Fog(0x15181d, 26, 62);

      const width = root.clientWidth || 960;
      const height = root.clientHeight || 680;
      const camera = new THREE.PerspectiveCamera(52, width / height, 0.1, 130);

      try {
        renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
      } catch (err) {
        if (fallbackEl) {
          fallbackEl.classList.remove("hidden");
          fallbackEl.textContent = "WebGL context unavailable in this browser environment.";
        }
        return;
      }

      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(width, height, false);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.15;

      // Natural industrial lighting
      scene.add(new THREE.HemisphereLight(0xd2dde8, 0x2a2018, 1.65));
      const keyLight = new THREE.DirectionalLight(0xffe1c2, 2.45);
      keyLight.position.set(16, 26, 18);
      keyLight.castShadow = true;
      keyLight.shadow.mapSize.set(2048, 2048);
      keyLight.shadow.camera.near = 2;
      keyLight.shadow.camera.far = 75;
      keyLight.shadow.camera.left = -28;
      keyLight.shadow.camera.right = 28;
      keyLight.shadow.camera.top = 28;
      keyLight.shadow.camera.bottom = -28;
      scene.add(keyLight);

      const fillLight = new THREE.DirectionalLight(0x88a8c7, 1.05);
      fillLight.position.set(-18, 14, -14);
      scene.add(fillLight);

      const { facilityGroup, interactVisuals } = buildFacilityZones(THREE, manifest);
      scene.add(facilityGroup);

      const furnace = buildBlastFurnaceUnit(THREE);
      furnaceUnitRef = furnace;
      furnace.setCutaway(cutawayEnabled);
      scene.add(furnace.group);

      const rig = buildResearcherRig(THREE, profile);
      scene.add(rig.group);

      const prefersReducedMotion = window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      const camTarget = new THREE.Vector3();
      const desiredCamPos = new THREE.Vector3();
      let lastTime = performance.now();
      let simElapsed = 0;

      function updateRigAnimation(dt) {
        rig.group.position.set(player.x, player.y, player.z);
        rig.group.rotation.y = player.yaw;

        if (!player.onGround) {
          player.animState = "jump";
          rig.leftLeg.hip.rotation.x = -0.35;
          rig.leftLeg.knee.rotation.x = 0.55;
          rig.rightLeg.hip.rotation.x = 0.25;
          rig.rightLeg.knee.rotation.x = 0.35;
          rig.leftArm.shoulder.rotation.x = -0.45;
          rig.rightArm.shoulder.rotation.x = -0.45;
          rig.bodyRoot.position.y = 0;
          return;
        }

        if (player.speed > 0.12) {
          const isRunning = player.speed > (profile.walk_speed_mps + profile.run_speed_mps) * 0.5;
          player.animState = isRunning ? "run" : "walk";
          const strideRate = isRunning ? 3.2 : 2.5;
          player.walkCycle += dt * player.speed * strideRate;
          const swingAmp = isRunning ? 0.72 : 0.48;
          const phase = Math.sin(player.walkCycle);
          const absCos = Math.abs(Math.cos(player.walkCycle));

          rig.leftLeg.hip.rotation.x = phase * swingAmp;
          rig.rightLeg.hip.rotation.x = -phase * swingAmp;
          rig.leftLeg.knee.rotation.x = Math.max(0, -phase) * (isRunning ? 0.75 : 0.42);
          rig.rightLeg.knee.rotation.x = Math.max(0, phase) * (isRunning ? 0.75 : 0.42);

          rig.leftArm.shoulder.rotation.x = -phase * swingAmp * 0.85;
          rig.rightArm.shoulder.rotation.x = phase * swingAmp * 0.85;
          rig.leftArm.elbow.rotation.x = -0.32;
          rig.rightArm.elbow.rotation.x = -0.32;
          rig.bodyRoot.position.y = absCos * (isRunning ? 0.055 : 0.028);
          rig.bodyRoot.rotation.x = isRunning ? 0.09 : 0.03;
        } else {
          player.animState = "idle";
          const idleBreath = prefersReducedMotion ? 0 : Math.sin(simElapsed * 1.8) * 0.012;
          rig.leftLeg.hip.rotation.x = 0;
          rig.rightLeg.hip.rotation.x = 0;
          rig.leftLeg.knee.rotation.x = 0;
          rig.rightLeg.knee.rotation.x = 0;
          rig.leftArm.shoulder.rotation.x = 0;
          rig.rightArm.shoulder.rotation.x = 0;
          rig.leftArm.elbow.rotation.x = -0.08;
          rig.rightArm.elbow.rotation.x = -0.08;
          rig.bodyRoot.position.y = idleBreath;
          rig.bodyRoot.rotation.x = 0;
        }
      }

      function animate(now) {
        if (destroyed) return;
        animFrameId = requestAnimationFrame(animate);

        const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
        lastTime = now;
        simElapsed += dt;

        // Input vector relative to camera yaw
        let inForward = 0;
        let inRight = 0;
        if (keysDown.has("KeyW") || keysDown.has("ArrowUp")) inForward += 1;
        if (keysDown.has("KeyS") || keysDown.has("ArrowDown")) inForward -= 1;
        if (keysDown.has("KeyD") || keysDown.has("ArrowRight")) inRight += 1;
        if (keysDown.has("KeyA") || keysDown.has("ArrowLeft")) inRight -= 1;

        const len = Math.hypot(inForward, inRight);
        if (len > 0) {
          const nf = inForward / len;
          const nr = inRight / len;
          const sprinting = keysDown.has("ShiftLeft") || keysDown.has("ShiftRight");
          const moveSpeed = sprinting ? profile.run_speed_mps : profile.walk_speed_mps;

          // Forward direction vector in XZ from camera look (pointing away from camera behind player)
          const fwdX = -Math.sin(player.camYaw);
          const fwdZ = -Math.cos(player.camYaw);
          const rightX = Math.cos(player.camYaw);
          const rightZ = -Math.sin(player.camYaw);

          const dirX = fwdX * nf + rightX * nr;
          const dirZ = fwdZ * nf + rightZ * nr;
          const nextPos = resolveFloorCollisions(
            player.x + dirX * moveSpeed * dt,
            player.z + dirZ * moveSpeed * dt,
            profile.collider_radius_m,
            manifest
          );
          player.x = nextPos.x;
          player.z = nextPos.z;
          player.speed = moveSpeed;

          const targetYaw = Math.atan2(dirX, dirZ);
          player.yaw = lerpAngle(player.yaw, targetYaw, dt * 12);
        } else {
          player.speed = 0;
        }

        // Vertical jump physics
        if (!player.onGround) {
          player.vy -= profile.gravity_mps2 * dt;
          player.y += player.vy * dt;
          if (player.y <= 0) {
            player.y = 0;
            player.vy = 0;
            player.onGround = true;
          }
        }

        updateRigAnimation(dt);
        furnace.updateVisuals(dt, simElapsed, resolveStageVisualState(), prefersReducedMotion);

        // Proximity check for contextual [E] prompt
        let bestItem = null;
        let bestDist = Infinity;
        for (const iv of interactVisuals) {
          const d = Math.hypot(player.x - iv.item.x, player.z - iv.item.z);
          const inReach = d <= iv.item.interact_radius_m;
          iv.ringMat.opacity = inReach ? 0.72 : 0.22;
          iv.ringMat.color.setHex(inReach ? 0xe0aa79 : 0x9b6e49);
          if (inReach && d < bestDist) {
            bestDist = d;
            bestItem = iv.item;
          }
        }
        nearestInteractable = bestItem;
        if (promptWrapEl && interactBtnEl) {
          if (bestItem) {
            promptWrapEl.classList.remove("hidden");
            interactBtnEl.textContent = bestItem.prompt_text;
          } else {
            promptWrapEl.classList.add("hidden");
          }
        }

        // Update zone banner & coordinates HUD
        const curZone = findZoneForPosition(player.x, player.z);
        if (zoneBannerEl && curZone) {
          zoneBannerEl.textContent = `${curZone.code} · ${curZone.name.toUpperCase()}`;
          zoneChips.forEach((chip) => {
            chip.classList.toggle("active", chip.getAttribute("data-zone") === curZone.zone_id);
          });
        }
        if (coordsTagEl) {
          coordsTagEl.textContent = `X ${player.x.toFixed(1)} · Z ${player.z.toFixed(1)}`;
        }

        // Third-person smooth camera follow (slight upward target frames both researcher and furnace crown)
        camTarget.set(player.x, player.y + 1.95, player.z);
        const horizDist = Math.cos(player.camPitch) * player.camDist;
        const vertDist = Math.sin(player.camPitch) * player.camDist;
        desiredCamPos.set(
          camTarget.x + Math.sin(player.camYaw) * horizDist,
          Math.max(0.45, camTarget.y + vertDist),
          camTarget.z + Math.cos(player.camYaw) * horizDist
        );
        camera.position.lerp(desiredCamPos, Math.min(1, dt * 10));
        camera.lookAt(camTarget);

        renderer.render(scene, camera);
      }

      resizeObserver = new ResizeObserver(() => {
        if (!renderer || destroyed) return;
        const w = root.clientWidth;
        const h = root.clientHeight;
        if (w > 0 && h > 0) {
          camera.aspect = w / h;
          camera.updateProjectionMatrix();
          renderer.setSize(w, h, false);
        }
      });
      resizeObserver.observe(root);

      requestAnimationFrame(animate);
    })
    .catch((err) => {
      if (fallbackEl) {
        fallbackEl.classList.remove("hidden");
        fallbackEl.textContent = `Unable to load Three.js 3D renderer: ${err?.message || err}`;
      }
    });

  return {
    updateData(nextData, nextTriggerFn, nextStateFn) {
      latestData = nextData;
      triggerFn = nextTriggerFn;
      stateFn = nextStateFn;
      const nextSeq = Number(nextData?.teleport_seq || 0);
      if (nextSeq > activeTeleportSeq && nextData?.teleport_zone_id) {
        activeTeleportSeq = nextSeq;
        teleportToZone(nextData.teleport_zone_id);
      }
      if (researcherTagEl && nextData?.researcher?.display_name) {
        researcherTagEl.textContent = `RESEARCHER: ${nextData.researcher.display_name.toUpperCase()}`;
      }
      syncSmeltHud();
    },
    destroy() {
      destroyed = true;
      if (animFrameId !== null) cancelAnimationFrame(animFrameId);
      if (resizeObserver) resizeObserver.disconnect();
      window.removeEventListener("keydown", onKeyDown, true);
      window.removeEventListener("keyup", onKeyUp);
      window.removeEventListener("blur", onWindowBlur);
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
      canvas.removeEventListener("pointerdown", onPointerDown);
      canvas.removeEventListener("wheel", onWheel);
      if (renderer) renderer.dispose();
    },
  };
}

export default function(component) {
  const { parentElement, data, setTriggerValue, setStateValue } = component;
  if (!parentElement) return;

  if (parentElement.__tfWorldController) {
    parentElement.__tfWorldController.updateData(data, setTriggerValue, setStateValue);
  } else {
    parentElement.__tfWorldController = mountWorld(
      parentElement,
      data,
      setTriggerValue,
      setStateValue
    );
  }

  return () => {
    setTimeout(() => {
      if (!parentElement.isConnected && parentElement.__tfWorldController) {
        parentElement.__tfWorldController.destroy();
        delete parentElement.__tfWorldController;
      }
    }, 80);
  };
}
"""

_BLAST_FURNACE_WORLD_COMPONENT = st.components.v2.component(
    "tf_blast_furnace_world",
    html=_WORLD_HTML,
    css=_WORLD_CSS,
    js=_WORLD_JS,
    isolate_styles=True,
)


def render_blast_furnace_world(
    *,
    world_data: dict[str, Any],
    key: str = "tf_bf_research_world_3d",
    height: int = 680,
    on_interact: Callable[[], None] | None = None,
):
    """Mount or update the persistent third-person Three.js blast furnace facility."""
    return _BLAST_FURNACE_WORLD_COMPONENT(
        key=key,
        data=world_data,
        width="stretch",
        height=height,
        on_interact_change=on_interact or (lambda: None),
    )

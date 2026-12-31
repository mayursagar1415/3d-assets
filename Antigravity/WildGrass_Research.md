# WildGrass Blender Plugin — Research & Technical Breakdown

## 1. Creator & Verification Summary

- **Creator:** Jakub Ivančo (`@jakubivanco3d`), founder of **Darksteady Studio** ([patreon.com/jakubivanco3d](https://www.patreon.com/jakubivanco3d), [darksteady.com](https://darksteady.com)).
- **Known Published Addons by Jakub Ivančo:**
  - **WildFog / Fog Pro** — Procedural volumetric fog, mist, haze, and god rays.
  - **RenderTwin** — Scene-specific Cycles render optimization & speed testing.
  - **NoiseScope** — Cycles noise diagnostics by light source, bounce, object, and material.
  - **ViewLink Pro** — Secondary clean viewport tracking system.
  - **GeoLOD** — Level-of-Detail (LOD) workflow management.
  - **LumiRig Pro** — Rigging utility addon.
- **Status of `WildGrass` (`wildgrass-1.0.0-free.zip` / Patreon post `179463094`):**
  - Public web search and direct HTTP checks against `patreon.com/jakubivanco3d/posts/wildgrass-free-179463094` did **not** surface an indexed public page or mirror for `wildgrass-1.0.0-free.zip`.
  - If the link came from an Instagram/YouTube Reel ("comment FREE on the reel"), it is likely **Patreon-member-gated or DM-distributed**, or a newly posted/renamed release. Always verify the `.zip` source directly on `@jakubivanco3d`'s Patreon before installing.

---

## 2. How WildGrass Works Under the Hood (Technical Architecture)

Based on the described workflow (**N-panel → WildGrass → Grow on Selected → Old Wall / Meadow → V dial 0–100% → Grow Over Time over 120 frames**), the plugin is built on **Blender Geometry Nodes** + a **Python `bpy` UI & Modal Operator**:

| Feature | Blender Implementation |
|---|---|
| **Old Wall (Moss in joints/corners first)** | Uses **Geometry Proximity / Ambient Occlusion / Edge Angle (Curvature)** to compute a `crevice_mask` attribute. As `Growth` (0→1) increases, the threshold relaxes so moss clusters populate concave corners and joints first, then spread outward across flat surfaces. |
| **Meadow (Grass + Daisies + Buttercups)** | Uses **Distribute Points on Faces** (Poisson Disk) with slope/normal filtering (`Normal.Z > threshold` so grass grows on upward-facing surfaces), instancing a **Collection** of procedural grass blades, white daisies, and yellow buttercups with randomized scale, tilt, and rotation. |
| **V-Key Growth Dial (0–100%)** | A Blender **Modal Operator** (`view3d.wildgrass_dial`) bound to the `V` key in the 3D Viewport. Moving the mouse horizontally or scrolling adjusts the modifier's `Growth` socket from `0.0` to `1.0` in real time. |
| **Grow Over Time (120 Frames)** | Inserts keyframes on the Geometry Nodes `Growth` input: `0%` at Frame `1` and `100%` at Frame `120` (4 seconds at 30 fps) with smooth Bezier interpolation. |

---

## 3. Comparison with Established Blender Vegetation Addons

| Addon | Best For | Pricing | Notes |
|---|---|---|---|
| **Geo-Scatter** | Large-scale biomes, wind, camera culling | Paid (Blender Market / Superhive) | Industry standard for environment scattering |
| **GrassBlade** | Photorealistic grass & meadow biomes | Paid | Built by Bproduction, huge species library |
| **Botaniq** | Trees, shrubs, ivy, flowers, grass | Paid / Lite | Ready-to-use asset browser + scatter |
| **Graswald** | Ultra-detailed botanical assets | Paid | High-detail photo-scanned plants |
| **WildGrass Demo (Included Here)** | Procedural moss-in-crevices & meadow growth animation | Free / Open | Built in this folder for Blender 5.3 + WebGL |

---

## 4. What Is Included in This Demo Folder

1. **[wildgrass_demo_addon.py](file:///c:/Users/Mayur/OneDrive/Desktop/Com/Antigravity/wildgrass_demo_addon.py)** (and **[wildgrass_demo.zip](file:///c:/Users/Mayur/OneDrive/Desktop/Com/Antigravity/wildgrass_demo.zip)**) — Installable Blender 5.3 addon implementing the **N → WildGrass** panel, **Grow on Selected**, **Old Wall** & **Meadow** presets, **`V` key modal dial (0–100%)**, and **Grow Over Time (120 frames)**.
2. **[build_demo_scene.py](file:///c:/Users/Mayur/OneDrive/Desktop/Com/Antigravity/build_demo_scene.py)** — Headless Blender 5.3 script that generates **[WildGrass_Demo.blend](file:///c:/Users/Mayur/OneDrive/Desktop/Com/Antigravity/WildGrass_Demo.blend)** and renders preview images.
3. **[index.html](file:///c:/Users/Mayur/OneDrive/Desktop/Com/Antigravity/index.html)** — Interactive 3D WebGL demo you can open in any browser to test **Old Wall**, **Meadow**, the **0–100% Dial**, and **120-Frame Grow Over Time**.

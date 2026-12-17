# PixelLab docs, part 2 (tools: animation, maps/tiles, inpaint, colour, misc) + llms files

Read 2026-12-17 with WebFetch. Read only. Base URL for short paths: https://www.pixellab.ai
Pages read: 28 tool pages + 2 llms files (llms-full.txt read in 4 passes, whole text) + 1 off-site explainer = 31.

## 1. Pages read

1. https://www.pixellab.ai/docs/tools/animate-with-text-new: image + action text to 4–16 even frames; frame 1 = input; pixel budget w×h×frames ≤ 524,288; max 256 px.
2. https://www.pixellab.ai/docs/tools/animate-with-text-pro: reference + action + view/direction; 16 frames (4×4) at 32/64 px, 4 frames above; palette mapped first then locked for all frames.
3. https://www.pixellab.ai/docs/tools/text2animation: description + action creates and animates a new character; same size/frame table as Pro.
4. https://www.pixellab.ai/docs/tools/animation-to-animation: restyle an existing animation; start at 2 frames; pick best frame as reference and iterate; best-practice list.
5. https://www.pixellab.ai/docs/tools/edit-animation-pro: one text edit applied to 2–16 frames at once; frame cap by size.
6. https://www.pixellab.ai/docs/tools/transfer-outfit-pro: put a reference outfit on 2–15 frames; frame cap by size.
7. https://www.pixellab.ai/docs/tools/re-pose: new pose from edited skeleton keypoints; 3 views, 8 directions, 16–256 px squares.
8. https://www.pixellab.ai/docs/tools/animation: old "animate with text"; 64×64 only; 3 conditioning modes; detailed iterate-with-init-image workflow; attack-space tip.
9. https://www.pixellab.ai/docs/tools/interpolation: in-betweens between two keyframes; output size = larger keyframe per axis; keyframes centred, not padded.
10. https://www.pixellab.ai/docs/tools/create-animations-automatic: character + 4 rotations + chosen animation in all directions; ≤64×64.
11. https://www.pixellab.ai/docs/tools/create-map: top-down or sidescroller maps; area caps 200²/320²/400² by tier.
12. https://www.pixellab.ai/docs/tools/extend-map-v2: experimental extend; adds isometric projection, tile size, remove background; ≤180×180 area.
13. https://www.pixellab.ai/docs/tools/extend-map: extend a map into a selected area from a prompt describing its centre; rough init images "extremely useful".
14. https://www.pixellab.ai/docs/tools/extend-map-old: older extend; option list and caps only.
15. https://www.pixellab.ai/docs/tools/create-texture: 16×16 seamless self-repeating texture only; pair with tileset tool.
16. https://www.pixellab.ai/docs/tools/create-tileset: two-terrain Wang tileset (16/25 tiles); exports Wang, dual-grid 15 and 3×3; transition size, edge shape, wall/platform thickness.
17. https://www.pixellab.ai/docs/tools/create-isometric-tile: isometric tile shapes thick/thin/block; 32×32 recommended, 16×16 retro.
18. https://www.pixellab.ai/docs/tools/create-tiles-pro: variations, 18-piece path autotiles, 16/32-tile Wang sets, building kits; shapes square/hex/iso/oblique/octagon; 32 px recommended.
19. https://www.pixellab.ai/docs/tools/inpaint: masked edit; min 32×32; area cap 140²/200².
20. https://www.pixellab.ai/docs/tools/inpaint-v3: masked edit; per-side cap 256/512; crop-to-mask; selection for big canvases.
21. https://www.pixellab.ai/docs/tools/inpaint-pixpatch-v2: experimental larger-image inpaint; ≤180×180.
22. https://www.pixellab.ai/docs/tools/reduce-colors: colour quantization (auto / count / palette), dithering, shared colours across frames; ≤512×512 area.
23. https://www.pixellab.ai/docs/tools/create-instant-character: fast 4-direction, 4-frame walk; canvas exactly 32×32 or 32×40.
24. https://www.pixellab.ai/docs/tools/try-on: put a garment from one image onto a subject; 16²–320² area.
25. https://www.pixellab.ai/docs/tools/multi-image: several same-size inputs + prompt → one output; 16²–320² area.
26. https://www.pixellab.ai/docs/tools/reshape: change body shape/proportions toward a target shape; 64×64 only.
27. https://www.pixellab.ai/docs/tools/create-ui-elements: one UI element per run; width/height set canvas; area caps by tier.
28. https://www.pixellab.ai/docs/tools/create-ui-elements-pro: grid of UI elements; grid shrinks as size grows (8×8 ≤32 px … 1×1 ≥171 px); max 512.
29. https://api.pixellab.ai/v2/llms.txt: API index; 4/8-direction characters, 1/8-direction objects, mirror a direction, "unzoom" pixel art, correct pixel art, normal maps.
30. https://www.pixellab.ai/llms-full.txt: whole docs dump; all option definitions (outline, shading, detail, view angles, init-strength bands, dithering, palette forcing, map guide, style-reference caps, canvas ratios).
31. https://en.wikipedia.org/wiki/Color_quantization (one level out, linked from reduce-colors): quantization algorithms, colour spaces, dithering.

## 2. Rules for a code-only engine

### Canvas and sizes
- Use a small set of square power-of-two canvases for sprites: 16, 32, 64, 128, 256 px; most character tools accept only these. [https://www.pixellab.ai/docs/tools/re-pose]
- Pick the smallest canvas that still fits the character; bigger canvases are not better. [https://www.pixellab.ai/llms-full.txt]
- Suggested aspect ratios: about 2:3 for a single character (e.g. 48×64) and about 16:9 for scenery (e.g. 160×100). [https://www.pixellab.ai/llms-full.txt]
- A fast "instant character" walk sheet uses exactly 32×32 or 32×40 per frame, i.e. a slightly taller-than-wide cell is normal for characters. [https://www.pixellab.ai/docs/tools/create-instant-character]
- Treat frame-count and size as one budget: width × height × frames ≤ 524,288 px (e.g. 64×64 allows 16 frames, 256×256 only 4–8). A code engine can use the same cap to keep files and render time sane. [https://www.pixellab.ai/docs/tools/animate-with-text-new]
- Frames-per-sheet shrink as cell size grows: ≤64 px → 16 frames (4×4 grid), 65–80 px → 9 (3×3), 81–256 px → 4 (2×2). Lay sprite sheets out as square grids. [https://www.pixellab.ai/docs/tools/edit-animation-pro]
- UI sheets follow the same idea: ≤42 px cells → 8×8 grid, 43–85 → 4×4, 86–170 → 2×2, 171–512 → 1×1. [https://www.pixellab.ai/docs/tools/create-ui-elements-pro]
- Many-image limits are given as area, not per side ("a wider selection has to be shorter"); budget by total pixels. [https://www.pixellab.ai/docs/tools/inpaint]
- UI elements: width and height are the canvas; minimum 16×16 area (32×8 allowed); keep one element per image. [https://www.pixellab.ai/docs/tools/create-ui-elements]
- Generators work at native pixel size; there is an "unzoom" step to bring upscaled art back to its true pixel grid — a code engine should draw at native resolution and only scale up by whole numbers at export. [https://api.pixellab.ai/v2/llms.txt]
- Downscale large photo/reference images before using them as a starting point. [https://www.pixellab.ai/llms-full.txt]

### Views and directions
- Three camera views: low top-down (~20° down), high top-down (~35° down), and side/sidescroller. Pick one per project and keep it. [https://www.pixellab.ai/llms-full.txt]
- Eight compass directions: S (toward camera), SE, E (right), NE, N (away), NW, W (left), SW; sets can be cardinal-only (N/E/S/W) or ordinal-only (diagonals). [https://www.pixellab.ai/llms-full.txt]
- Characters come in 4- or 8-direction sets; objects in 1 or 8. [https://api.pixellab.ai/v2/llms.txt]
- East and west are usually redundant: make one and flip it horizontally for the other (and SE/SW, NE/NW likewise) when the design is symmetric. [https://www.pixellab.ai/llms-full.txt]
- A "mirror" operation exists per animation direction — build mirrored directions by flipping frames, not redrawing. [https://api.pixellab.ai/v2/llms.txt]
- If a character is symmetric and one direction came out better, replace the weaker opposite direction with a horizontal flip of the good one. [https://www.pixellab.ai/llms-full.txt]
- Force vertical symmetry on the front (S) and back (N) views. [https://www.pixellab.ai/llms-full.txt]
- Isometric projection: three axes equally foreshortened, 120° between any two (2:1 pixel slope in practice). Oblique projection: Tibia-style, front face square and depth sheared. [https://www.pixellab.ai/llms-full.txt]
- Oblique wall tilt runs from 27° (cabinet) to 45° (diagonal) of shear per pixel of height. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Map views are high top-down or sidescroller only. [https://www.pixellab.ai/docs/tools/create-map]

### Rotation
- Start every rotation from a south-facing (toward-camera) reference and derive other directions from it. [https://www.pixellab.ai/llms-full.txt]
- Alternative: step 45° at a time, each step from the last; smaller steps are easier but errors pile up — re-anchor to the south reference regularly. [https://www.pixellab.ai/llms-full.txt]
- Generate several rotations, keep the easiest to fix, fix roughly, then regenerate using the fixed frames as the base. (AI-only; code idea: build a rough direction, correct it, then re-render details on top.) [https://www.pixellab.ai/llms-full.txt]
- Keep the same view while rotating; changing view with fixed direction is not reliable. [https://www.pixellab.ai/llms-full.txt]
- Automatic character tools output 4 rotations plus the chosen animation in every direction — a full sheet = directions × animation frames. [https://www.pixellab.ai/docs/tools/create-animations-automatic]

### Animation and frames
- Frame counts are even, 4–16 (4, 6, 8, 10, 12, 14, 16). [https://www.pixellab.ai/docs/tools/animate-with-text-new]
- Frame 1 of an animation is the untouched base sprite; every other frame is derived from it. [https://www.pixellab.ai/docs/tools/animate-with-text-new]
- A quick walk cycle is 4 frames per direction. [https://www.pixellab.ai/docs/tools/create-instant-character]
- Standard action set: idle, walk, run, jump, attack (plus thrust, cast spell). Start with the simple ones (walk, idle). [https://www.pixellab.ai/docs/tools/animation-to-animation]
- Built-in animation types for automatic characters: Walk, Thrust, Running, Cast spell. [https://www.pixellab.ai/llms-full.txt]
- Character body types: bipedal realistic, bipedal semi-chibi, quadruped tiny; scale is a percentage of a default size. [https://www.pixellab.ai/llms-full.txt]
- Start the animation from a pose that already faces the direction the animation needs. [https://www.pixellab.ai/docs/tools/animation]
- Keyframe-first method: make good keyframes, freeze them, then fill the gaps with in-betweens. [https://www.pixellab.ai/llms-full.txt]
- Interpolation between two keyframes: keyframes are not part of the output; output frame size = the larger keyframe size on each axis; smaller keyframes are centred; nothing is padded for motion — keep keyframes the same size and pad them yourself if the action needs room. [https://www.pixellab.ai/docs/tools/interpolation]
- For attacks with big effects, push the character to one side of the canvas to leave room for the effect. [https://www.pixellab.ai/docs/tools/animation]
- Lock the head ("head fixed") when it should not move so the face stays identical across frames. [https://www.pixellab.ai/llms-full.txt]
- Reorder good frames to build a convincing sequence; frame order is a design choice, not fixed by generation. [https://www.pixellab.ai/docs/tools/animation]
- Pose via skeleton keypoints: estimate a skeleton on the reference, move joints, redraw the same character in the new pose — the core method a code engine can copy (rig + pose + render). [https://www.pixellab.ai/docs/tools/re-pose]
- Reshape changes body proportions toward a target silhouette and helps animation — a code engine can apply per-part scale/offset transforms to a rig. [https://www.pixellab.ai/docs/tools/reshape]
- Apply one edit (add sword, hat, outfit) to every frame at once so it stays consistent — in code, draw equipment as a separate layer attached to rig points per frame. [https://www.pixellab.ai/docs/tools/edit-animation-pro]
- Outfits transfer across all frames from one reference outfit — in code, keep outfit as a swappable layer/palette over the same body animation. [https://www.pixellab.ai/docs/tools/transfer-outfit-pro]
- Equipment can be recoloured, worn/removed, and hair fitted under headwear — model hair/headwear as layers with a hide-under rule. [https://api.pixellab.ai/v2/llms.txt]
- Play the sequence back to check smooth motion before calling it done. [https://www.pixellab.ai/docs/tools/animation-to-animation]

### Palette and colour
- Lock the palette before animating: map the base image to the palette first, then every frame uses only those colours. [https://www.pixellab.ai/docs/tools/animate-with-text-pro]
- A max-colours limit applies to the whole animation, not per frame; frames share one colour choice. [https://www.pixellab.ai/docs/tools/reduce-colors]
- Palette sources: presets (Game Boy, PICO-8, NES, 1-bit), a palette image, or pasted hex codes (Lospec import also offered — see section 3). [https://www.pixellab.ai/docs/tools/reduce-colors]
- Quantization modes: auto (choose count automatically), specify a colour count, or map to a fixed palette. [https://www.pixellab.ai/llms-full.txt]
- "Force colours" means output must use only palette colours, versus a palette that only guides. A code engine should always force. [https://www.pixellab.ai/llms-full.txt]
- When dithering is on, only palette colours may appear. [https://www.pixellab.ai/docs/tools/reduce-colors]
- Dithering uses ordered patterns of 2×2, 4×4 or 8×8 with an adjustable strength. [https://www.pixellab.ai/llms-full.txt]
- Run a colour-reduction clean-up whenever output has many near-identical colours. [https://www.pixellab.ai/docs/tools/reduce-colors]
- Quantize by choosing a palette, then mapping each pixel to its nearest palette colour; measure distance in Lab rather than RGB for perceptual accuracy. [https://en.wikipedia.org/wiki/Color_quantization]
- For palette building use median cut, octree or k-means; with ≤16 colours the algorithm choice matters a lot. [https://en.wikipedia.org/wiki/Color_quantization]
- Too-high guidance causes over-saturation (AI-only; code idea: cap saturation in palette ramps). [https://www.pixellab.ai/llms-full.txt]
- Limit colours to the current palette or to the colours already in the selected image — re-use the existing image palette when adding to it. [https://www.pixellab.ai/llms-full.txt]

### Outlines, shading and detail
- Outline styles: single-colour black outline, single-colour (non-black) outline, selective outline (outline colour varies with the fill/light), lineless. [https://www.pixellab.ai/llms-full.txt]
- Shading levels, least to most colours: flat, basic, medium, detailed, highly detailed — shading level is effectively a colours-per-material count. [https://www.pixellab.ai/llms-full.txt]
- Detail levels: low, medium, high. [https://www.pixellab.ai/llms-full.txt]
- A typical default style combo: selective outline + basic shading + medium detail. [https://www.pixellab.ai/docs/tools/animation-to-animation]
- Tiles can be made with or without a silhouette outline; choose once per tileset. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Normal maps can be generated for sprites (useful for dynamic lighting in a code engine). [https://api.pixellab.ai/v2/llms.txt]

### Tiles and maps
- The base tile is 16×16; a 128×128 area is an 8×8 tile grid. [https://www.pixellab.ai/llms-full.txt]
- Tile sizes offered: 16, 24 (beta), 32, 64 (experimental), up to 128 for some shapes; 32 px is the recommended default; 16 px for retro. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- A seamless repeating texture is a 16×16 tile whose edges wrap onto itself. Build larger ground from tilesets, not bigger textures. [https://www.pixellab.ai/docs/tools/create-texture]
- Terrain transitions use Wang sets: describe lower and upper terrain (e.g. water → sand); one sheet = 16 tiles (corner set) or 25 tiles; exports as Wang, dual-grid 15-tile, or 3×3 (blob) sets. [https://www.pixellab.ai/docs/tools/create-tileset]
- Square, isometric and oblique Wang sets have 16 tiles; hex and hex-pointy coastline sets have 32. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Path/road autotiles need 18 configurations. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Transition size 0 = terrains meet directly; larger = wider boundary band, often reading as a height step. [https://www.pixellab.ai/docs/tools/create-tileset]
- Edge shape: square (stepped corners) or round (true arcs), with roundness and raggedness dials; uneven borders must still connect seamlessly. [https://www.pixellab.ai/docs/tools/create-tileset]
- Terrain height raises the first terrain into a plateau with a cliff; step slope 0 = sheer cliff, higher spreads the drop over more ground. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Side walls: set wall thickness on top rim and front face, and whether walls stick out or are carved in; sidescroller platforms have a thickness and an interior material with a different top surface (dirt + grass top). [https://www.pixellab.ai/docs/tools/create-tileset]
- Building kit: floor, connectable wall segments, doorway, pillar, staircase; walls 1–3 tiles high; wall, floor and roof materials described separately. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Tile options: view angle (camera pitch) and tile thickness (how deep tile sides show). [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Isometric tile shapes: thick, thin, block (cube). [https://www.pixellab.ai/docs/tools/create-isometric-tile]
- Organic ground looks better as several independent variations of one material mixed together. [https://www.pixellab.ai/docs/tools/create-tiles-pro]
- Build maps in chunks of about 4×4 tiles; each new chunk overlaps the existing map so seams blend, and only the new part is filled. [https://www.pixellab.ai/llms-full.txt]
- Describe the centre of the area being filled, not its edges. [https://www.pixellab.ai/docs/tools/extend-map]
- Rough block-in first, details last (refine with local repaints after the whole map exists). [https://www.pixellab.ai/llms-full.txt]
- Rooms: furniture can be cut out of a room and stored as separate map objects — keep props as separate sprites from floor tiles. [https://api.pixellab.ai/v2/llms.txt]

### Style consistency
- Keep one reference image (best frame) and generate everything else from it. [https://www.pixellab.ai/docs/tools/animation-to-animation]
- Style references must share one aesthetic; a style image can carry palette, outline, detail and shading choices. Code idea: a single style config object drives every asset. [https://www.pixellab.ai/llms-full.txt]
- Style-reference limits scale with size: 64 refs at 32 px, 16 at 64 px, 4 at 128 px, 1 at 256 px. (AI-only) [https://www.pixellab.ai/llms-full.txt]
- Same seed + small setting changes gives near-identical output; 0 = random. A code engine should be seeded and deterministic. [https://www.pixellab.ai/llms-full.txt]
- Tileset descriptions are expanded into chosen detail and shading levels with matching base colours; original prompts saved in metadata. Code idea: store the full style + seed metadata with every exported asset. [https://www.pixellab.ai/docs/tools/create-tileset]
- Settings (seed etc.) can be saved and reloaded from a JSON file to reproduce or iterate on results. [https://www.pixellab.ai/docs/tools/create-isometric-tile]
- Multiple inputs to one operation should all be the same size. [https://www.pixellab.ai/docs/tools/multi-image]

### Clean-up and quality
- Expect manual clean-up after generation; check consistency across all frames. [https://www.pixellab.ai/docs/tools/animation-to-animation]
- There is a "correct pixel art" pass and a "convert to pixel art" pass — a code engine should run a final snap-to-grid + palette-enforce pass on every frame. [https://api.pixellab.ai/v2/llms.txt]
- Prefer transparent backgrounds for sprites and UI ("no background"); background removal is a separate step. [https://www.pixellab.ai/docs/tools/create-ui-elements]
- Inconsistent frames: re-base on a good frame, freeze good frames, rebuild from rough fixes. [https://www.pixellab.ai/llms-full.txt]
- Edits should be masked: only the marked area changes, the rest is a fixed reference. [https://www.pixellab.ai/docs/tools/inpaint-v3]
- When repainting a region, describe the whole visible area, not only the masked part. (AI-only; code idea: local edits must respect surrounding context.) [https://www.pixellab.ai/llms-full.txt]

### Workflow and iteration
- Plan the full animation before starting; change one thing at a time and test often. [https://www.pixellab.ai/docs/tools/animation-to-animation]
- Iterate from rough to fine: start rough, then add detail with increasing faithfulness to the previous pass. [https://www.pixellab.ai/docs/tools/animation]
- Init-image strength bands: 0–300 colour blobs only, 300–400 rough shapes and colours, 400–600 variations of an existing image, 600–900 adding detail to a nearly finished piece. (AI-only; code idea: a multi-pass pipeline from silhouette → colour blocks → shading → detail.) [https://www.pixellab.ai/llms-full.txt]
- Start iterations with the minimum frame count (2) to cycle fast, then expand. [https://www.pixellab.ai/docs/tools/animation-to-animation]
- Pipeline order implied by tools: base sprite → rotations → animations per direction → equipment/outfit layers → palette reduction → clean-up → export. [https://api.pixellab.ai/v2/llms.txt]
- A review step keeps selected frames and discards the rest — build a keep/reject check into the pipeline. [https://api.pixellab.ai/v2/llms.txt]
- Output can go to a new layer, modify the current layer, or a new frame — keep generated passes on separate layers until approved. [https://www.pixellab.ai/llms-full.txt]

## 3. Unreadable pages and links skipped

Unreadable
- All 19 YouTube embeds: titles could not be read (WebFetch got only "YouTube"; youtube.com is blocked by this session's network). Recorded by URL with the page's own label:
  - https://www.youtube-nocookie.com/embed/XdgK1KeN-3s (animate-with-text-pro demo)
  - https://www.youtube-nocookie.com/embed/owkamgYVWAs (animation-to-animation tutorial)
  - https://www.youtube-nocookie.com/embed/w_E_kbCXRn4 (running animation using a template)
  - https://www.youtube-nocookie.com/embed/H98R_o2nw30 (walking animation without a template)
  - https://www.youtube-nocookie.com/embed/32AotdXscy4 (attack animations demo)
  - https://www.youtube-nocookie.com/embed/OgsU9T1SEVQ (old-version animation demo)
  - https://www.youtube-nocookie.com/embed/mlCa0UdAhow (old-version animation demo)
  - https://www.youtube-nocookie.com/embed/q9z2Vhpz-Z8 (tileset tutorial; on extend-map-v2 and create-tileset)
  - https://www.youtube-nocookie.com/embed/Xx4UQpDyMFQ (extend-map tutorial)
  - https://www.youtube-nocookie.com/embed/j2dI0B4VHxk (extend-map demo)
  - https://www.youtube-nocookie.com/embed/1H-1IjSv1wM (extend-map demo)
  - https://www.youtube-nocookie.com/embed/yuXcjgZJJv0 (sidescroller tiles demo)
  - https://www.youtube-nocookie.com/embed/p1l9S3ta_XA (create-texture / tileset tutorial)
  - https://www.youtube-nocookie.com/embed/H-dPJKmKr1E (create-tileset video)
  - https://www.youtube-nocookie.com/embed/CuBvG9mfQng (isometric tile tutorial)
  - https://www.youtube-nocookie.com/embed/68BYzLoLh-U (inpaint video)
  - https://www.youtube-nocookie.com/embed/hOZzbQBjKPc (inpaint video)
  - https://www.youtube-nocookie.com/embed/i9uTBo3EdvE (reshape demo)
  - https://www.youtube-nocookie.com/embed/OdRIHQ4ar2c (UI elements Pro tutorial)
  - Channel: https://www.youtube.com/@PixelLab_AI (listed in llms-full.txt; not fetched)

Skipped (by rule)
- Lospec (palette import is offered on reduce-colors and animate-with-text-pro, but no specific Lospec page URL was linked; Lospec asks AI not to use its content, so nothing extracted).
- Discord https://discord.gg/pBeyTBF8T7 (community, not a guide).
- https://api.pixellab.ai/v1/docs, https://www.pixellab.ai/mcp (API/product pages, not guides).
- https://www.oramainteractive.com/Pixelorama-Docs/ (editor software manual, not a pixel-art guide).
- On-site guides and option pages linked from my pages but outside my list (assumed covered by the other agent; their content also appears in llms-full.txt, summarised above): /docs/getting-started, /docs/guides/map-tiles, /docs/ways-to-use-pixellab, /docs/installation, /docs/introduction-pixelorama, /docs/faq, /docs/options/general, /docs/options/guidance, /docs/options/init-image, /docs/options/inpainting, /docs/options/outline, /docs/options/shading, /docs/options/details, /docs/options/dithering, /docs/options/tileset, /docs/tools/edit-image-pro, /docs/tools/consistent-style.

Notes / inconsistencies seen
- transfer-outfit-pro says 2–15 frames but its size table caps 65–80 px at 8 and 81–256 px at 3.
- text2animation steps list 32/64/128 canvases but its table goes to 256.
- llms-full.txt lists older inpaint caps (100²/160²) than the live inpaint page (140²/200²); the live page was used.
- No page contained instructions aimed at an AI agent.

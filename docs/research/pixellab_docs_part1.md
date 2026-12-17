# PixelLab docs, part 1: findings for a code-only pixel-art video engine

Read on 2026-12-17 with WebFetch (some pages were served from a cache dated 2026-12-12 to 2026-12-16). Read only. Nothing signed in, submitted or downloaded.
Base: https://www.pixellab.ai

## 1. Pages read (29 in total: 25 assigned, 3 extra option pages, 1 off-site)

Assigned pages (25):
- /docs: overview of the four ways to use PixelLab, plus the full sidebar index of tools and options.
- /docs/ways-to-use-pixellab: the web creator, Characters (4 or 8 directions), the Pixelorama editor, the Aseprite extension, the API and the MCP endpoint.
- /docs/installation: setting up the Aseprite extension (v1.3.7 or later). UI only.
- /docs/introduction-pixelorama: the browser editor (desktop only). Says Aseprite tutorials also apply to it.
- /docs/faq: trial, data use, commercial use, Steam AI disclosure, and turning a photo into pixel art.
- /docs/getting-started: the guide to init images and inpainting. Covers the sketch, generate and inpaint loop.
- /docs/guides/map-tiles: the Create Map guide. 16x16 tiles, a 128x128 map, 4x4-tile selections and expansion by overlap.
- /docs/tools/consistent-style: generates new assets that match style reference images. Gives the size-to-grid table.
- /docs/tools/create-sl-image-pro: Pro image creation. Covers palette locking, max colours, a style image, and size and aspect limits.
- /docs/tools/create-image-flux: PixFlux, the general model. Gives recommended canvas ratios and size limits.
- /docs/tools/image-to-image-depth: depth-guided variations of a reference image. Size limits.
- /docs/tools/style: style-consistent small and medium images (BitForge). Size limits.
- /docs/tools/style_old: the older style tool. Freeze good parts with inpainting and iterate.
- /docs/tools/pose-to-image: generation guided by a pose skeleton. Small and medium sizes only.
- /docs/tools/image-to-pixel-art: converts an image to pixel art. Downsizes 4x by default.
- /docs/tools/edit-image: instruction-based edit. Dimensions must be divisible by 4. Minimum 32x32.
- /docs/tools/edit-image-pro: edit by text or by reference image. One frame per run. 32 to 256 px.
- /docs/tools/remove-background: simple vs complex background removal.
- /docs/tools/resize: an AI redraw at a new size. Resize in steps for big changes.
- /docs/tools/unzoom-pixelart: detects upscaling and returns art to its true pixel grid. Colour reduction from 2 to 256 colours.
- /docs/tools/create-8-rotations-pro: all 8 directions in one 3x3 grid. Gives the direction order, views and body types.
- /docs/options/general: covers paint in selection, force symmetry, remove background, seed, output method and tile size.
- /docs/options/init-image: init image strength bands from 0 to 900.
- /docs/options/inpainting: black mask marks the area to change. Describe the whole visible area in the prompt.
- /docs/options/guidance: description, negative description, guidance weight, camera angles (20° and 35°), fidelity, style weight and depth strength.

Extra pages (linked from my pages and not on either agent's list, so I read them):
- /docs/options/outline: four outline modes (black, single colour, selective, lineless).
- /docs/options/shading: five shading levels, defined as how many colours are used.
- /docs/options/details: three detail levels (low, medium, high).

Off-site (one level out):
- https://pixelorama.org/ (reached by redirect from the link https://www.oramainteractive.com/Pixelorama-Docs/): a feature overview. Pixel-art rotation and scaling algorithms, onion skinning, tilemaps, spritesheet export.

## 2. Rules for a code-only engine

### Canvas and sizes
- Pick the canvas shape for the subject. Scenery works best at about 16:9 (example 160x100) and characters at 2:3 (example 48x64). [https://www.pixellab.ai/docs/tools/create-image-flux]
- Canvas size changes how the subject reads, so set it before drawing rather than rescaling afterwards. [https://www.pixellab.ai/docs/tools/create-image-flux]
- Sizes PixelLab treats as standard: 16, 32, 48, 64, 128, 200 and 256 px squares. Its resize presets are 200, 128, 64 and 48. [https://www.pixellab.ai/docs/tools/resize] [https://www.pixellab.ai/docs/tools/create-sl-image-pro]
- Size bands from the frame-grid tables: up to 32 px, 33 to 64, 65 to 128, 129 to 256, and 257 to 512. Small sprites (up to 32 px) are the cheapest unit, at 64 frames per sheet. A code engine can use the same bands as quality and detail tiers. [https://www.pixellab.ai/docs/tools/consistent-style] [https://www.pixellab.ai/docs/tools/create-sl-image-pro]
- Wide aspect caps all hold about a quarter megapixel: 512x512 (1:1), 576x464 (5:4), 600x448 (4:3), 632x424 (3:2), 688x384 (16:9) and 792x336 (21:9). Portrait sizes are the same values transposed. These are a good set of preset canvas sizes for a video frame. [https://www.pixellab.ai/docs/tools/create-sl-image-pro]
- Keep the canvas width and height divisible by 4. The edit tools require it, and it keeps 2x and 4x integer scaling clean. [https://www.pixellab.ai/docs/tools/edit-image]
- Minimum sensible sizes: 16x16 for an icon or small sprite, and 32x32 for anything that gets edited. [https://www.pixellab.ai/docs/tools/create-sl-image-pro] [https://www.pixellab.ai/docs/tools/edit-image-pro]
- Scale size limits by tool type. Style-matched and pose-guided art stays small (80 to 180 px). General scenes go up to 320 to 400 px, and edits up to 400 px. Small sprites are the core asset, and large scenes are a separate class. (AI-only limits, but they show the intended scale of sprites against scenes.) [https://www.pixellab.ai/docs/tools/style] [https://www.pixellab.ai/docs/tools/image-to-image-depth] [https://www.pixellab.ai/docs/tools/create-image-flux]
- Per-frame size for 8-direction character sheets is at most 168x168, and is typically 32, 48 or 64 px. [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]

### Views and directions
- Three camera views. High top-down looks down at about 35°, low top-down at about 20°, and side is a side-scroller view. A code engine can set these as fixed projection angles for its 3D-to-sprite or iso renderer. [https://www.pixellab.ai/docs/options/guidance]
- The same three views apply to 8-direction sprites: low top-down, high top-down and side. [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]
- Support two body types, bipedal and quadrupedal, because rigs and rotations differ between them. [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]
- Projection options to support: standard, isometric and oblique. [https://www.pixellab.ai/docs/tools/image-to-image-depth] [https://www.pixellab.ai/docs/tools/style]
- Characters come in 4-direction or 8-direction sets. [https://www.pixellab.ai/docs/ways-to-use-pixellab]

### Rotation
- Canonical 8-direction order: south, south-east, east, north-east, north, north-west, west, south-west. Store sheets in this order. [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]
- 8-direction sheet layout: one 3x3 grid holding the 8 directions plus a centre reference frame. [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]
- Symmetry rule for rotations. South and north views are vertically symmetrical (left half mirrors right half). West and east are mirror images of each other. In code, draw east and get west by flipping horizontally. Draw south and north with a mirrored half. [https://www.pixellab.ai/docs/options/general]
- One reference direction is enough to produce the other 7. In code: build a single model or rig, then render or derive the other directions from it, rather than drawing each one separately. [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]
- All 8 directions are made in one pass from shared inputs (the same reference, style and seed), which keeps them consistent. A code engine should render all directions from one source in one batch. [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]

### Animation and frames
- Store animation output as new frames, separate from the base layer. Edit in place only when you mean to change the source. [https://www.pixellab.ai/docs/options/general]
- Any operation on an animation (for example colour reduction or unzoom) should be able to run over all frames at once, so frames stay identical in palette and scale. [https://www.pixellab.ai/docs/tools/unzoom-pixelart]
- Pose skeletons drive character stances. A pose-to-sprite step needs a skeleton set before rendering, and works best at small and medium sizes. Canvas coverage (how much of the frame the figure fills) should be a parameter. [https://www.pixellab.ai/docs/tools/pose-to-image]
- Tooling expectations from the Pixelorama overview: onion skinning, frame tags for named animation ranges, spritesheet, GIF and video export, and a command-line interface for bulk export. These are a useful feature checklist for a code engine. [https://pixelorama.org/]

### Palette and colour
- Lock the palette. When a palette is set, every pixel of the output must use one of its colours, and a max-colours cap limits the count per image. [https://www.pixellab.ai/docs/tools/create-sl-image-pro]
- Built-in palette presets to copy: Game Boy, PICO-8, NES and 1-bit. Also accept a palette by Lospec link, by palette image, or by pasted hex list. [https://www.pixellab.ai/docs/tools/create-sl-image-pro]
- An explicit palette overrides any colours taken from a style reference. [https://www.pixellab.ai/docs/tools/create-sl-image-pro]
- Shading level is defined as the number of colours used. There are five levels: flat, basic, medium, detailed and highly detailed. Map these to colour ramps per material, roughly 1, 2, 3, 4 and 5 or more tones each. [https://www.pixellab.ai/docs/options/shading]
- Colour reduction modes: Auto (detect a good count), None (keep all), or Custom (an exact count from 2 to 256). [https://www.pixellab.ai/docs/tools/unzoom-pixelart]
- Indexed-colour mode is the native working format for pixel art. [https://pixelorama.org/]
- Too much guidance or saturation produces artifacts. Cap saturation and contrast boosts. (AI-only, but the method of clamping saturation carries over.) [https://www.pixellab.ai/docs/options/guidance]

### Outlines, shading and detail
- Four outline modes: single-colour black outline, single-colour outline (any one colour), selective outline (only some edges, for example darker outlines on outer edges), and lineless. Make the mode a per-style setting. [https://www.pixellab.ai/docs/options/outline]
- Three detail levels: low, medium and high. Tie the level to sprite size. [https://www.pixellab.ai/docs/options/details]
- A style image defines four things to copy: colour palette, outline, detail and shading. Model a "style" as exactly these four parameters, and allow each one to be switched on or off separately. [https://www.pixellab.ai/docs/tools/create-sl-image-pro]
- Outlines and drop shadows can be non-destructive post-effects applied after drawing. [https://pixelorama.org/]

### Tiles and maps
- Base tile size is 16x16, and 32x32 is the other standard size. [https://www.pixellab.ai/docs/guides/map-tiles] [https://www.pixellab.ai/docs/options/general]
- Example map size is 128x128, which is 8x8 tiles of 16 px. [https://www.pixellab.ai/docs/guides/map-tiles]
- Build maps in chunks (4x4 tiles in the guide). Each new chunk must overlap content that already exists, so edges have a reference and transitions stay seamless. [https://www.pixellab.ai/docs/guides/map-tiles]
- When extending, regenerate only the new cells and keep the overlapping cells frozen as the reference for style and transitions. Never regenerate the whole chunk. [https://www.pixellab.ai/docs/guides/map-tiles]
- Extend the map in one direction at a time (the guide goes right first), and repeat until the area is filled. [https://www.pixellab.ai/docs/guides/map-tiles]
- Describe or label each chunk by what is in its middle. [https://www.pixellab.ai/docs/guides/map-tiles] (AI-only)
- After filling the map, do a final detail and fix pass over seams and problem areas using the same masked-edit method. [https://www.pixellab.ai/docs/guides/map-tiles]
- Tile shapes to support: rectangular, isometric and hexagonal. [https://pixelorama.org/]

### Style consistency
- Use several references with a similar look for more consistent output. More references mean the target style is better defined. In code: derive style parameters (palette, outline, shading count, detail) from a set of approved assets, not from a single one. [https://www.pixellab.ai/docs/tools/consistent-style]
- Make asset variations from one shape or depth reference so a family of assets shares the same form. [https://www.pixellab.ai/docs/tools/image-to-image-depth]
- Seeds give reproducibility. The same seed with small option changes gives very similar output, and 0 means random. A code engine should seed all random choices and record the seed with each asset. [https://www.pixellab.ai/docs/options/general]
- Keep the previous settings for each asset so a later run can reproduce or extend it. [https://www.pixellab.ai/docs/faq]
- Use "pixel art style weight" and "style weight" as dials for how strictly to follow the style. In code, have strict mode enforce the palette and grid, and loose mode allow extra colours. [https://www.pixellab.ai/docs/options/general] [https://www.pixellab.ai/docs/options/guidance] (AI-only)

### Clean-up and quality
- Detect and undo upscaling. Find the true pixel size of zoomed art and scale it down to 1 art pixel per pixel before any processing. The tool works on 256 to 2048 px inputs. [https://www.pixellab.ai/docs/tools/unzoom-pixelart]
- Converting an image to pixel art downsizes it 4x by default. 4x is a sensible default factor for turning a high-resolution render into pixel art. [https://www.pixellab.ai/docs/tools/image-to-pixel-art]
- Photo to pixel art: downsize first, then use the result as a starting image and redraw or quantise from it. [https://www.pixellab.ai/docs/faq]
- Don't resize pixel art by plain scaling. Redraw it at the new size. For big size changes, resize in steps. [https://www.pixellab.ai/docs/tools/resize]
- When rotating or scaling pixel art, use algorithms made for pixel art (cleanEdge, OmniScale, rotxel) rather than bilinear filtering. [https://pixelorama.org/]
- Transparency: if the background cut-out fails, the image keeps a flat background colour. Remove that single colour by colour key. Use a simple flat-colour key for plain backgrounds and subject masking for complex ones. [https://www.pixellab.ai/docs/options/general] [https://www.pixellab.ai/docs/tools/remove-background]
- Sprites default to a transparent background. [https://www.pixellab.ai/docs/tools/consistent-style] [https://www.pixellab.ai/docs/tools/create-8-rotations-pro]
- Use a negative or exclusion list to steer away from unwanted content. [https://www.pixellab.ai/docs/options/guidance] (AI-only)

### Workflow and iteration
- Start from a rough sketch or "init image". A very rough sketch is enough, and starting from one usually gives a better result than starting blank. In code: block out colour blobs and shapes first, then refine. [https://www.pixellab.ai/docs/getting-started] [https://www.pixellab.ai/docs/options/init-image]
- Init strength bands give a ladder of how much an image may change. 0 to 300 keeps rough colour only. 300 to 400 keeps shapes and colour blobs. 400 to 600 makes variations. 600 to 900 adds detail or small tweaks to near-finished art. A code engine can use the same four stages: blocking, shaping, variation, detailing. [https://www.pixellab.ai/docs/options/init-image]
- Masked edits: mark the area to change (in black). Everything outside the mask is frozen and must not change. Combining a mask with a rough sketch inside it is the way to add an element, such as a weapon in a hand. [https://www.pixellab.ai/docs/getting-started] [https://www.pixellab.ai/docs/options/inpainting]
- When editing a masked region, consider the whole visible area so the edit matches its surroundings. [https://www.pixellab.ai/docs/options/inpainting]
- Freeze the parts you like and keep reworking the rest. Iterate until satisfied, expecting a few retries. [https://www.pixellab.ai/docs/tools/style_old] [https://www.pixellab.ai/docs/guides/map-tiles]
- Limit drawing to a selection when only part of the canvas should change. [https://www.pixellab.ai/docs/options/general]
- Edit instructions are best phrased as actions: change, add, remove or replace. A code engine's edit API can use the same four verbs. [https://www.pixellab.ai/docs/tools/edit-image]
- Edit by reference: make an image match the look of a reference image. [https://www.pixellab.ai/docs/tools/edit-image-pro]
- Output modes: new layer, modify the current layer, or new frame. Default to non-destructive output (a new layer or frame). [https://www.pixellab.ai/docs/options/general]

### Licensing and publishing (context, not engine rules)
- PixelLab output may be used commercially. They ask only that it not be used to train models. PixelLab says it does not train on user inputs and does not store images unless a tool says so. [https://www.pixellab.ai/docs/faq]
- The FAQ's summary of Steam's AI disclosure: "pre-generated" AI content is judged like any other content, while "live-generated" content also needs guardrails described. The Steam announcement itself was unreadable (see section 3). [https://www.pixellab.ai/docs/faq]

### Page text that addressed the reader
- No page text tried to direct an AI agent. Pages only point readers to Discord, the trial video and the account page. None of these were followed.

## 3. Unreadable pages and skipped links

Unreadable:
- https://steamcommunity.com/groups/steamworks/announcements/detail/3862463747997849619: only the title and meta text came back, with no rule text.
- YouTube video titles could not be read. The watch page redirected to a Google "sorry" page, and the embed page showed "An error occurred". URLs only:
  - https://www.youtube.com/watch?v=Tbmfh4pBPeo (free-trial tools video, linked from the FAQ)
  - https://www.youtube-nocookie.com/embed/7ChVezZPv64 (intro video on /docs)
  - https://www.youtube-nocookie.com/embed/THwZYWuOdZI (demo on ways-to-use)
  - https://www.youtube-nocookie.com/embed/EHh1hVXOj_0, https://www.youtube-nocookie.com/embed/T4by1uEXuE4, https://www.youtube-nocookie.com/embed/hOZzbQBjKPc (Pixelorama intro tutorials)
  - https://www.youtube-nocookie.com/embed/nITrIQw1gag (consistent style)
  - https://www.youtube-nocookie.com/embed/GdqO3IYTPFk (create image flux)
  - https://www.youtube-nocookie.com/embed/iBMq3P_Fazk (style, old)
  - https://www.youtube-nocookie.com/embed/XhmpenTmPLg (edit image)
  - https://www.youtube.com/@PixelLab_AI (channel)
- Lospec: create-sl-image-pro mentions importing palettes "from Lospec by link", but the page gives no Lospec URL. Nothing was fetched or extracted, in line with Lospec's request that AI not use its content.

Skipped (not guides, or outside my scope):
- Store, sign-up, community and product pages: pixellab.ai/#checkout, /signin, /account#tools, /enterprise, /pixellab-api, /mcp, discord.gg/pBeyTBF8T7, aseprite.org/download.
- Build tools: github.com/Perndoe/Aseductor and github.com/pixellab-code/docker-aseprite-linux.
- https://api.pixellab.ai/v1/docs: an API reference, not a guide.
- https://pixelorama.org/Introduction and /blog: these are two levels out, so not followed.
- Tool pages linked from my pages that are on the other agent's half (for example /docs/tools/inpaint, create-map and the animate tools) were not read here.

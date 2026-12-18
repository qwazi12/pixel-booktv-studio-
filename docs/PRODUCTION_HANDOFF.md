# Pixel Studio | Codex and Claude Code handoff

Start in the [Pixel Studio Drive handoff](https://drive.google.com/drive/folders/1hIFSw01vNeO1aSxQOcE7NYVXS_9135uB). On this Mac, open the same synced folder in Claude Code:

```sh
cd "$HOME/Library/CloudStorage/GoogleDrive-<account>/My Drive/Pixel Studio/Codex and Claude Code Handoff"
claude
```

Replace the account placeholder with your own synced Drive account. For a remote Claude Code session, use the GitHub repository for source and access the linked Drive files with an account that already has permission.

## Where to start

| Item | Location |
|---|---|
| Code, exact inputs, production history and test evidence | [GitHub record at 99aff47](https://github.com/qwazi12/pixel-booktv-studio-/tree/99aff47da466e830a89d8cec58ff3ffd239b8798/archive/production-record-2026-12-17) |
| Studio rules, decisions and earlier reference material | [Pixel Studio master](https://drive.google.com/drive/folders/16sy7f5EOR66eaJsRfdhTXeIFvCRzIaAN) |
| Original audit, review images, and all three production versions | [Pixel Studio Audit](https://drive.google.com/drive/folders/1JAR538iicA7gXLOhQL1fD3rNSaSx914D) |
| Approved read-only baseline | `Original 1080p Reference Renders/foundation_pixel_v3_standard.mp4` |
| Foundation 134 first explainer | [Foundation.mp4](https://drive.google.com/file/d/1TWJTErFCpUSP_kxqgqlVnVMdXf3_7t70/view?usp=drivesdk) · [Source ZIP](https://drive.google.com/file/d/10PVDhF_7hTscGd35TLbl6kMk1B5wDUN4/view?usp=drivesdk) |
| The Last Delivery first cut with sound | [temp.mp4](https://drive.google.com/file/d/1Bwg4sy1YOeYrqzhNM3_maS2Qs-1XHp1C/view?usp=drivesdk) |
| The Last Delivery two-minute PBS cut | [Master MP4](https://drive.google.com/file/d/1Q-GVsEHozjjSHIjEEqGBWZzdxxSXNKyt/view?usp=drivesdk) · [Source ZIP with cached WAVs](https://drive.google.com/file/d/1o_I1i_0wWrDwHwfOeyUr2YKk6SmfqOkc/view?usp=drivesdk) |
| Revised lid reveal with sound, 7.6 seconds | [Reveal.mp4 and frame evidence](https://drive.google.com/drive/folders/1lvMDtMTsn3ReRqOFgo6TfyySZd9V0Gzt) |
| Dune first cut and cut-two draft | [Both 540p proxies](https://drive.google.com/drive/folders/1KQMYxJFFZ6Po90SkzNP_yq1nUAICtiiL). The two full-resolution originals remain unavailable. |
| Intermediate renders | `Working Renders and Audio` |
| Working source, audio, fonts, scripts, logs and stills | `Source and Audit Files/Pixel-Studio-production-files.zip`. It preserves the source directory structure and excludes video files, which are available separately. |

## Collaboration

Use GitHub branches for code changes and Drive for media. Work in a local clone or worktree. Record the source commit, commands, input assets, exact output paths and verification results in a dated handoff note here after each pass. Use distinct output filenames so an existing cut remains available. Keep the Foundation v3 standard as the read-only reference and use the 134-color candidate for this work. Preserve the constraints on paid calls, publishing and large video pushes.

For the two-minute PBS cut, extract Studio source.zip to a local working directory. Use the included README, cached narration and cue files. Run `python3 -m pbs doctor` and check existing model and font paths before downloading or installing anything. The source package contains the `episodes/delivery` episode. It builds through `python3 -m pbs build episodes/delivery`. Look at the reference and output side by side with sound. Log clearly whether a check came from playback, sampled frames, or audio measurements.

The revised lid reveal is a standalone proof. The full studio cut predates that correction. The proposed Dune and Reacher shared-template proof remains unrendered. The render audit gives the exact scenes and pass criteria.

## Unified v3 candidate

The five-preview candidate is maintained as `episodes/foundation_v3_improved` with the 134-color palette, recast, directional character light, closer framing, court texture and ceremonial props, and larger lit emperor. All five are enabled by default. The shared engine includes the palette reset and exact-color-preserving layer snap, scene lighting in both figure engines, template camera zoom, reusable props, renderer worker initialization and 0.5 dB AAC headroom.

[Combined Foundation preview and comparison](https://drive.google.com/drive/folders/1hHghobxn2C9SmlGHGCpZmi8xDn5lIte2). The new proof contains all 952 picture frames at 1080p, matched to the approved soundtrack. Audio was measured and decoded, and still needs human audition. The first sampled original v3 frame was byte-identical before and after the engine changes. Live → candidate → live restored every original ramp, all 134 candidate colors survived the snap, seven improved frames and three Delivery frames rendered, and the four-worker full preview produced 952 frames.

The complete Delivery master remains its previous cut. The five improvements target the Foundation comparison episode; work to apply their transferable staging and lighting principles to every Delivery scene is pending.

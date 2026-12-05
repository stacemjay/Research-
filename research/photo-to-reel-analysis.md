# R&D: Replicating "photo → AI reel" apps

Reference: a 21s Instories ad ("This app creates reels for realtors"). 720×1280, 30fps, with music.

## 1. Teardown of the reference video

| Time | What happens | Technique |
|---|---|---|
| 0.0–7.0s | Split screen: **"Your Photos"** (static) left, **"AI Reel in one tap"** right. About 1 photo per second: cliff villa, pool, bedroom, outdoor bath. | Before/after framing. Right side = each photo animated with a camera move. |
| ~1.6s, ~2.6s… | Right panel moves: push-in on the pool, lateral slide past palm leaves, rise up a stone arch. Foreground moves faster than background. | Depth parallax / image-to-video. Some shots show geometry not in the source photo (e.g. the arch interior), which points to a **generative image-to-video model**. |
| Between photos | Directional motion-blur whip pans and a dark "swing" blur. | Whip-pan transition. |
| ~7.0s | Split screen bends like a fisheye and becomes full screen. | Barrel/bulge warp transition. |
| 7–19s | Full-screen interiors at ~0.5–1s per shot. Title stays fixed: **THIS APP / CREATES REELS / FOR REALTORS**: tiny tracked sans, big condensed serif caps, tracked sans subtitle. | Beat-cut montage, text over a top gradient. |
| 7–19s transitions | Whip pans (left/right/up), zoom blur, white **light flash**, spin with motion blur. | Classic "CapCut" transition pack. |
| 7–19s camera | Dolly through doorways, orbits round sofas and beds, gentle push-ins, slight rolls. | Mostly generative i2v fly-throughs; some could be 2.5D. |
| 19–21s | Dark end card: logo, wordmark, "Download now for free", store badges. | End card with CTA. |

**Bottom line:** the product is (1) per-photo AI camera motion, (2) a template montage engine with beat-synced cuts and a transition pack, and (3) text and end-card templates. Parts 2–3 are deterministic editing. Part 1 is the only "AI".

## 2. How to get the camera motion: options evaluated

| Approach | Quality | Cost/speed | Faithfulness | Verdict |
|---|---|---|---|---|
| **Ken Burns** (2D zoom/pan) | Flat, obviously a photo | Free, instant | 100% | Too basic: this is what the ad positions against |
| **2.5D depth parallax** (monocular depth + reprojection) | Convincing small moves (push, truck, orbit, crane); near/far separate | Free, local, ~0.1s/frame on CPU | ~100%: never invents content | **Built (default)** |
| **Generative image-to-video** (Kling, Veo, Runway, Luma, Hailuo, Seedance; Higgsfield aggregates several) | True fly-throughs, new angles, through doorways | Paid credits, 5s clip per call, 1–5 min each | Can hallucinate windows, fixtures, views | **Supported as optional hero-shot clips** |
| Single-image 3D (Gaussian splat / 3D-photo inpainting) | Bigger moves than 2.5D, still faithful-ish | GPU, heavy deps | Good | Future work |

Recommended production mix: **2.5D for most shots, generative only for 1–3 hero shots**, each reviewed.
For listings, keeping the photos faithful matters. AI-altered property media can break MLS rules or local advertising rules, so check the rules for your market and disclose where they require it.

## 3. What was built: `skills/photo-to-reel`

A Claude Code skill = `SKILL.md` (workflow and creative rules for Claude) + a render engine.

- **Planning (Claude)**: Claude looks at each photo, orders a hook-first walk-through and picks a camera move per subject.
  It also sets transitions to match motion direction, pacing to the music, and the title/end-card copy. The output is a `plan.json`.
- **Engine (`photo2reel.py`, Python + OpenCV + ONNX Runtime + ffmpeg)**:
  - Depth Anything V2 Small (ONNX, CPU) gives a depth map. It's dilated so foreground edges stretch into the background instead of tearing.
  - Depth-aware backward warp, with a fixed-point refinement so depth is sampled at the output pixel. 14 camera moves.
  - Transitions: whip ×4 directions, zoom blur, spin blur, light flash, lens warp, fade.
  - Beat tracking: spectral-flux onset envelope, autocorrelation tempo, grid phase fit, latency compensation.
    Verified 123.8 BPM on a 124 BPM test with ≤10ms phase error. Cuts snap to every Nth beat.
  - Title layer (Instrument Serif + Montserrat, OFL), compare intro (the ad's split screen), animated end card.
  - Grade presets via LUT, ffmpeg vignette + grain, H.264 High/yuv420p/faststart, AAC music with fade-out.
  - Any shot can take an external AI clip (`"clip"`), which is cover-cropped, speed-ramped, graded to match and beat-cut.
- **Performance**: 1080×1920, 11s reel with 9 photos renders in ~42s on 4 CPU cores. `--preview` (540×960) takes ~11s.

## 4. Known limits and next steps
1. **Disocclusion**: large moves stretch background behind foreground objects.
   Next: LaMa inpainting of the occluded layer (ONNX), i.e. a two-layer 3D-photo approach.
2. **Auto shot planning** depends on Claude viewing the photos (fine inside a skill).
   A standalone app would need a room classifier (CLIP) + rules from `shot-planning.md`.
3. **Music**: no bundled library. The user supplies a licensed track, or adds a trending sound in-app while the reel is cut to its BPM.
4. **Speed ramps** (slow-mo into fast whip) and **match cuts** would add polish.
5. **Pipeline integration**: brand copy via the Bloom content skills, publishing via Blotato, hero clips via Higgsfield.
6. A UI (upload photos → pick template → render) could wrap the engine as a web app.

---
name: photo-to-reel
description: Turn a set of still photos (property listings, travel, venues, products) into a vertical 9:16 "AI reel" with cinematic camera moves, beat-synced cuts, whip/zoom/flash transitions, a title overlay, an optional "Your Photos vs AI Reel" split-screen intro and an end card. Use whenever the user wants to make a reel, TikTok, Short or listing video from photos, "animate these photos", "make these pictures move", or replicate one-tap photo-to-reel apps (Instories, CapCut templates, etc.).
---

# Photo → Reel

Makes a 1080×1920 MP4 from photos. Claude handles the creative direction (shot order, camera moves, pacing, copy).
`scripts/photo2reel.py` renders it locally: depth-based 2.5D parallax, transitions, typography and the H.264 encode.
Any shot can also use a real AI image-to-video clip instead of the local move.

## 0. One-time setup

```bash
pip install opencv-python-headless onnxruntime numpy pillow   # ffmpeg must be on PATH
bash <skill>/scripts/get_models.sh                             # depth model, ~99 MB
```
Without the model, renders still work but parallax falls back to a flat "floor is near" guess.

## 1. Gather inputs (ask only for what's missing)

- **Photos**: 6–15 is ideal. Use the highest resolution available.
- **Purpose and copy**: listing (address/name, beds·baths·price, agent CTA), travel (place, hook), or other.
  For Honey Bloom brand copy, use the `bloom-method-content` / `viral-hooks` skills to write the words; this skill only places them.
- **Music** (optional): a file the user has rights to. Cuts snap to its beats.
  Trending sounds are usually added in-app at posting time. In that case render with the track's BPM (`"bpm"`) so cuts still land on the beat.
- **Style**: grade `bright` (airy real estate), `warm` (luxury/travel), `moody`, `punchy`, `natural`.
- Whether they want the **compare intro** (static photo vs moving version, like app ads). It's good for "look what we do" agency posts but usually not for a listing itself.

## 2. Plan the shots (this is the "AI" step: look at every photo)

View each photo, then write `plan.json` (schema: `references/plan-schema.md`). Rules of thumb (full table: `references/shot-planning.md`):

- **Order**: hook first (the single most striking frame: view, pool, facade at dusk), then a walk-through
  (arrival → living → kitchen → bedrooms → baths → outdoor), then a closing hero shot.
- **Move per subject**: corridor/doorway → `push_in`. Wide room → `truck_left/right`.
  Strong centre subject (island, bed, tub) → `orbit_left/right`. Tall facade/tree → `crane_up`.
  Exterior or aerial → `reveal` / `crane_down`. Panorama → `pan_left/right`. Detail → `drift` / `spin_in`.
  Alternate directions so consecutive moves don't repeat.
- **Pacing**: 0.6–1.2s per shot. With music, `beats_per_cut` 2 at 110–130 BPM (1 for very slow songs). The hook shot can run 1.4s.
- **Transitions**: match the direction of motion (a `truck_right` shot exits well on `whip_left`).
  Use `zoom` after a push-in, and `flash` or `fade` for mood changes. `warp` takes the compare intro into full screen.
  Keep it to 3–4 transition types per reel.
- `strength` 0.6–1.4 scales a move. Lower it for busy photos with thin foreground objects (plants, chair legs), where parallax tears.

Start from `--write-plan` if useful:
```bash
python3 <skill>/scripts/photo2reel.py --photos ./photos --title "Ocean House" --write-plan plan.json
```

## 3. Render: preview first, then full

```bash
python3 <skill>/scripts/photo2reel.py --plan plan.json --preview   # 540x960, fast
python3 <skill>/scripts/photo2reel.py --plan plan.json             # 1080x1920 final
```
Expect about 4s of render per second of output at 1080p on 4 CPUs. Check the preview by extracting a contact sheet:
```bash
ffmpeg -i reel.mp4 -vf "fps=4,scale=135:-1,tile=10x4" -frames:v 1 sheet.png
```
Look at the sheet yourself. Check for parallax tearing on edges, titles over busy areas and the beat feel.
Then adjust `strength`, motion, order or title position and re-render.

## 4. Optional: real generative motion for hero shots

Local 2.5D gives subtle, faithful motion. For true fly-through moves (new angles, camera travelling through a doorway) use an image-to-video model.
Higgsfield is connected in this workspace; Kling, Veo, Runway, Luma, Hailuo and Seedance also work.
1. Pick 1–3 hero photos. Use prompts from `references/ai-video-prompts.md`.
2. **These cost credits.** Get a cost estimate (e.g. Higgsfield `estimate_video_cost`) and the user's OK before generating.
3. Download each MP4 to `clips/` and set `"clip": "clips/hero.mp4"` on that shot (plus `speed` 1.2–1.6 for snap, `clip_start`).
   The engine cover-crops it to 9:16, grades it to match and cuts it on the beat with the rest.
4. Review every AI clip for invented or altered features (extra windows, changed views, warped fixtures).
   For property listings that can be misrepresentation. Drop the clip, or use the local move for that photo.

## 5. Deliver

Give the user the MP4 path. Also give a suggested caption/hook, written via the brand skills if it's for HBD or Travels.
Posting is a separate step (e.g. Blotato). Confirm the account before publishing anything.

## Files
- `scripts/photo2reel.py`: render engine (`--help`)
- `scripts/get_models.sh`: depth model download
- `references/plan-schema.md`: every plan field
- `references/shot-planning.md`: subject → move/transition/pacing table, example plans
- `references/ai-video-prompts.md`: image-to-video prompt library
- `assets/fonts/`: Instrument Serif and Montserrat (OFL)

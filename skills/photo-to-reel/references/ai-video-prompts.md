# Image-to-video prompt library

Use these with any image-to-video model (Higgsfield, Kling, Veo, Runway, Luma, Hailuo, Seedance).
Upload the photo as the first frame and keep the prompt about **camera motion, not content**. The less you describe the scene, the less the model invents.

## Base template
```
<CAMERA MOVE>, smooth gimbal motion, real estate cinematography, photorealistic,
keep architecture, furniture and layout exactly as in the image, no people, no new objects,
natural daylight, 24fps, no text
```
Negative (where supported): `warping, morphing walls, extra windows, changing furniture, people, text, watermark, fisheye`

## Camera moves
| Goal | CAMERA MOVE text |
|---|---|
| Walk-in | `slow steady dolly forward into the room` |
| Doorway fly-through | `camera glides forward through the doorway into the next space` |
| Orbit | `slow 20 degree orbit to the left around the <island/bed/table>, subject stays centred` |
| Slide | `lateral tracking shot moving right, parallax between foreground and background` |
| Aerial reveal | `drone pulls back and rises to reveal the property and surroundings` |
| Facade | `low angle crane up revealing the full facade` |
| Pool/view | `camera drifts toward the infinity edge revealing the ocean view` |
| Detail | `macro slow push in, shallow depth of field` |

## Settings
- Duration 5s (shortest). The reel uses ~1s of it, so set `speed` 1.3–1.6 and `clip_start` to the smoothest part.
- Aspect: generate 9:16 if offered, otherwise the source aspect. The engine cover-crops either way.
- Use the cheapest/fast tier for drafts and the high tier only for the 1–3 hero shots.

## Review checklist (listings)
- [ ] No added or removed windows, doors, fixtures or rooms
- [ ] Views out of windows unchanged
- [ ] No warping on straight lines (door frames, countertops)
- [ ] No people or text appeared

If any box fails, re-roll or fall back to the local 2.5D move.
Altered imagery in listings can break MLS rules or misrepresent the property: check the local rules and disclose AI-enhanced media where they require it.

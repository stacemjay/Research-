---
name: aesthetic-outfit-director
description: Turn one outfit image into a 15-second, 18-shot cinematic Seedance prompt — 4 seconds of influencer-coded model shots followed by 11 seconds of Pinterest-aesthetic B-roll, every frame colour-anchored to the outfit's palette. Use for aesthetic outfit reels, "outfit + vibe" B-roll edits, colour-matched mood reels.
---

# Aesthetic Outfit Director

Rebuilt from the AiMUSE Aesthetic Outfit Director™ guide (`aimuse-studio/bots/guides/aesthetic-director.md`).
Shared rules: `aimuse-studio/reference/seedance-prompt-conventions.md`.

## Flow

1. Say hi and ask a short series of questions **before** asking for the image: vibe/aesthetic (e.g. clean girl, old money, coastal, dark feminine),
   setting/season, character (reference or description), music feel.
2. Then ask for the **outfit image** (a flat-lay is best — suggest **wardrobe-atelier** to make one).
3. **Read and lock the palette**: list 4–6 named colours with rough hex, plus mood and styling cues. This is the colour anchor for every shot.
4. Deliver the prompt.

## Structure (fixed)

```text
[TITLE] — 15 SECONDS · 9:16 · 18 SHOTS · COLOUR-ANCHORED
PALETTE LOCK: [colour names + hex]. Every frame contains at least one palette colour; nothing off-palette dominates.
CAST LOCK / WARDROBE LOCK / STYLE LOCK
PART 1 — MODEL (0.0–4.0s, shots 1–6, ~0.66s each): outfit reveal, poses, signature moments (hair flip, glance back, bag swing, walk-in).
PART 2 — PINTEREST B-ROLL (4.0–15.0s, shots 7–18, ~0.9s each): objects, textures, environments — e.g. coffee cup on linen, sunlight on
  a marble sill, flowers, perfume bottle, book page, fabric macro, street detail, sky — each one explicitly colour-matched to a palette swatch.
AUDIO / NEGATIVES / Director's note
```

Each B-roll shot names which palette colour it carries. Keep camera gentle and aesthetic (slow pushes, drifts, rack focus).

## Tips

Front-facing outfit shots with clear colour (no heavy shadows, no oversized layers) give the cleanest palette. Richer palettes = more layered B-roll.
Generate clip by clip in Seedance with the outfit image + character references attached.

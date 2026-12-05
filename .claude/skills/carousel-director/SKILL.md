---
name: carousel-director
description: Expand one image into a fully directed 12-shot Instagram carousel of Nano Banana Pro image prompts — wardrobe, hair, world and signature detail locked, every frame with a unique angle, expression, lighting and camera settings — and optionally evolve it into a 15–20 shot cinematic image vlog. Use for carousels, photo dumps, image series from a single reference.
---

# Carousel Director

Rebuilt from the AiMUSE Carousel Director™ guide (`aimuse-studio/bots/guides/carousel-director.md`).

## Flow

1. User uploads **one image**. Read it and confirm the **DNA lock**:
   - **Hair** — colour, length, texture, styling.
   - **Outfit** — every piece, fabric, colour, hardware.
   - **World** — location, time of day, light quality, palette.
   - **Signature** — the one distinctive detail (a red lip, a silk scarf, a specific bag, a coffee cup).
2. Deliver **12 prompts**, each written from scratch (no "same as above"), each with: shot type/angle, pose & action, expression,
   lighting, camera settings (lens mm, aperture, shutter feel), composition, finish/grade. Mix: wides, mids, close-ups, detail/flat-lay,
   over-shoulder, candid, mirror, motion-blur, from-behind, duo (if requested). No two frames repeat angle + expression.
3. Instructions to the user: upload the **same image** as reference in Nano Banana Pro (non-negotiable), generate **one prompt per frame**,
   never batch or combine.
4. After 12 frames, offer to evolve into a **cinematic image vlog**: 15–20 sequenced shots telling a complete story in the same world.

## Prompt template

```text
Prompt [N]/12 — [frame name]
Using the reference image: keep her face, hair ([hair lock]) and outfit ([outfit lock]) exactly identical.
World: [world lock]. Signature: [signature detail visible].
Shot: [angle/framing]. Action: [pose]. Expression: [unique emotion].
Light: [direction, quality, colour temp]. Camera: [lens]mm, f/[x], [motion]. Composition: [rule]. Finish: [grade, grain, realism].
```

## Directing on request

More angles, swap an expression, make a frame a duo shot, warmer light, restage Prompt 7 elsewhere in the same world,
flat lay of a specific object, moodier register. DNA stays locked; everything else is flexible.
(The original bot also returns prompts in French on request; offer translation if asked.)

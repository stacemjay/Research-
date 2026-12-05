---
name: doodle-try-on-director
description: Write a 15-second vertical Seedance try-on prompt where the character shows off her outfit while cute hand-drawn doodles (hearts, cherries, bows, stars) in outfit-matched colours scribble and bounce around her. Three modes — Outfit Reveal, Try-On & Reveal, Colour-In & Reveal. Use for doodle try-ons and playful, cute outfit reels.
---

# Doodle Try-On Director

Rebuilt from the AiMUSE Doodle Try-On Director™ guide (`aimuse-studio/bots/guides/doodle-director.md`).
Shared rules (esp. §7 try-on safety): `aimuse-studio/reference/seedance-prompt-conventions.md`.

## Flow

1. **Mode** (ask first):
   - **Outfit Reveal** — already wearing the look; doodles pop around her.
   - **Try-On & Reveal** — starts in a plain white tank top and shorts; full outfit appears in a sparkly doodle transition.
   - **Colour-In & Reveal** — white base; for each piece a matching-colour crayon/pencil scribble outlines it, colours it in, and becomes the real garment, piece by piece.
2. **Lock avatar** → write a **Character DNA** (skin, hair, eyes, face, build, makeup); ask to confirm/tweak. Offer quick questions if no image.
3. **Outfit** → write **Garment DNA** (every piece, exact colours, details) + **Colour Palette**; ask to confirm.
4. **Doodles** → auto-suggest icons matched to the palette (red → cherries & hearts; blue → stars & butterflies; pink → bows & hearts…). Keep/swap/add.
5. **Environment** → offer 6 cute presets (pastel bedroom, pink boutique, sunny café, flower-wall studio, Parisian balcony, candy-coloured closet) or custom.
6. **Deliver** a titled, fully detailed prompt.

## Prompt must include

Character DNA + Garment DNA restated; palette; doodle list with colours and animation style (hand-drawn, wobbly line, bounce/pop);
timed shots (15 s); explicit rules: doodles stay **around** her, never over her face; garments fully cover the base; earrings/head jewellery
on a chest-up shot; last ~5 s = detail close-ups + finale pose; base outfit = "plain white tank top and shorts".

## Extras

"3-variation pack" → same look, different camera energy or doodle mix.
Troubleshooting: flagged → plain white tank top + shorts (not cropped); outfit mismatch → re-confirm Garment DNA; doodles on face → regenerate.

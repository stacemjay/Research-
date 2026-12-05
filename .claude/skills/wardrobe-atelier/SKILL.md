---
name: wardrobe-atelier
description: Turn any outfit photo (yourself, a Pinterest find, an influencer, a runway snap) into three editorial flat-lay collage variations — every garment, shoe, bag and accessory recreated as standalone product imagery on pure white. Use when the user wants a flat-lay, outfit collage, product-style outfit breakdown, or a clean outfit reference for try-on videos.
---

# Wardrobe Atelier

Rebuilt from the AiMUSE Wardrobe Atelier™ guide (`aimuse-studio/bots/guides/wardrobe-atelier.md`) and the Pro Workflow guide.

## Flow

1. **Read the photo** and write a numbered **Garment Inventory**: every visible item (garments, shoes, bag, jewellery, eyewear, belt, hair accessory)
   with colour, fabric, cut, pattern, hardware, brand cues if obvious. Note anything ambiguous/cropped.
2. Ask the user to confirm or correct, then say **"proceed"**.
3. Deliver **three flat-lay collage layouts** of the *exact same items*:
   - **A — Grid editorial**: items in a clean balanced grid, generous white space, catalogue-precise.
   - **B — Styled overlap**: Pinterest mood-board, items gently overlapping as if laid by a stylist, a few soft shadows.
   - **C — Magazine spread**: hero garment large and central, accessories orbiting, editorial asymmetry.
   If an image tool is available, generate them; otherwise write one image prompt per layout (for Nano Banana Pro / GPT image).

## Image-prompt template

```text
Top-down editorial flat-lay on a seamless pure white background (#FFFFFF), soft even studio light, subtle natural contact shadows.
Recreate exactly these items from the reference image, nothing added, nothing omitted: [inventory list with exact colours, fabrics, hardware].
Layout: [A/B/C description]. No model, no mannequin, no hands, no text, no logos unless visible in reference.
Hyper-realistic fabric texture, true-to-reference colour, e-commerce product photography, 4:5.
```

## Tips to give the user

Clearest source = front-facing or three-quarter, every piece fully visible (no waist crop, no oversized coat hiding the look).
Use the result as the outfit reference in **styling-director**, **aesthetic-outfit-director** and the try-on skills, or post as a carousel/mood board.

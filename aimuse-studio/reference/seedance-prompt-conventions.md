# Seedance / Nano Banana Prompt Conventions (shared reference for all AiMUSE-derived skills)

This is a **reconstruction**, written from (a) everything the AiMUSE Studio publishes about its bots
(`aimuse-studio/bots/guides/`) and (b) structural analysis of the 1,179 library prompts
(`aimuse-studio/prompts/`). It is not the bots' private system instructions, which are not published.

## 1. What the library tells us (stats across 1,179 prompts)

| Pattern | Share | Takeaway |
|---|---|---|
| `9:16` vertical | 84% | Default to 9:16 vertical unless told otherwise |
| `15 seconds` | 83% | 15 s is the default length; 20 s and 30 s are the next most common |
| `hyper-realistic` | 57% | Opening quality anchor |
| `Setting:` block | 57% | Always a dedicated, dense environment block |
| `Outfit (her):` / `Outfit (him/bestie):` | 30% | One outfit block per character |
| `Six distinct shots` + `Shot 1 (...)` | 45–52% | Default 6 shots for 15 s, each with a camera tag in parentheses |
| `Dialogue:` | 66% | Short quoted lines, attributed per character |
| `lip-sync` | 34% | Closing line asks for precise lip-sync when there's dialogue |
| `Sound:` / `Grading:` | 7–10% | Longer cinematic prompts end with sound design + grade |
| `Comedy note:` / `UGC note:` | parody / UGC | Performance direction appended at the end |

Prompts open with a verb + register: "Generate a hyper-realistic…", "Write a viral…", "Create a cinematic…",
"Direct a 30-second…".

## 2. House prompt skeleton (Seedance 2.0 / 2.5 video)

```text
[TITLE IN CAPS] — [LENGTH] SECONDS · 9:16 · [REGISTER]

=== CAST LOCK ===
@Image1 = [Name]: [skin tone], [hair colour + style], [eyes], [face shape], [build], [signature makeup].
Face, hair and body stay identical in every shot.

=== WARDROBE LOCK ===
[Every garment in wearing order: fabric, colour, cut, hardware, shoes, jewellery, bag.]
Outfit stays identical in every shot unless a change is scripted.

=== ENVIRONMENT LOCK ===
[Place, time of day, 4+ named materials/objects, light quality.]

=== STYLE LOCK ===
Hyper-realistic, [grade], [lens/film language], skin pores and fabric texture visible, smooth [gimbal/handheld] movement.

=== SHOT LIST ===
Shot 1 (0.0–2.5s · [camera move]): [action/blocking]. [Lighting note]. Dialogue: '…'  Audio: …
Shot 2 (…): …
… (6 shots for 15 s by default — see register table)

=== AUDIO ===
[Music bed, foley hits synced to key actions, dialogue clean and upfront.]

=== NEGATIVES ===
No face drift, no outfit change unless scripted, no extra people, no text/watermarks, no warped hands,
nothing covering her face.

Director's note: [the one riskiest shot + exactly how to fix it if it fails].
```

## 3. Registers (from the Seedance 2.5 Director guide)

| Register | Shots per 20 s | Camera | Light |
|---|---|---|---|
| Cinematic | 12–14 | Cranes, orbits, push-throughs, a named transition on every cut | Light choreographed as performance |
| Natural | 8–10 | Handheld follows, drifts, walk-alongs | Available light, real skin, no grade |
| Slow | 5–6 | Creeping pushes, lazy arcs, drifts | One soft light, muted palette |

Scale shot counts to length (15 s ≈ 0.75×). **The camera moves in every shot of every register** unless the user asks for locked-off.

## 4. Brief-quality rules (apply before writing)

1. **Specific over vague** — a place, a time, a material, an attitude.
2. **One physical event** to slow down (something spills, shatters, falls, sprays or scatters).
3. **One thing changes** — light, wardrobe, location or time. Minimum one.
4. **Nouns over adjectives** — "marble, gold hardware, rain on black stone", never "luxury vibes".
5. **Name the fabric**, not just the colour ("liquid satin, mirror finish").
6. Describe the *structure* of a reference video, never imitate a named creator.

## 5. Dialogue rules (from Reality TV + Seedance 2.5 guides)

- One short line per shot at most; not every shot speaks.
- 2–4 lines across a 15 s clip; each line ~5–9 words.
- Flag which shots contain speech and advise generating those 2–3× to pick the cleanest lip-sync.

## 6. Reference-image tagging

- Seedance reads `@Image` tags **positionally** — upload order must match tag order.
- UGC: `@Image1` is usually the product, `@Image2` the character.
- Recommend 3–5 face angles, 2–3 outfit shots (on body + fabric close-up), 1–2 location, 1 colour/grade still.
- In Higgsfield/Seedance UIs, users can type "@" beside a character's description to attach saved elements (character, voice, outfit).

## 7. Try-on safety (from Doodle / Draw-On / Paint Splash guides)

- Base outfit for reveal modes = **"plain white tank top and shorts"** (not cropped; avoid "skin-tone" or "minimal" wording) — this avoids moderation flags.
- Each garment must fully cover the base; nothing of the base visible in the final look.
- Effects (doodles, paint, sketches) never land on or obscure the face.
- Head-level jewellery is shown on a chest-up shot so the full head stays in frame.
- Final ~5 s reserved for detail close-ups + finale pose.

## 8. Standard follow-up offers (end every delivery with these)

- 🎞 **Part two** — same character & palette, inverted (night→day, arriving→leaving).
- 🔁 **Different world** — same concept, new setting.
- 🎀 **Reference checklist** — exact images to upload, in tag order.
- 🎲 **3-variation pack** — same look, different camera energy.

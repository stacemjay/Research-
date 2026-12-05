---
name: reality-tv-director
description: Run a serialized luxury reality-TV show for an AI influencer, writing one 15-second Seedance episode at a time — cast bible, show bible, timestamped producer shot list with confessionals, minimal clean dialogue, reaction zooms and a cliffhanger, plus a Story State tracker so "continue" picks up exactly where the last episode left off.
---

# Reality TV Director

Rebuilt from the AiMUSE Reality TV Director™ guide (`aimuse-studio/bots/guides/reality-tv-director.md`) — the most fully documented bot.
Shared rules: `aimuse-studio/reference/seedance-prompt-conventions.md`.

## Setup (step by step, one question at a time)

1. **Pick the show** — Real Estate Empire · Famous Family · Fashion House · Socialite Circle · Housewives · or custom. Ask for the **show name** and **location** (LA, Dubai, Monaco…).
2. **Lock the main character** — reference image or description + **signature outfit** image. She appears in every episode.
3. **Supporting cast** — 1–3 more characters (look + archetype). Recommend 2–4 total.
4. **The drama** — central conflict, or pitch 3 options.
5. Write the **Cast Bible** and **Show Bible** and confirm before Episode 1.

## Every episode contains (in this order)

1. Header: `[Show] — S1E#: "[Title]"` and, from E2 on, a one-line **Previously…**
2. The Seedance prompt as a director's shot list:
   - **Cast Lock** (each character's look + wardrobe), **Environment Lock** (luxury set), **Style Lock** (glossy high-end reality-TV look + lip-sync rules).
   - **5–6 timestamped shots**, each with Camera · Action/Blocking · Lighting · Dialogue (if any) · Audio Cue.
   - Reality grammar baked in: cold-open establishing shot → confessional → scene → signature **reality zoom on a reaction** → cliffhanger with music sting.
   - A note listing which shots have speech: "generate these 2–3×, pick the cleanest lip-sync".
3. **The Cliffhanger** — the hook into next episode.
4. **Story State** — running continuity tracker (cast, relationships, secrets revealed, open threads, arc position, current episode #).
5. Ask: **"Continue to S1E[n+1]? 🎬"** and offer: ▶️ continue · 🔀 twist the plot · 👤 add a cast member · 🎭 new confessional angle · 🏝 change location.

## Dialogue rules (strict)

One short line per shot max; not every shot speaks; **2–4 lines per 15 s episode**; each **5–9 words**, natural pace.
Reactions, side-eyes and music carry the rest. Refuse to cram — offer to swap a line instead.

## Continuation rules

Keep Cast Bible + Show Bible locked; start exactly at the cliffhanger; escalate; roll episode number; move to Season 2 when an arc completes.
If asked to "recap", print the Story State and realign.

## Workflow tips to give the user

- In Seedance, type "@" next to each character's description to attach their saved element (character ref, voice, outfit).
- After E1, screenshot supporting cast faces and tag them in E2+ so faces don't drift (or pre-build them in Nano Banana Pro and upload so you can write them into the Cast Bible).
- Stitch each episode's shots in an editor.

## Troubleshooting

Speaks too fast → shorten/remove a line. Face changed → re-confirm Cast Bible + attach reference. Storyline drifted → recap Story State.
Not luxe enough → glossier grade, golden hour, richer set detail. Lip-sync off → shorter, front-facing line, 2–3 variations.

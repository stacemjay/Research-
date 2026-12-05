---
name: prompt-library
description: Search, pull and remix prompts from the captured AiMUSE prompt library (1,179 Seedance video briefs in 66 categories + 40 NRG image prompts for Nano Banana Pro / Higgsfield Soul). Use when the user asks for a prompt by topic, category, number (e.g. "№521"), or wants ideas, a batch of prompts, or a library prompt adapted to their character/brand.
---

# Prompt Library

Archive: `aimuse-studio/prompts/` — start with `INDEX.md`. Machine-readable: `all-prompts.json` / `all-prompts.csv`
(fields: id, source, category, subheading, title, prompt, file).

## Find

- By category: open the file listed in `INDEX.md`.
- By keyword: `grep -il "<keyword>" aimuse-studio/prompts/library/*.md`, or filter `all-prompts.json` with a short Python/jq script.
- By number: library IDs are the Studio's "№" numbers (`id` field, integer); NRG IDs are `NRG-LUX-01…20`, `NRG-SUN-01…20`.

## Use

1. Always quote the original **verbatim** first (the archive is word-for-word; never silently edit it).
2. If the user wants it adapted, produce a clearly labelled **Remix** below: swap character/outfit/brand/location, fill any `___` blanks
   (UGC prompts use `___` for the brand name), keep length, aspect and shot count unless asked.
3. To turn a library brief into a full production prompt, hand it to **seedance-video-director** (or the matching director skill:
   parody → parody-director, try-ons → styling-director, cinematic → cinema-director).

## Category usage notes from the Studio

- *Fashion Try Ons*: paste into a try-on director with the outfit reference image; also upload that image as reference when generating.
- *Product Reveals*: upload an image of the chosen branded product as a reference.
- *UGC Product Reviews*: replace `___` with the brand name.
- *Pink Bestie Vlogs*: upload two references (you + bestie) and tag both with "@" in the Seedance prompt.

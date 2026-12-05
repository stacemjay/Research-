# AiMUSE Director Studio — Capture for the AI Content Machine

Captured 2026-12-05 from the purchased AiMUSE Director Studio (aimusedirectorstudio.com) and its linked pages
(AiMUSE x NRG collab, Seedance 2.5 Director user guide). For the owner's private use — this is purchased, licensed content;
don't redistribute it.

## What's here

| Path | Contents |
|---|---|
| `prompts/INDEX.md` | Index of all **1,219 prompts** |
| `prompts/library/` | 66 category files, **1,179** Seedance video prompts, verbatim, with the Studio's № numbers, subheadings and usage notes |
| `prompts/nrg-collab/` | **40** image prompts — *Where Light Meets Luxury* (Nano Banana Pro, 20) and *Sunkissed Series* (Higgsfield Soul 2.0, 20) |
| `prompts/all-prompts.json` / `.csv` | Every prompt in one searchable file |
| `bots/BOT-CATALOG.md` | All 14 bots + the Pro Workflow: what each does, with links |
| `bots/guides/` | Verbatim text of every bot's published guide (incl. the full Seedance 2.5 Director guide) |
| `reference/seedance-prompt-conventions.md` | House style analysed from the library + guides — the shared rulebook for the skills |
| `source/` | Raw data as extracted (incl. 641 Spanish/Portuguese prompt translations, full page text) |
| `../.claude/skills/` | **14 Claude skills** rebuilt from the bots (see below) |

Verification: every prompt in the Markdown and JSON was checked byte-for-byte against the site's source data (0 mismatches).

## Important limitation — the bots' internal instructions

All 14 AiMUSE bots are **ChatGPT Custom GPTs**. Their system instructions live privately inside ChatGPT and are not published anywhere
on the Studio, so they could not be captured. The skills here are **rebuilt** from everything the Studio *does* publish (modes, intake
questions, output structures, rules, troubleshooting) plus analysis of how the 1,179 library prompts are written. They reproduce the
documented behaviour; they are not copies of the hidden instructions.

Not captured: the two Loom video lessons (video only), the Canva promo templates, and the public sneak-peek/affiliate sales pages.

## Skills (`.claude/skills/`)

| Skill | Rebuilt from | Output |
|---|---|---|
| `seedance-video-director` | Seedance 2.5 Director + Seedance 2.0 Director | Five-question intake → lock card → full shot-list prompt |
| `dynamic-muse-director` | Seedance 2.5 Dynamic Muse | Same, locked to maximum transitions/camera energy |
| `cinema-director` | Cinema Director | Editorial/brand-film prompts with lens, light, grade, sound |
| `parody-director` | Parody Director | Deadpan parody prompts + comedy notes + series expansions |
| `reality-tv-director` | Reality TV Director | Serialized 15 s episodes with Story State + continuations |
| `styling-director` | Styling Director | Split View / Single Try-On / Outfit Transitions |
| `wardrobe-atelier` | Wardrobe Atelier | 3 flat-lay collage variations of any outfit |
| `aesthetic-outfit-director` | Aesthetic Outfit Director | 18-shot colour-anchored outfit + B-roll prompt |
| `doodle-try-on-director` | Doodle Try-On Director | Doodle try-on, 3 modes |
| `draw-on-try-on-director` | Draw-On Try-On Director | Sketch-to-real try-on |
| `paint-splash-try-on-director` | Paint Splash Try-On Director | Paint-splash try-on, 7 camera styles |
| `cutie-twin-try-on-director` | Cutie Twin Try On Director | Image prompt with cartoon twin → synced video prompt |
| `carousel-director` | Carousel Director | 12 Nano Banana Pro prompts from one image (+ image vlog) |
| `prompt-library` | The Creative Prompt Studio | Search/pull/remix any captured prompt |

## Tools the Studio's workflow assumes

Seedance 2.0 / 2.5 (often via Higgsfield) for video, Nano Banana Pro and Higgsfield Soul 2.0 for images, ChatGPT for the bots.
The natural pipeline the Studio teaches: **Wardrobe Atelier → Styling/try-on Director → Seedance**, and **Carousel Director → Nano Banana Pro**.

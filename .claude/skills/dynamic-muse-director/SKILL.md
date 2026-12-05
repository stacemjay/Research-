---
name: dynamic-muse-director
description: High-energy variant of the Seedance video director — every prompt comes pre-loaded with aggressive transitions and dynamic camera angles (whip pans, snap zooms, speed ramps, orbits, match cuts). Use when the user wants "crazy transitions", "dynamic", "viral transition", or maximum camera energy in a Seedance 2.5 video.
---

# Dynamic Muse Director

Rebuilt from the AiMUSE "Seedance 2.5 Dynamic Muse™" card (`aimuse-studio/bots/guides/dynamic-muse.md`):
"Seedance 2.5's dynamic sister — crazy transitions and dynamic camera angles already programmed in."
The Studio publishes no further detail, so this skill = **seedance-video-director with the dial locked to maximum energy**.

## How to run

Follow `.claude/skills/seedance-video-director/SKILL.md` exactly (five questions → lock card → GO → full block → director's note → three offers), with these overrides:

1. **Skip the "feel" question** — the register is always *Cinematic+* (top of the shot-count range, ~14 shots per 20 s, ~11 per 15 s).
2. **Every cut is a named transition.** Rotate through, never repeating back-to-back:
   whip-pan match · snap-zoom punch-in · speed ramp (slow→fast→slow) · 360° orbit reveal · hand/object wipe across lens ·
   jump-through (she leaps, lands in new look/location) · spin reveal · fabric fill-frame wipe · fall-back-onto-bed cut ·
   mirror push-through · light-flash cut · beat-synced hard cut.
3. **Camera is never static**: each shot names a move *and* an angle (low-angle hero, Dutch tilt, overhead, ground-level tracking, crash zoom).
4. **Freeze-frame or slow-motion accent** on the single physical event (conventions §4.2).
5. Director's note must flag the transition most likely to warp (usually orbits around hair or hands) and give a safer fallback move.

## Inspiration in the library

`aimuse-studio/prompts/library/` → *Viral Transitions*, *Dynamic Transitions*, *Dynamic Vlog Series*, *Makeup Transitions*, *Beauty Transitions*.

# Shot planning playbook

## Subject → move → exit transition
| Photo shows | Motion | strength | Good exit |
|---|---|---|---|
| Exterior / facade hero | `reveal` or `crane_down` | 1.0 | `whip_left`, `zoom` |
| Aerial / drone / coastline | `crane_down`, `pan_right` | 1.0–1.3 | `whip_down`, `warp` |
| Pool / deck with view | `orbit_left`, `truck_right` | 1.0–1.2 | `whip_left` |
| Living room (wide) | `truck_right` / `truck_left` | 1.0 | `whip_left` / `whip_right` (opposite to travel) |
| Kitchen with island | `orbit_left` / `orbit_right` | 1.0–1.3 | `whip_*`, `flash` |
| Bedroom | `push_in` toward bed, or `orbit` | 0.9–1.2 | `zoom` |
| Bathroom / tub | `push_in`, `spin_in` | 0.8–1.0 | `flash` |
| Corridor / doorway / arch | `push_in` | 1.2–1.5 | `zoom` (feels like walking through) |
| Staircase / double height | `crane_up` | 1.0 | `whip_up` |
| Detail / decor / food | `drift`, `spin_in` | 0.7 | `spin`, `flash` |
| Busy foliage, thin chair legs | any; lower strength | 0.5–0.7 | anything |

## Flow
1. **Hook (0–1.5s)**: the most striking photo, ideally with motion and the title on top. Viewers decide in the first second.
2. **Walk-through**: follow a physical path so the viewer builds a mental map.
3. **Rhythm**: alternate wide/close and left/right moves. Every 3–4 shots, change the transition family.
4. **Close**: return to a hero exterior/view with `pull_out`, then the end card.
5. Total length: 8–15s for a listing teaser (loops well), 20–30s for a full tour.

## Pacing with music
- 100–130 BPM: `beats_per_cut: 2` (≈1s shots).
- Fast trending audio (>140 BPM): `beats_per_cut: 2` or `3`.
- Slow/cinematic (<90 BPM): `beats_per_cut: 1`.
- Set `music_start` to the drop so the first cut lands on the hit.

## Travel variant
Same engine. Title as a place hook (kicker "48 hours in", text "Santa Teresa").
Motions lean on `pan`, `crane` and `orbit`. Grade `warm`. End card CTA points to the guide, link or DM keyword.

## Example (listing teaser, 9 shots + card, ~11s at 124 BPM)
```json
{
  "grade": "bright", "music": "track.mp3", "music_start": 8.0, "beats_per_cut": 2,
  "title": {"kicker": "Just listed", "text": "Villa Samsara", "subtitle": "Uluwatu · 4 bed · ocean view"},
  "shots": [
    {"image": "p/pool.jpg",    "motion": "reveal",      "transition": "whip_left", "duration": 1.4},
    {"image": "p/facade.jpg",  "motion": "truck_right", "transition": "whip_left"},
    {"image": "p/living.jpg",  "motion": "orbit_left",  "transition": "whip_right"},
    {"image": "p/kitchen.jpg", "motion": "orbit_right", "transition": "flash"},
    {"image": "p/hall.jpg",    "motion": "push_in",     "transition": "zoom", "strength": 1.3},
    {"image": "p/bed.jpg",     "motion": "push_in",     "transition": "spin"},
    {"image": "p/bath.jpg",    "motion": "spin_in",     "transition": "whip_up"},
    {"image": "p/terrace.jpg", "motion": "crane_up",    "transition": "whip_left"},
    {"image": "p/sunset.jpg",  "motion": "pull_out",    "transition": "fade"}
  ],
  "end_card": {"headline": "Book a private tour", "sub": "Agent · Brokerage", "cta": "DM “TOUR”"}
}
```

# plan.json schema

Relative paths are resolved from the plan file's folder.

```jsonc
{
  "output": "out/reel.mp4",
  "size": [1080, 1920],          // 9:16. [1080,1350] for 4:5 feed posts works too
  "fps": 30,
  "grade": "warm",               // natural | bright | warm | moody | punchy
  "style": {
    "vignette": true,
    "grain": true,
    "font_title": "InstrumentSerif-Regular.ttf",   // file in assets/fonts or absolute path
    "font_body": "Montserrat-Variable.ttf"
  },

  // ---- timing: choose one source of beats (or none → shot durations are used as-is)
  "music": "audio/track.mp3",    // muxed into the output; beats auto-detected
  "music_start": 12.5,           // seconds into the track (start at the drop)
  "bpm": null,                   // set instead of music to cut to a known tempo with no audio
  "beat_offset": 0.0,            // first beat time when using bpm
  "beats_per_cut": 2,            // keep every Nth beat as a cut point

  "title": {
    "kicker": "Just listed",     // small tracked line above
    "text": "Villa Samsara",     // big serif; "\n" for two lines; uppercased unless "uppercase": false
    "subtitle": "4 bed · 3 bath · $2.4M",
    "position": "top",           // top | center | bottom
    "color": "#ffffff",
    "start": 0.3,                // seconds (default: just after compare intro)
    "end": null                  // default: until the end card
  },

  "intro": {                     // optional split-screen like app ads
    "type": "compare",
    "shots": 3,                  // first N shots play inside the split screen
    "left_label": "Your Photos",
    "right_label": "AI Reel in one tap",
    "transition": "warp"         // into full screen
  },

  "shots": [
    {
      "image": "photos/01.jpg",
      "motion": "reveal",        // see list below
      "strength": 1.0,           // 0.5 subtle … 1.5 dramatic
      "focus": null,             // "far" | "mid" | "subject" | 0..1 depth to pin; default per motion
      "duration": 1.2,           // target seconds (snapped to beats if any)
      "transition": "whip_left", // transition OUT of this shot
      "clip": null,              // optional AI video replacing the local move
      "clip_start": 0.0,
      "speed": 1.0               // playback speed for clip
    }
  ],

  "end_card": {                  // optional
    "headline": "Book a private tour",
    "sub": "Agent Name · Brokerage",
    "cta": "DM “TOUR”",
    "logo": "brand/logo.png",
    "bg": "#1b1a1d", "color": "#ffffff", "accent": "#d4af7a",
    "duration": 2.0,
    "transition": "fade"
  }
}
```

## Motions
| name | what the camera does | best for |
|---|---|---|
| `push_in` / `pull_out` | dolly forward/back; near objects grow faster | corridors, doorways, beds, tubs, focal walls |
| `truck_left` / `truck_right` | slide sideways; foreground passes faster than background | wide rooms, kitchens, terraces |
| `orbit_left` / `orbit_right` | arc around the subject; subject pinned, background swings | islands, beds, sofas, pools with a view |
| `crane_up` / `crane_down` | rise/descend | facades, tall ceilings, aerials, staircases |
| `pan_left` / `pan_right` | long sideways travel across wide photos | panoramas, landscape-orientation views |
| `reveal` | starts tight, pulls back and settles | opening hook, exterior hero |
| `spin_in` | push-in that untwists a slight roll | details, energetic beats |
| `drift` | barely-there float | text-heavy moments, end of reel |
| `static` | none | logos, floorplans |

## Transitions (out of a shot)
`cut`, `whip_left`, `whip_right`, `whip_up`, `whip_down`, `zoom`, `spin`, `flash`, `warp`, `fade`.

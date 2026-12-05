# Research

## Photo → AI Reel
Turns still photos into a vertical reel with AI-style camera motion, beat-synced transitions and titles, in the style of one-tap reel apps.

- Findings and approach: [`research/photo-to-reel-analysis.md`](research/photo-to-reel-analysis.md)
- The skill: [`skills/photo-to-reel/`](skills/photo-to-reel/SKILL.md)

### Quick start
```bash
pip install opencv-python-headless onnxruntime numpy pillow    # plus ffmpeg
bash skills/photo-to-reel/scripts/get_models.sh
python3 skills/photo-to-reel/scripts/photo2reel.py --photos ./my_photos --title "Ocean House" -o reel.mp4
```

### Install as a Claude Code skill
Copy `skills/photo-to-reel` into `~/.claude/skills/` (personal) or `<project>/.claude/skills/` (project).
For claude.ai, zip the folder and upload it as a custom skill in Settings.
Then ask Claude: *"make a reel from these listing photos"*.

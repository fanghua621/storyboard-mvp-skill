---
name: storyboard-mvp
description: Turn a video idea into AI-generated storyboard frames and a proposal report, so users align on direction before investing in a finished cut. Use when the user wants to create a video MVP, storyboard, shot list, or video proposal, or says things like "create a storyboard", "为我创建视频 mvp", "做一个分镜".
---

# storyboard-mvp

## Purpose

Produce an intuitive storyboard cheaply and fast, so users avoid the cost of
"spending lots of effort polishing a piece that turns out not to be what the
client/user wanted."

## Hard rules

1. **Never touch the user's original files** — only read the assets they provide; never modify or move existing files in their workspace.
2. **Keep output together** — put everything under `storyboard-mvp-output/<project>/` with a clear structure.
3. **Path transparency** — after every step, tell the user the exact path where the output landed.
4. **Confirmation gates are mandatory** — stop and wait for the user before generating images (gate 1) and before building the report (gate 2).
5. **Follow the user's language** — detect the language the user writes in, and produce every user-facing artifact (questions, `01-input`, `PRD.html`, prompts, report) in that language. Set `manifest.lang` accordingly (`zh` or `en`).

## Runtime directory

All output goes here (never elsewhere):

```
<workspace>/storyboard-mvp-output/<project>/
  .env                      # user fills RUNNINGHUB_API_KEY (gitignored)
  01-input.md               # collected input
  inputs/                   # copies of the user's assets (for image-to-image)
  PRD.html                  # text-only proposal (confirmation gate 1)
  storyboard/<direction>/
    manifest.json
    frames/*.png
  report.html               # full report with images (self-use)
  report-demo.html          # external demo version (optional)
```

## Workflow (8 steps)

1. **Collect input** — guide the user to provide: background, script/material, rules, requirements, expected effect. Ask follow-ups if anything is missing. Write `01-input.md`.
2. **Help fill gaps** — if the user lacks something, help them build it (e.g. no shot script → build one with them step by step). If they decline, skip it.
3. **Break down + propose** — like a professional director, break the script into a director's script. Judge for yourself which dimension is most worth diverging on (narrative angle / visual style / pacing — do not preset it). Produce 2–3 complete, self-consistent, named directions.
4. **Generate PRD.html** — a text-only proposal. Sections: see [references/prd-structure.md](references/prd-structure.md).
5. **Confirmation gate 1** — have the user read `PRD.html`, confirm it, and pick one direction before continuing.
6. **Generate images** — see "Image generation" below. The storyboard must let a viewer grasp the video's intent at a glance without reading the script — technique: insert connecting sub-shots between key narrative nodes.
7. **Confirmation gate 2 + build report** — after frames are generated, wait for the user to confirm them, then run `build_report.py` to produce `report.html`.
8. **Wrap up** — tell the user `report.html` is the self-use version; ask whether to (a) back up the current html; (b) produce an external demo version. The demo version uses `--demo`, which strips internal fields (prompts, reference images) and embeds images as base64 so it is safe to send out.

## Image generation (step 6 detail)

1. Tell the user to fill `RUNNINGHUB_API_KEY` into `storyboard-mvp-output/<project>/.env` (get a key at runninghub.ai or runninghub.cn; or swap to another image API — see the repo README). API usage: [references/runninghub-text-to-image.md](references/runninghub-text-to-image.md) and [references/runninghub-image-to-image.md](references/runninghub-image-to-image.md).
2. Copy the user's assets into `inputs/` (do not move the originals).
3. For the chosen direction, write a prompt per frame and produce `storyboard/<direction>/manifest.json` (schema below).
4. Run: `python <skill>/scripts/generate_images.py storyboard-mvp-output/<project>/storyboard/<direction>/manifest.json --env storyboard-mvp-output/<project>/.env`
5. Frames download into `frames/`; the run is resumable (existing images are skipped).

## manifest.json schema

```json
{
  "project": "project name",
  "subtitle": "subtitle",
  "lang": "zh",
  "direction": {
    "key": "A",
    "name": "direction name",
    "short": "one-line positioning",
    "strategy": "direction strategy",
    "vibe": "vibe keywords"
  },
  "spec": { "aspectRatio": "9:16", "resolution": "2k", "quality": "medium" },
  "frames": [
    {
      "code": "A01",
      "title": "shot title",
      "visual": "visual description",
      "line": "caption / VO",
      "prompt": "full image prompt",
      "reference_images": ["inputs/character-front.png"],
      "image": "frames/A01.png"
    }
  ]
}
```

- `lang` — `zh` or `en`; controls the report's static UI labels.
- `reference_images` — paths relative to the project root; empty ⇒ text-to-image, present ⇒ image-to-image.
- `prompt` and `reference_images` are internal fields; the external demo report strips them.

## Build the report

- Self-use: `python <skill>/scripts/build_report.py storyboard-mvp-output/<project>/storyboard/<direction>/manifest.json`
- External demo: same command with `--demo`, which writes `report-demo.html`.

## Dependencies

Scripts need Python 3.10+ and: `pip install requests pillow`

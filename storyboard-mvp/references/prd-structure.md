# PRD.html Structure Reference

## What the PRD is

`PRD.html` is a single self-contained HTML file — plain text, no images. It is **confirmation gate 1**: the agent writes it, the user reads and approves it before any image generation starts. Write it in the user's language (match whatever language the user gave the brief in).

The document has exactly eight `<h2>` sections in the order below. Each direction's storyboard lives under its own `<h3>` tab inside section 6. Keep the prose concise and practical; the target reader is someone who will immediately start generating images.

---

## Section 1 — One-line strategy

**Purpose:** Give the reader a single sentence that anchors every decision that follows. It names the creative dimension that separates the directions from each other, and states why this particular video works for this project.

**How to fill it:**
- One sentence only. No sub-bullets.
- Name the narrative device or emotional arc (e.g. suspense-to-reveal, warmth-and-craft, brand-spectacle).
- Connect it to the user's brief: why does this approach serve their goal?
- Place it prominently — above the fold as a callout block or hero statement.

---

## Section 2 — Goals of this round

**Purpose:** Set scope so the user knows what they are approving and what comes later.

**How to fill it:**
- State explicitly: this round produces **storyboard frames only**, not a finished video or video prompts.
- List the concrete deliverables (e.g. "N candidate directions × M frames each").
- State the decision this round enables (e.g. "client picks one direction; that direction gets expanded into full prompts in the next round").
- Include key metadata: aspect ratio, approximate duration, platform/format if known.

---

## Section 3 — Client script breakdown

**Purpose:** Give the agent (and the user) a structured reading of the original script so nothing is lost in translation from words to images.

**How to fill it:**

Render as a table with these five columns:

| Original shot # | Duration | Visual description | Caption / VO | Narrative turn |
|---|---|---|---|---|

- **Original shot #** — the shot number or label from the user's brief (preserve their numbering).
- **Duration** — the time window (e.g. `0-3s`).
- **Visual description** — what the camera sees; one concrete sentence.
- **Caption / VO** — the exact on-screen text or voice-over from the brief (use `—` if none).
- **Narrative turn** — a director's note: what this shot must accomplish emotionally or informationally, and any sub-shots the agent should add between key beats.

---

## Section 4 — Assets & visual anchors

**Purpose:** List every subject, brand element, or product asset that must remain visually consistent across all generated frames. These are the image-to-image reference anchors.

**How to fill it:**
- One entry per anchor. For each, state:
  - Asset name / role (e.g. "main character A", "hero product", "brand logo")
  - Key visual traits that must not drift (colors, costume details, textures, proportions)
  - Which frames it appears in, or a usage rule (e.g. "logo appears only in closing hero frame")
- Include product quantity variants if the project has quantity constraints (see section 7).
- Flag any asset where AI drift is a known risk and note the mitigation (e.g. "use image-to-image reference; do not generate from text alone").

---

## Section 5 — N candidate directions

**Purpose:** Present 2–3 named directions so the user can pick one before any images are generated.

**How to fill it:**

For each direction (e.g. A, B, C):
- **Name** — a short memorable label (e.g. "Mystery-reveal", "Cozy craft", "Brand spectacle").
- **Strategy** — one paragraph: the core creative idea and how it handles the user's brief.
- **Vibe keywords** — 3–5 pill labels that capture the mood and visual style.
- **Three scored dimensions** (scored 0–100 or low/mid/high):
  - Script fit — how closely it follows the user's original script
  - Client accessibility — how easy it is for the user/client to understand and approve
  - Execution difficulty — how hard it will be to generate consistent frames

Mark one direction as the recommended starting point and briefly explain why.

---

## Section 6 — Director storyboard PRD

**Purpose:** Provide the per-frame shot-list intent for each direction. This is the blueprint the image-generation step reads directly.

**How to fill it:**

For each direction, include:
1. **Narrative beat strip** — 4 named beats (hook, transition, process, close-out) with a one-sentence description each. This gives a quick orientation before the full table.
2. **Frame table** — one row per frame, columns:

| Frame ID | Timecode | Scene description | Camera / performance | Quantity / count | On-screen text |
|---|---|---|---|---|---|

   - Frame ID uses a consistent scheme (e.g. `A01`, `A02` … or `01`, `02` …).
   - Timecode is the approximate video timestamp for that beat.
   - Scene description is concrete and visual — what the camera literally sees.
   - Camera / performance notes the shot type and any character action.
   - Quantity / count tracks any enumerable constraint (product count, character count) so QC is mechanical.
   - On-screen text is the caption or subtitle at that moment (`—` if none).

Each direction should have **8–14 frames**. Cover all key narrative nodes; add connecting sub-shots between major beats to ensure visual continuity. The goal is that a viewer who sees only the frame grid, without reading the script, can still reconstruct the full story.

---

## Section 7 — Hard rules & QC

**Purpose:** Document project-specific hard constraints and provide a per-frame checklist the agent runs before handing frames to the user.

**How to fill it:**

**Hard rules sub-section:**
- List any whitelist or blacklist constraints specific to this project (e.g. allowed product quantities, required brand elements, prohibited visual combinations).
- Each rule should be one sentence and binary — either the frame passes or it fails.
- If the project has a quantity whitelist, display it as a labeled count block (value + usage context).

**Per-frame QC checklist sub-section:**

A bullet list of pass/fail checks, for example:
- Without reading the caption, can a viewer identify the main action in this frame?
- Do all characters match their visual anchors from section 4?
- Does the product count fall within the allowed values?
- Is brand identity (logo, colors, signature props) intact and not distorted?
- Does the frame's visual style match the direction's vibe keywords?
- Is the closing "hero frame" clearly communicating the key message (launch date, product name, call to action)?

Adapt the checklist to the specific project constraints; do not leave generic items that do not apply.

---

## Section 8 — Frame generation spec

**Purpose:** Give the image-generation step the exact technical and compositional parameters it needs.

**How to fill it:**

Three sub-sections:

**Aspect ratio & style**
- Aspect ratio and pixel dimensions (e.g. 9:16, 1080 × 1920 for vertical video).
- Visual style description: rendering quality, texture, color palette, lighting mood.
- Any style that must be consistent across all frames regardless of direction.

**Information hierarchy per frame**
- State the priority order for what each frame must communicate at a glance (e.g. character action > product count > brand atmosphere > caption text).
- Note any layout rule (e.g. "captions at bottom third only", "logo in lower-right corner").
- Remind the agent: one action per frame — do not compress multiple story beats into one image.

**First-batch production count**
- How many frames to produce in the first generation pass, broken down by direction.
- State the rationale (e.g. "generate direction A first as the recommended option; generate B and C as low-cost comparison sets").
- Confirm: do not produce video or motion prompts in this round.

---
name: wally-cinematic-visual-style-extractor
description: "Use only when the user explicitly requests wally-cinematic-visual-style-extractor or $wally-cinematic-visual-style-extractor by name. Identify established visual styles, extract reusable style systems, keep/avoid rules, and style-layer JSON templates from references, and validate transfer. Not for assets, storyboards, performance/camera design, or final prompts."
---

# Wally Cinematic Visual Style Extractor

Version: `wally-cinematic-visual-style-extractor@2026-09-14-v1.7-optional-artifacts`

## Core Principle

Treat style as repeated choices, not as a prompt string. Map those choices to established styles before naming anything new. Most references recombine existing movements, genres, design languages, or internet aesthetics.

## Route from the user's actual materials

- Accept prose, scripts, tables, images, videos, moodboards, reference boards, generated samples, brand materials, platform links, partial analyses, contradictory labels, or any mixture.
- Inspect supplied visual references before relying on their captions or claimed style names. Distinguish visible evidence, user decisions, provisional inference, source claims, and material conflicts.
- Do not require an upstream artifact, schema, approval state, identifier system, fixed sample count, or fixed starting stage.
- When a link or source cannot be accessed, state that evidence limit. Continue with the usable material and keep unsupported conclusions provisional.

## Stage 0: Existing-Style Lookup

Before assigning a style name:

1. Search existing art, design, photography, architecture, film, fashion, subculture, and internet-aesthetic vocabularies—preferring museums, archives, professional bodies, scholarship, and established aesthetic indexes.
2. For each established term that affects the result, record a direct source URL or precise offline source note, its direct relevance, and match strength.
3. Separate the canonical style or movement from supporting styles, medium or genre, period cues, and descriptive modifiers; combine established terms when no single term covers the reference.

Do not turn a descriptive phrase into a canonical style name, invent `-ism`/`-core`/hybrid labels without documented prior usage, or confirm terms from unaided memory when lookup is unavailable or sources are insufficient. When unconfirmed: state the limitation directly in ordinary answers; in `Style Lookup Result` report `Canonical match: none confirmed`; in `Analysis Card` use `Canonical status:` + `Uncertainties`; in `Reusable JSON Prompt` use `classification.canonical_status` + `uncertainties`; in artifacts without a canonical-status field (`Three-Stage Brief`, `Transfer Validation`) disclose the limit in `Uncertainties` without inventing extra headings. Give sourced near-matches when available, and label unmatched wording `Working description (non-canonical)` (coin a new name only when the user explicitly asks for naming or branding).

## Three-Stage Extraction Workflow

1. **Constraint Extraction**: Ask what the reference refuses—exclusions, suppressed traits, and immutable conditions whose removal breaks the style. Avoid semantic content: a subject, prop, costume, or location is not a style rule unless it survives across unrelated samples.
2. **Sample Purification**: Compare multiple same-style, different-content samples to remove accidental content and isolate repeated visual choices. With only one sample, mark conclusions provisional and separate likely style rules from single-image artifacts.
3. **System Building & Transfer Validation**: Organize commonalities into reusable controls across `Space / composition` (scale, horizon, density, subject size, negative space), `Light / atmosphere` (source, direction, shadow, practical light, haze/fog/air clarity), `Color / texture` (palette, saturation, contrast, grain, surface finish, material age), and `Rules / constraints` (`Keep`, `Avoid`, prompt order, negative prompt—note that `Analysis Card` promotes `Keep` and `Avoid` to top-level blocks outside Stage 3). Validate by applying the system to a new subject; if it only works on the original content, it is copying rather than style extraction.

## Artifact Routing & Output Rules

For ordinary explanations or short style questions, answer directly in the user's language with the same evidence and established-term checks.

When the user wants a structured product, select the **smallest matching artifact** and read **only that named section** of [style-extraction-templates.md](references/style-extraction-templates.md):

- Style name or classification lookup only: [Style Lookup Result](references/style-extraction-templates.md#style-lookup-result)
- Full evidence-backed extraction: [Analysis Card](references/style-extraction-templates.md#analysis-card)
- Concise three-stage summary: [Three-Stage Brief](references/style-extraction-templates.md#three-stage-brief)
- Reusable style-layer JSON structure (or user-specified schema): [Reusable JSON Prompt](references/style-extraction-templates.md#reusable-json-prompt) (keeps `subject`, `scene`, and `camera` strictly user-supplied or fillable placeholders—see template section)
- Cross-subject portability test: [Transfer Validation](references/style-extraction-templates.md#transfer-validation)

Structured artifact discipline:
- English field labels in the templates are intentionally fixed for cross-tool parsing; preserve exact labels and listed relative order without translating, renaming, bolding, or inventing headings, while writing prose values in the user's language.
- Output a field only when evidence exists or the task needs it. Omit empty headings, lists, JSON keys, standalone `无`/`不适用`, and filler; preserve placeholders only when the user explicitly requests a reusable fillable template.
- Keep one fact in one owning field; use `Uncertainties` only for material evidence limits. Stay structured (never flatten into free prose) and return only the selected artifact with no preface, extra artifacts, or appendix.

## Linear Prompting Guidance

When the user requests a linear/prose fillable prompt string (as distinct from `Reusable JSON Prompt`, which retains its own JSON key order), place concrete controls before abstract descriptors:

```text
[subject and action] + [scene] + [lighting] + [camera/composition/materials] + [style micro-adjustment] + [avoid constraints]
```

Never leave abstract adjectives (`cinematic`, `premium`, `dreamy`, `authentic`, `gritty`, `editorial`) standalone—translate them into visible choices.

## Boundaries & Suite Handoff

- **Owns**: established-style lookup, classification, reference analysis, reusable style rules, style-layer prompt/JSON structures, Keep/Avoid constraints, and transfer validation. Record composition, lens, or camera tendencies only when repeated across evidence or supplied as fixed values; do not author shot sequences, camera paths, timing, action, performance, dialogue, audio, static assets, storyboards, or final image/video prompts.
- **Local sibling specialists** (for mixed cross-module requests, return only the requested visual-style artifact; if a request contains no visual-style product, name the matching specialist below and stop):
  - `wally-cinematic-story-idea-generator` — story pivots & ~10k event-action outlines
  - `wally-cinematic-screenplay-writer` — screenplays, scene logic, dialogue & voiceover wording
  - `wally-cinematic-storyboard-designer` — director scripts, local 3D whitebox previs, scene layout SVGs, shot pollution checks
  - `wally-cinematic-asset-designer` — reusable image assets (`Cxx`/`Gxx`/`CSxx`/`Pxx`/`Pxx-state`/`Sxx`), optional dynamic character video, whitebox visual specs
  - `wally-cinematic-performance-designer` — character performance, intentions, tactics, beats & dialogue delivery
  - `wally-cinematic-camera-designer` — shot framing, camera movement, lighting, imaging look, sound space & final video-prompt assembly
  - `higgsfield-fight-scene` — close-quarters combat beat choreography (explicitly requested only)
  - `wally-cinematic-sound-designer` — post-production SFX spotting, cue auditioning, synced-audio repair & music transitions
  - `wally-cinematic-helper` — cross-module guidance, workflow recommendations & artifact compatibility checks
- **Downstream handoff mapping**:
  - Into `wally-cinematic-asset-designer`: omit style prose whenever a style reference image is bound; never add Style blocks to `Cxx`/`Gxx`/`CSxx` character sheets. (Inspecting supplied reference images here is for style extraction only, distinct from `wally-cinematic-asset-designer`'s ban on Agent visual review of generated asset outputs.)
  - Into `wally-cinematic-camera-designer`: split extracted rules across `STYLE:` (imaging/palette/overall finish), `LIGHT:` (light sources/atmosphere), and `THE SHOT:` (per-shot readable surface/material texture).

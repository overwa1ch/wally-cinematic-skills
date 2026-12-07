# Artifact Compatibility Review

Load only when the user requests a review of how supplied professional products fit together.

## Review the supplied evidence

- Confirm the requested source scenes or scope and which supplied versions the user wants to use.
- Compare shared story facts, character and object identities, space, action order, dialogue, timing, and applicable global style or sound decisions. Check only aspects supported by the supplied materials.
- Check whether existing reference names point to the intended supplied assets (`wally-cinematic-asset-designer` IDs `Cxx` / `Cxx-ref` / `Gxx` / `CSxx` / `Pxx` / `Pxx-state` / `Sxx` / `WBxx` map 1:1 to `wally-cinematic-camera-designer` `@UPPER_SNAKE_CASE` handles in `REFERENCE:`). Preserve confirmed names and platform syntax; missing assets or ambiguous references require the owning specialist's attention only when they affect the requested result.
- When `wally-cinematic-visual-style-extractor` outputs are handed downstream: `wally-cinematic-asset-designer` omits redundant style prose whenever a style reference image is bound (and never adds style fields on character sheets `Cxx`/`Gxx`/`CSxx`), while `wally-cinematic-camera-designer` maps the extracted style across `STYLE:` (overall look/palette/grain), `LIGHT:` (key/fill/color-temperature motivation), and `THE SHOT:` (shot-level physical texture & reaction).
- Accept scene prose, tables, and other specialist formats. An omitted optional field or different layout is not a conflict.
- Preserve the user's approval status. Distinguish a delivered artifact, a visual test, and an approved result.

## Return a useful finding

State whether the supplied products can support the requested next step. For each material conflict, identify the two conflicting passages or assets, explain the practical consequence, and give a copy-ready request for the responsible specialist. Ask for a missing fact only when it changes that decision.

Story or dialogue revisions go to `wally-cinematic-screenplay-writer`; shot-design, local 3D whitebox previs, and scene-layout revisions go to `wally-cinematic-storyboard-designer`; reusable-asset revisions, including optional `Cxx-ref` dynamic character references using selected `Cxx` pages and existing script dialogue, plus `WBxx` whitebox visual/color specs, go to `wally-cinematic-asset-designer`; character performance and dialogue-delivery revisions go to `wally-cinematic-performance-designer`; close-combat beat revisions go to `higgsfield-fight-scene`; camera, imaging, light, sound, video-prompt assembly, and reference-binding revisions go to `wally-cinematic-camera-designer`; post-production SFX spotting, cue auditioning, synced-audio repair, and music-transition revisions go to `wally-cinematic-sound-designer`.

Keep findings separate from the original products. Helper does not reformat or assemble them, rename references, insert fields, or write missing professional content. The specialist's current output contract governs the deliverable.

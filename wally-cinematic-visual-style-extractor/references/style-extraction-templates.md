# Elastic Style Extraction Templates

Follow all Stage 0 citation, non-canonical disclosure, exact-label, omission, and fillable-placeholder rules in [SKILL.md](../SKILL.md). Read only the single section matching the requested artifact; preserve exact English field labels and listed relative order, write values in the user's language, omit unsupported fields/containers (preserving placeholders only when a reusable fillable template is explicitly requested), and return only the selected artifact.

## Style Lookup Result

Use for a style-name, classification, or established-term query without full system extraction. Begin with `Query:`.

```text
Query:
Canonical match:
Supporting established terms:
Medium or genre:
Descriptive modifiers, not style names:
Sources:
- [Established term — direct source URL or precise offline source note — direct relevance — match strength.]
Match strength: [Overall classification strength; each term keeps its own strength in Sources.]
Rejected near-matches:
Working description (non-canonical):
Uncertainties:
```

When no exact term is confirmed, `Canonical match: none confirmed` is a substantive result, not an empty value; include closest sourced terms when available and use `Working description (non-canonical)` only for helpful unmatched wording.

## Analysis Card

Use for a complete evidence-backed extraction. Omit whole sections that carry no distinct information. For `Canonical status:`, use `established | composite | no_confirmed_exact_match`. Under `Established-style lookup:`, repeat the four term lines (`Candidate term` through `Match strength`) once per canonical or supporting established term when composite.

```text
Style name:
Working description (non-canonical):
Canonical status:
Established-style lookup:
- Candidate term:
- Source:
- Direct relevance:
- Match strength:
- Rejected near-match:
Classification:
- Parent style or movement:
- Supporting established styles:
- Medium or genre:
- Descriptive modifiers, not style names:
Source samples:
Style thesis:

Stage 1 - Constraint extraction:
- What the references refuse:
- Immutable conditions:
- Single-image content to ignore:

Stage 2 - Sample purification:
- Cross-sample commonalities:
- Accidental details removed:

Stage 3 - Style system:
- Space / composition:
- Light / atmosphere:
- Color / texture:

Keep:
- [Stable repeated choice.]

Avoid:
- [Excluded or suppressed trait.]

Degrees of freedom:
- Flexible:
- Fixed:

Evidence strength:
- Strong:
- Provisional:

Uncertainties:
```

Use either `Style name` or `Working description (non-canonical)` according to the lookup result. `Evidence strength` is the sole owner of evidence confidence. Do not repeat `Keep`/`Avoid` rules inside Stage 3 blocks.

## Three-Stage Brief

Use when the user wants the extraction summarized through its three stages rather than a full card.

```text
Constraint extraction:
- [Absent, rejected, muted, or non-negotiable traits supported by evidence.]

Sample purification:
- [Cross-sample repeated choices after subject-specific noise is removed.]

System building:
- Space / composition:
- Light / atmosphere:
- Color / texture:
- Rules / constraints:

Uncertainties:
```

Output only stages with substantive content. If a single sample limits purification or lookup is unavailable, disclose that under `Uncertainties` without inventing extra headings.

## Reusable JSON Prompt

Use for a reusable style-layer generation template. Keep valid JSON, preserve listed key order, and omit irrelevant keys and empty containers (placeholder values are allowed only when the user explicitly requests a fillable template). Protected keys: copy `subject`, `scene`, and `camera` only from user-provided material or leave fillable placeholders—never author missing story action, production design, shot design, camera setup, or camera movement. Repeated composition evidence may populate `composition` and `style_rules.keep`; repeated camera or lens tendencies belong in `style_rules.keep`, never in `camera`.

```json
{
  "classification": {
    "canonical_status": "<established | composite | no_confirmed_exact_match>",
    "parent_style": "<documented style or movement>",
    "supporting_styles": ["<documented style, genre, or aesthetic>"],
    "medium_or_genre": "<documented medium or genre>",
    "working_description_non_canonical": "<unmatched working wording only when no exact canonical match>",
    "descriptive_modifiers": ["<visible trait, not a claimed style name>"],
    "sources": [
      {
        "term": "<canonical or supporting established term>",
        "source": "<direct source URL or precise offline source note>",
        "relevance": "<direct relevance to the supplied evidence>",
        "match_strength": "<strong | moderate | weak>"
      }
    ],
    "match_strength": "<overall classification strength: strong | moderate | weak>"
  },
  "subject": "<user-supplied subject and action, or reusable placeholder>",
  "scene": "<user-supplied setting, or reusable placeholder>",
  "composition": "<subject position, viewing order, density, negative space>",
  "camera": "<user-supplied camera value, or reusable placeholder>",
  "lighting": {
    "source": "<where light comes from>",
    "target": "<what it illuminates>",
    "shadow": "<where shadows fall>",
    "ratio": "<contrast or light ratio>",
    "temperature": "<warm/cool/mixed>"
  },
  "color_palette": ["#HEX1", "#HEX2", "#HEX3"],
  "materials": "<surface qualities, grain, reflections, roughness>",
  "environment_language": "<repeated architectural, prop, or cultural/brand design language only>",
  "style_rules": {
    "keep": ["<stable repeated choice, including repeated camera/lens tendencies>"],
    "avoid": ["<excluded trait or model default>"]
  },
  "rendering": "<finish, texture, fidelity, sharpness>",
  "constraints": "<style and quality boundaries not already owned above>",
  "uncertainties": ["<material evidence limit>"]
}
```

When the user specifies a different schema, preserve that schema and apply the same omission rule without wrapping it in an Analysis Card.

## Transfer Validation

Use when testing whether a style system survives a different subject or context.

```text
New subject:
Expected style signals:
Rules that must survive:
Rules that may flex:
Likely failure modes:
Observed transfer result:
Corrections if it drifts:
Uncertainties:
```

Output only fields supported by the proposed or observed test. Do not claim an observed result before a generated sample exists; disclose lookup or evidence limits in `Uncertainties`.

# ADR-007: AI image-generation prompt language — English only

## Status

Accepted (decision recorded ahead of implementation — see Context)

## Context

A future extension to this skill (tracked in
[ROADMAP.md](../../ROADMAP.md) as the not-yet-built "Brand Architect /
Prompt Builder" pipeline) will let an agent generate source artwork
with an AI image model — GPT Image, Gemini, Ideogram, Recraft, etc. —
instead of requiring the user to supply one. That pipeline does not
exist in this repository yet; this ADR is being written *now*,
deliberately ahead of the implementation, because it is a decision
that would be easy to get wrong by default (naively passing the
user's own-language input straight through as the prompt) and hard to
walk back once agents and users depend on the behavior.

Image generation models are consistently reported to follow English
prompts more reliably than other languages, regardless of the user's
own language. [ADR-006](ADR-006-localization-layer.md) already
separates "language the agent talks to the user in" from "language of
project code" — the prompt sent to an image model is a third, distinct
surface that deserves its own explicit answer rather than silently
inheriting the user's locale from ADR-006.

## Decision

Whatever language the user interacts in (per
[ADR-006](ADR-006-localization-layer.md)'s localization layer), the
prompt text sent to an image-generation provider is **always
English**, produced by translating/composing from the structured
inputs (app name, style, target platform) — never a raw passthrough of
the user's own-language message. The user never sees or writes the
English prompt directly; it is an implementation detail of the
pipeline, not a user-facing string.

Conceptually:

```
User (any language)
  -> Localization Layer (ADR-006: reads/writes the user's language)
  -> Brand Architect (interprets intent into structured fields)
  -> Prompt Builder (always emits English)
  -> Image Provider (GPT Image / Gemini / Ideogram / Recraft / ...)
```

## Consequences

- When the Brand Architect / Prompt Builder pipeline is eventually
  implemented, its design must take structured, language-tagged input
  (from the localization layer) and be responsible for English output
  regardless of input language — this is not optional or
  provider-specific, it applies to every image provider integrated.
- This ADR constrains a component that doesn't exist yet. If, once
  built, real usage shows non-English prompts perform comparably for
  a specific provider, that would need a new ADR superseding this one
  with evidence — not a silent deviation.
- `skill/localization/*.json` (ADR-006) must never be reused as the
  source of prompt text; the two are intentionally decoupled.

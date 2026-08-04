# ADR-008: Image-provider integration stays out of this repo's scope

## Status

Accepted

## Context

[ROADMAP.md](../../ROADMAP.md)'s v0.6 describes a pipeline where an
agent generates source artwork via an AI image model (GPT Image,
Gemini, Ideogram, Recraft, ...) instead of requiring the user to
supply one. Building that pipeline raises a question this ADR exists
to answer before any code is written: does *this repository* call an
image-generation API directly, or does it stop one step short of that?

Calling an image API directly would require:

- Picking specific providers and maintaining integrations as their
  APIs change — a maintenance burden disproportionate to this
  project's scope (a branding *asset* generator, not an AI product).
- Handling API keys/credentials, which this project has no secure way
  to manage and which conflicts with staying a stateless, credential-free
  CLI/MCP tool.
- Picking favorites among providers, which cuts against
  [ADR-001](ADR-001-agent-agnostic-skill-format.md)'s agent-agnostic
  principle — an agent already has its own image-generation
  capability (or access to one), typically better integrated and
  authenticated than anything this repo could add.

## Decision

This repository builds the **Prompt Builder** only: a deterministic,
dependency-free function that turns a structured "brand brief" into
an English prompt string (see
[RFC-004](../rfc/RFC-004-brand-architect-prompt-builder.md)). It does
not call any image-generation API, does not depend on any provider
SDK, and does not accept or store credentials.

The calling agent is responsible for:

1. Collecting the brand brief from the user (in their language, via
   [ADR-006](ADR-006-localization-layer.md)'s localization layer).
2. Calling this skill's prompt builder to get the English prompt.
3. Generating the image itself, with whatever image-generation
   capability it has access to.
4. Passing the resulting image to `generate_windows_branding` /
   `branding_gen.py` as `source.image`, same as any other source
   image today.

This is consistent with `skill/SKILL.md`'s existing non-goal ("Do not
use this skill to generate the source artwork itself") — the Prompt
Builder extends that boundary by one step (composing the prompt) but
does not cross it (calling a provider).

## Consequences

- No API keys, provider SDKs, or network calls are added to this
  repository by the v0.6 work.
- If real usage later shows strong demand for a built-in provider
  integration, that would need its own ADR — this decision would need
  to be explicitly superseded, not quietly worked around.
- The Prompt Builder's output quality depends entirely on the brand
  brief's quality; it does no clarification or back-and-forth with the
  user itself (the calling agent does that, in the user's language,
  before building the brief).

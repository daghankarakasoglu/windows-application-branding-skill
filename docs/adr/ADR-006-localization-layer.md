# ADR-006: Localization layer for user-facing interaction

## Status

Accepted

## Context

This skill is used by AI agents on behalf of a human user (see
[VISION.md](../../VISION.md), [ADR-001](ADR-001-agent-agnostic-skill-format.md)).
When an agent collects the information needed to build a manifest —
app name, which asset targets are wanted, background/padding — it is
having a conversation with that human, and that conversation should
happen in the user's own language. Nothing about producing a correct
`.ico` file requires the *interaction* to be in English.

[ADR-005](ADR-005-repository-language.md) fixes the repository itself
(code, docs, ADRs) to English. This ADR is about a different surface
entirely: the strings an agent shows or reads to a human user while
using this skill — which must not be hardcoded in any one language.

## Decision

Add a `skill/localization/` directory of flat key→string JSON files,
one per locale (`en-US.json`, `tr-TR.json`, ...), covering the
strings an agent needs to ask a user for manifest inputs and report
results. Format and key set are specified in
[RFC-003](../rfc/RFC-003-localization-file-format.md).

The manifest schema gains an optional `language` field (BCP-47 tag,
e.g. `"tr-TR"`, default `"en-US"`). `skill/SKILL.md` instructs the
agent: detect (or ask) the user's language, load the matching
`skill/localization/<lang>.json` (falling back to `en-US.json` for any
missing key or missing locale file entirely), and use those strings
when talking to the user — not the engine's own output, which stays
in whatever language the manifest's `appName` etc. happen to be in.

This is a **UI-string** localization layer only. It does not localize:

- Generated file names or file contents (an `.ico` has no language).
- `appName` itself — that's the user's actual app name, verbatim.
- The eventual AI image-generation prompt — see
  [ADR-007](ADR-007-prompt-language.md), a deliberately separate
  decision.

## Consequences

- `branding_gen.py` and `mcp_server/server.py` do not read
  `language` or localization files at all — asset generation is
  language-independent by construction. Localization only affects how
  an *agent* talks to a *user* before/after calling the engine.
- Adding a new locale is additive: one new JSON file, no code change,
  as long as its key set matches `en-US.json` (checked by
  `tests/test_localization.py`).
- If a locale file is missing a key, per-key fallback to `en-US.json`
  is required behavior, not just a nice-to-have — see RFC-003.

# ADR-005: Repository language — English

## Status

Accepted

## Context

This project is meant to be a reference other developers and AI
agents study, not just clone — see [VISION.md](../../VISION.md)'s goal
of being "a reference open-source project Windows developers actually
consult." Code, documentation, and history need to be readable by the
widest possible audience, including contributors and agents that
don't operate in Turkish.

This ADR makes explicit a rule that was already being followed
implicitly since v0.1 (all prior ADRs, RFCs, and code comments are in
English) — writing it down avoids the rule silently eroding as the
project grows, and gives [ADR-006](ADR-006-localization-layer.md) and
[ADR-007](ADR-007-prompt-language.md) a clear boundary to contrast
against.

## Decision

Everything in this repository that is *about the project itself* is
written in English, without exception:

- Source code, identifiers, and code comments
- Documentation: README, VISION, ARCHITECTURE, ROADMAP, WORKFLOW,
  CONTRIBUTING, all ADRs and RFCs
- Commit messages, issue/PR text, CHANGELOG entries

This is distinct from — and does not conflict with —
[ADR-006](ADR-006-localization-layer.md), which is about the
*end-user-facing* strings an agent uses when talking to a human
through this skill. Repository language and user-facing language are
different concerns with different answers.

## Consequences

- Contributions with non-English code comments, ADRs, or commit
  messages should be asked to translate before merge.
- `skill/localization/*.json` (introduced in ADR-006) is the one
  deliberate exception: those *files* live in this English-language
  repository, but their *content* is user-facing text in the target
  locale, not project documentation.

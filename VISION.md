# Vision

## The problem

Every Windows application needs a coherent set of branding assets: a
multi-resolution `.ico`, Store tiles, splash screens, taskbar icons,
favicon variants. Producing this set correctly — right sizes, right
padding, right format, right manifest entries — is a repetitive, easy
to get wrong, poorly documented chore that every Windows developer
re-solves from scratch.

At the same time, AI coding agents (Claude, GPT-based agents, Gemini,
local LLM agents, IDE copilots) are increasingly capable of doing this
kind of asset production work end-to-end — if they are given a clear,
portable instruction set instead of ad-hoc prompting.

## What this project is

**Windows Application Branding Skill** is a portable, agent-agnostic
*skill*: a documented, versioned specification plus a reference
implementation that turns one or more source images into a complete,
correct set of Windows application branding assets.

"Agent-agnostic" is a hard requirement, not an aspiration: the skill
must be usable by any AI agent capable of reading a Markdown
instruction file and running a script or shell command — not only by
Claude. See [ADR-001](docs/adr/ADR-001-agent-agnostic-skill-format.md).

## Longer-term: Windows Developer AI Toolkit

This skill is the first module of a broader, longer-term goal: a
toolkit of well-scoped, well-documented "skills" that give AI agents
reliable, reviewable ways to do the repetitive parts of Windows
application development — branding, packaging manifests, installer
scaffolding, code-signing checklists, and similar mechanical tasks
that are high-value to automate correctly and low-value to reinvent
per project.

Windows Application Branding Skill (v0.1) is the proof of that model:
narrow scope, real usefulness, reference-quality documentation.

## Design principles

1. **Agent-agnostic first.** No skill in this toolkit may assume it is
   only invoked by one vendor's agent. The instruction surface is
   plain Markdown + a documented manifest; the execution surface is a
   plain script with no proprietary SDK dependency.
2. **Deterministic core, flexible edges.** Image generation (the
   creative part) is left to whichever agent or model is doing the
   work. This skill owns the deterministic, easy-to-get-wrong part:
   turning a source image into a spec-correct asset set.
3. **Documentation is the interface.** An agent should be able to
   read `skill/SKILL.md` alone and use the skill correctly without
   reading the implementation.
4. **Reference quality, not a demo.** Every release should be usable
   as a real dependency, not a proof of concept: versioned schema,
   changelog, security policy, contribution process.

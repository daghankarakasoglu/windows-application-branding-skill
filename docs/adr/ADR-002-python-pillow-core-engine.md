# ADR-002: Python + Pillow as the core engine

## Status

Accepted

## Context

The generation engine needs a runtime that is:

- Present or trivially installable in the vast majority of AI agent
  execution sandboxes (cloud agent runtimes, local dev machines, CI).
- Capable of correct, well-tested raster image resizing, padding, and
  multi-frame `.ico` export without hand-rolling image codecs.
- Simple enough that the reference implementation stays auditable by
  both humans and agents reading the source.

Candidates considered: Node.js + `sharp`, .NET (native fit for a
Windows-focused tool, given the maintainer's background), Python +
Pillow.

## Decision

Use Python with the Pillow imaging library as the reference engine.

Reasoning:

- Python is close to universally available in agent execution
  environments (cloud sandboxes and local developer machines alike),
  more consistently than Node or a .NET runtime.
- Pillow has native, well-tested multi-resolution `.ico` export
  (`Image.save(..., format="ICO", sizes=[...])`), which is exactly the
  hard part of this problem.
- A single-file, dependency-light script (`Pillow` is the only
  third-party dependency) keeps the reference implementation legible.

.NET was considered given the maintainer's Windows/.NET background,
but was rejected for the *reference* engine specifically because it
would require a properly boilerplated project (a full C# project,
build step) to run — hostile to agent environments that may not have
.NET pre-installed. A .NET-based provider MAY be added later as an
alternative execution path for the same manifest contract, but it must
not be a prerequisite for using the skill.

## Consequences

- `scripts/requirements.txt` has exactly one dependency: `Pillow`.
- Any future output target should first be attempted with Pillow
  before introducing a new dependency or runtime.
- Agents without Python available cannot use the reference engine
  directly; they can still read `SKILL.md` and implement the manifest
  contract in their own runtime if needed, since the contract (the
  schema) is language-agnostic by design.

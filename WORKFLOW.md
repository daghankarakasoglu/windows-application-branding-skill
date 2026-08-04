# Workflow

## For AI agents using this skill

1. Read `skill/SKILL.md` in full before doing anything else.
2. Produce or obtain source artwork (your own image generation, or a
   file the user supplies).
3. Write a manifest that validates against
   `schema/manifest.schema.json`.
4. Run `scripts/branding_gen.py <manifest.json> <output_dir>`.
5. Read `output/report.json` and confirm every requested target was
   produced before telling the user the work is done.

## For human contributors

1. Fork/branch from `main`.
2. Non-trivial changes (new output target, schema change, behavior
   change) get an ADR in `docs/adr/` before implementation — see
   [ADR-001](docs/adr/ADR-001-agent-agnostic-skill-format.md) as a
   template.
3. Cross-cutting proposals (new module in the toolkit, breaking schema
   change) get an RFC in `docs/rfc/` first, open for discussion via a
   GitHub issue.
4. Run the smoke test (`tests/`) before opening a PR.
5. Update `CHANGELOG.md` under `[Unreleased]`.
6. Follow [CONTRIBUTING.md](CONTRIBUTING.md) for PR conventions.

## Branching and releases

- `main` is always releasable.
- Tags follow `vMAJOR.MINOR.PATCH` (SemVer). The manifest schema has
  its own independent `schemaVersion` field so schema and package
  versions can evolve at different rates — see
  [RFC-001](docs/rfc/RFC-001-manifest-schema.md).
- Every tagged release gets a `CHANGELOG.md` entry before the tag is
  pushed, not after.
- After tagging, regenerate the standalone bundle
  (`python scripts/make_bundle.py`) and attach both the resulting zip
  and its `.sha256` file to the GitHub Release for that tag. Include
  the checksum in the release notes too — see
  [SECURITY.md](SECURITY.md#verifying-a-release-download).

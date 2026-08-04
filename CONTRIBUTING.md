# Contributing

Thanks for considering a contribution to Windows Application Branding
Skill.

## Before you start

- For a bug fix or small improvement, just open a PR.
- For anything that changes behavior, adds a new output target, or
  touches the manifest schema, open an issue first (or add an ADR/RFC
  as described in [WORKFLOW.md](WORKFLOW.md)) so we can agree on the
  approach before code is written.

## Development setup

```bash
python -m venv .venv
. .venv/Scripts/activate   # Windows
pip install -r scripts/requirements.txt
```

## Making a change

1. Create a branch from `main`.
2. Keep the manifest schema (`schema/manifest.schema.json`) and the
   engine (`scripts/branding_gen.py`) in sync — a schema field with no
   corresponding behavior, or behavior with no schema field, will be
   rejected in review.
3. Add or update a fixture in `examples/` if you change output
   behavior.
4. Run the smoke test in `tests/` locally.
5. Update `CHANGELOG.md` under `[Unreleased]`.

## Pull requests

- One logical change per PR.
- Describe *why*, not just *what* — the diff already shows what
  changed.
- Reference the related issue/ADR/RFC if there is one.

## Code of conduct

Participation in this project is governed by our
[Code of Conduct](CODE_OF_CONDUCT.md).

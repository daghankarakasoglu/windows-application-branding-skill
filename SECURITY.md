# Security Policy

## Supported versions

Pre-1.0: only the latest `0.x` release receives fixes.

## Reporting a vulnerability

Please do not open a public issue for security vulnerabilities. Instead,
open a GitHub private security advisory on this repository, or contact
the maintainer directly. Include:

- A description of the issue and its impact
- Steps to reproduce
- Affected version/commit

We aim to acknowledge reports within 5 business days.

## Scope notes

`scripts/branding_gen.py` processes image files supplied by the
calling agent or user. As with any image-processing code, malformed or
malicious input files are a relevant attack surface (decompression
bombs, crafted files targeting Pillow parsing bugs). Keep Pillow
up to date; do not run the engine against untrusted input without
resource limits in front of it.

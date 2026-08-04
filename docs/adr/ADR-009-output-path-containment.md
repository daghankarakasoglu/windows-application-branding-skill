# ADR-009: Output path containment

## Status

Accepted

## Context

A security review found that `appName` was interpolated directly into
output file names (`output_dir / f"{appName}.ico"`, etc.) with no
validation beyond non-empty/length limits. A manifest with
`"appName": "../../evil-escaped"` wrote `evil-escaped.ico` **two
directories above** the requested `output_dir` — confirmed by actually
running it. This is a classic path traversal: arbitrary-location file
write, limited only by the OS permissions of whatever process runs
`branding_gen.py`.

The blast radius is larger than a typical local CLI tool's, because
`appName` isn't necessarily typed by the human running the tool — via
the MCP server ([ADR-004](ADR-004-mcp-server-for-discovery.md)), it
comes directly from whatever MCP client tool call supplied it, which
could be a compromised or careless agent relaying untrusted input
(e.g. a value lifted from a webpage or another user's message) without
review.

A related, lower-severity issue in the same review: `appName` was
interpolated unescaped into XML attribute values in the
`appx-manifest` target's generated fragment
([RFC-002](../rfc/RFC-002-appx-manifest-fragment.md)) — a value
containing `"` or `<` could break out of the attribute and inject
markup into the generated file.

## Decision

Two independent layers, not one:

1. **Input validation** (`validate_manifest`): `appName` may not
   contain `\ / : * ? " < > |` or control characters — the path
   separators (path traversal), plus the rest of Windows' reserved
   filename characters, which otherwise surfaced as an unhandled
   `OSError` deep inside Pillow's `save()` (confirmed: a `"` in
   `appName` crashed with a raw traceback instead of a clean error)
   rather than a clean, actionable `ManifestError`. Enforced in the
   Python validator (the actual runtime check) and documented in
   `schema/manifest.schema.json`'s `pattern` (informational — schema
   validation isn't run by `branding_gen.py` itself; see
   [RFC-001](../rfc/RFC-001-manifest-schema.md)).
2. **Output containment** (`safe_output_path()`): every generator
   builds its output path through this one helper, which resolves the
   candidate path and rejects it if it falls outside `output_dir`.
   This is deliberate defense in depth — even if a future field is
   added and used in a filename without going through the same
   input-validation discipline, containment still catches it.

`appx-manifest`'s XML generation now uses
`xml.sax.saxutils.quoteattr()` for every attribute value built from
`appName`, which both escapes special characters and supplies the
surrounding quotes — a value can no longer break out of the attribute.

## Consequences

- `appName` values containing `/` or `\` that previously "worked"
  (by writing somewhere other than intended, silently) are now
  rejected with a clear `ManifestError` (field: `appName`) instead.
  This is a behavior change but corrects a vulnerability, not a
  regression in intended functionality — no legitimate use case relies
  on path separators in an application name.
- Any future output target must build its path via
  `safe_output_path()`, not `output_dir / f"..."` directly — this is
  now the enforced pattern for
  [ARCHITECTURE.md](../../ARCHITECTURE.md#extensibility)'s extension
  contract.
- This does not address `source.image` read-path handling (see
  [SECURITY.md](../../SECURITY.md)): that path is still read as given,
  with the same trust model as any local tool reading a file path it's
  told to read. Documented as a trust-boundary note, not a bug — a
  manifest is expected to come from a source you trust enough to run
  in the first place.

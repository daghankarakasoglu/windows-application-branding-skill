# RFC-002: `appx-manifest` branding fragment

## Status

Draft — implemented in v0.3.

## Summary

Add an `appx-manifest` target that generates an XML fragment
containing the `<uap:VisualElements>` block a UWP/MSIX
`Package.appxmanifest` needs, pre-filled with paths to the Store
tiles this skill already generates — so an agent doesn't have to
hand-write the wiring between generated assets and the manifest.

## Motivation

`store-tiles` already produces the correctly-sized PNGs. The
remaining, easy-to-get-wrong step is wiring those file names into
`Package.appxmanifest` with the right attribute names
(`Square44x44Logo`, `Square150x150Logo`, etc.) and namespace. This is
exactly the kind of mechanical, spec-fussy work this project exists to
own — see [VISION.md](../../VISION.md).

## Design

- `appx-manifest` is a new valid `targets` enum value.
- **Dependency on `store-tiles`:** requesting `appx-manifest` without
  also requesting `store-tiles` is a validation error (field:
  `targets`) — the fragment references files that would not exist
  otherwise. This is checked in `validate_manifest`, not deferred to
  a runtime file-not-found failure.
- Output: `<appName>.VisualElements.xml`, a standalone fragment (not a
  full `Package.appxmanifest`) meant to be pasted into
  `<Applications><Application><uap:VisualElements>`, keeping this
  skill from having to own an entire Appx manifest generator.

Example output:

```xml
<uap:VisualElements
    DisplayName="MyUwpApp"
    Square150x150Logo="Assets\MyUwpApp-tile-150.png"
    Square44x44Logo="Assets\MyUwpApp-tile-44.png"
    Description="MyUwpApp"
    BackgroundColor="transparent">
  <uap:DefaultTile Wide310x150Logo="Assets\MyUwpApp-tile-310.png" Square71x71Logo="Assets\MyUwpApp-tile-71.png" />
</uap:VisualElements>
```

## Alternatives considered

- **Generate a complete `Package.appxmanifest`.** Rejected for v0.3:
  the full manifest has many fields (identity, capabilities, target
  device families) this skill has no information about. Owning a
  fragment keeps scope honest.

## Open questions

- Should the fragment's `Assets\` path prefix be configurable? Not
  exposed in v0.3 — revisit if real usage shows the hardcoded
  `Assets\` convention doesn't match common project layouts.

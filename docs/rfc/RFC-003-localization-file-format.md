# RFC-003: Localization file format

## Status

Draft — implemented in v0.5.

## Summary

Specify the format of `skill/localization/<locale>.json`, introduced
by [ADR-006](../adr/ADR-006-localization-layer.md): flat key→string
maps an agent uses to talk to a human user in their own language while
using this skill.

## Format

One file per BCP-47 locale tag, e.g. `skill/localization/tr-TR.json`.
Flat JSON object, string values only, no nesting:

```json
{
  "promptAppName": "Uygulamanızın adı nedir?",
  "promptSourceImage": "Kaynak logo/ikon görselinin yolu (PNG, JPEG veya SVG):",
  "promptTargets": "Hangi varlık türlerine ihtiyacınız var?",
  "targetIco": "Masaüstü uygulama simgesi (.ico)",
  "targetStoreTiles": "Windows Store kutucukları",
  "targetFavicon": "Web sitesi/PWA favicon'u",
  "targetIcns": "macOS uygulama simgesi (.icns)",
  "targetAppxManifest": "UWP/MSIX paket manifesti parçası",
  "promptBackground": "Arka plan rengi (şeffaf için boş bırakın):",
  "promptPadding": "Simge etrafında ne kadar boşluk olsun? (0-0.4)",
  "messageGenerating": "Windows marka varlıklarınız oluşturuluyor...",
  "messageDone": "Tamamlandı! Dosyalar şuraya yazıldı: {outputDir}",
  "messageWarning": "Uyarı:",
  "messageError": "Hata:"
}
```

`en-US.json` is the canonical key set — every other locale file must
contain the same keys (checked by `tests/test_localization.py`; a
locale file with extra or missing keys fails CI).

## Placeholders

Values may contain `{name}` placeholders (e.g. `{outputDir}` above).
An agent substitutes these itself — this format does not prescribe a
templating engine, just `{identifier}` as the placeholder syntax,
matching the informal convention already used in
`branding_gen.py`'s error messages.

## Fallback behavior

- If the manifest's `language` (or the user's detected language) has
  no matching file in `skill/localization/`, the agent falls back to
  `en-US.json` entirely.
- If a locale file exists but is missing a specific key (e.g. a
  contributor adds a new key to `en-US.json` and hasn't translated it
  everywhere yet), the agent falls back to that one key's `en-US.json`
  value, not the whole file. This is why `tests/test_localization.py`
  treats a key mismatch as a test failure rather than a warning: it
  should never actually happen in a shipped release, even though the
  fallback exists as a safety net for the transition period between a
  key being added and every locale catching up.

## Explicit non-goals

- **Pluralization, gender agreement, or ICU MessageFormat.** The
  string set here is short, mostly single-instance UI prompts — the
  complexity isn't justified. If a future key genuinely needs
  pluralization, handle it in that key's translations directly (e.g.
  separate `xFilesGenerated1` / `xFilesGenerated other`) rather than
  adopting a formatting engine for the whole layer.
- **RTL layout concerns.** These are plain-text prompts read/spoken by
  an agent, not rendered UI — no layout direction to manage.

## Alternatives considered

- **gettext (.po/.mo)**: the standard tool for this problem, but far
  heavier than four short JSON files need, and less directly readable
  by an agent that just wants to `json.load()` a dict.
- **YAML**: rejected for the same reason as the manifest schema
  (RFC-001) — JSON's tooling ubiquity wins over YAML's readability
  for a machine-and-agent-consumed format.
